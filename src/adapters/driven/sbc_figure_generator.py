"""Deterministic SBC vector PDF figure generator (Raj Jain ch. 10, RNF-001/003)."""

import csv
import hashlib
import io
import json
import math
import os
import tempfile
import uuid
from collections.abc import Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

if "MPLCONFIGDIR" not in os.environ:
    _default_mpl = Path.home() / ".config" / "matplotlib"
    if not (_default_mpl.exists() and os.access(_default_mpl, os.W_OK)):
        os.environ["MPLCONFIGDIR"] = str(Path(tempfile.gettempdir()) / "mplconfig")

import matplotlib
from matplotlib.axes import Axes
from matplotlib.backends.backend_pdf import FigureCanvasPdf
from matplotlib.figure import Figure
from matplotlib.ticker import NullFormatter, NullLocator

from src.core.domain.exceptions import CampaignAuditError
from src.ports.driven.plot_exporter import ExportedArtifact


def _sbc_rc_context() -> AbstractContextManager[None]:
    return matplotlib.rc_context(
        {
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "font.family": "serif",
            "font.size": 8.5,
            "axes.titlesize": 9.0,
            "axes.labelsize": 8.5,
            "xtick.labelsize": 8.0,
            "ytick.labelsize": 8.0,
            "legend.fontsize": 7.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "grid.linestyle": ":",
            "grid.linewidth": 0.6,
            "lines.linewidth": 1.25,
            "lines.markersize": 3.0,
        }
    )


_PDF_METADATA: dict[str, str | None] = {
    "CreationDate": None,
    "Producer": "lorawan-ns3-perf-eval",
    "Creator": "SbcFigureGenerator",
}


@dataclass(frozen=True, slots=True)
class _SeriesStyle:
    color: str
    marker: str
    linestyle: str
    hatch: str
    label: str


# Okabe-Ito colorblind-safe palette + distinct markers/linestyles/hatches for grayscale
_STYLES: dict[str, _SeriesStyle] = {
    "DISTANCE": _SeriesStyle("#0072B2", "o", "-", "", "DISTANCE"),
    "RANDOM": _SeriesStyle("#D55E00", "s", "--", "///", "RANDOM"),
    "ADR": _SeriesStyle("#009E73", "^", "-.", "xxx", "ADR"),
    "DC_OFF": _SeriesStyle("#CC79A7", "D", ":", "...", "ADR (DC desligado)"),
}

_STRATEGY_ORDER: tuple[str, ...] = ("DISTANCE", "RANDOM", "ADR")
_SF_LIST: tuple[int, ...] = (7, 8, 9, 10, 11, 12)
_RING_LABELS: tuple[tuple[str, str], ...] = (
    ("inner", "Interna\n[0, R/3]"),
    ("middle", "Interm.\n(R/3, 2R/3]"),
    ("outer", "Externa\n(> 2R/3)"),
)


def _fmt_pt_float(val: float, decimals: int = 4) -> str:
    return f"{val:.{decimals}f}".replace(".", ",")


def _write_atomic_bytes(target_path: Path, payload: bytes) -> tuple[str, int]:
    resolved = target_path.resolve()
    resolved.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = (
        resolved.parent / f".tmp_{resolved.name}_{os.getpid()}_{uuid.uuid4().hex}"
    )
    try:
        tmp_path.write_bytes(payload)
        tmp_path.replace(resolved)
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
    return hashlib.sha256(payload).hexdigest(), len(payload)


def validate_processed_manifest(processed_dir: Path) -> str:
    """Validate Sprint 7 processed manifest and SHA-256 of all 6 companion files."""
    resolved = processed_dir.resolve()
    report_path = resolved / "sprint07_analysis_report.json"
    if not report_path.is_file():
        raise CampaignAuditError(
            f"Sprint 7 analysis report manifest not found: {report_path}"
        )
    report_bytes = report_path.read_bytes()
    try:
        report = json.loads(report_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CampaignAuditError(
            f"Corrupted Sprint 7 analysis report JSON {report_path}: {exc}"
        ) from exc

    sha_map = report.get("artifact_sha256")
    if not isinstance(sha_map, dict) or not sha_map:
        raise CampaignAuditError(
            f"Invalid or empty artifact_sha256 map in {report_path}"
        )

    for fname, expected_sha in sha_map.items():
        fpath = resolved / str(fname)
        if not fpath.is_file():
            raise CampaignAuditError(
                f"Missing processed artifact listed in manifest: {fpath}"
            )
        actual_sha = hashlib.sha256(fpath.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            raise CampaignAuditError(
                f"SHA-256 mismatch for processed artifact {fpath}: "
                f"expected={expected_sha}, actual={actual_sha}"
            )

    return hashlib.sha256(report_bytes).hexdigest()


def _safe_log_yerr(
    means: Sequence[float],
    lowers: Sequence[float],
    uppers: Sequence[float],
) -> tuple[list[float], list[float]]:
    """Compute asymmetric error bars safe for log-scale axes (ci_lower <= 0 guard)."""
    lo_errs: list[float] = []
    hi_errs: list[float] = []
    for mean, lo, hi in zip(means, lowers, uppers, strict=True):
        lo_eff = lo if lo > 0.0 else max(1.0e-12, 0.1 * mean)
        lo_errs.append(max(0.0, mean - lo_eff))
        hi_errs.append(max(0.0, hi - mean))
    return lo_errs, hi_errs


def _render_pdf_bytes(fig: Figure) -> bytes:
    """Render Figure deterministically to vector PDF bytes via FigureCanvasPdf."""
    FigureCanvasPdf(fig)
    buf = io.BytesIO()
    fig.savefig(buf, format="pdf", dpi=300, metadata=_PDF_METADATA)
    return buf.getvalue()


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        raise FileNotFoundError(f"Required processed CSV not found: {path}")
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _read_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Required processed JSON not found: {path}")
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data


def _extract_point_series(
    rows: Sequence[dict[str, str]],
    *,
    block: str,
    sf_strategy: str,
    app_period_s: float,
    metric_name: str,
) -> tuple[list[int], list[float], list[float], list[float]]:
    selected = [
        r
        for r in rows
        if r["block"] == block
        and r["sf_strategy"] == sf_strategy
        and math.isclose(float(r["app_period_s"]), app_period_s, abs_tol=1e-9)
        and r["metric_name"] == metric_name
    ]
    selected.sort(key=lambda r: int(r["n_devices"]))
    ns = [int(r["n_devices"]) for r in selected]
    means = [float(r["mean"]) for r in selected]
    lowers = [float(r["ci95_lower"]) for r in selected]
    uppers = [float(r["ci95_upper"]) for r in selected]
    return ns, means, lowers, uppers


def _available_periods(rows: Sequence[dict[str, str]], block: str) -> list[float]:
    return sorted({float(r["app_period_s"]) for r in rows if r["block"] == block})


def _plot_series_with_ci(
    ax: Axes,
    ns: Sequence[int],
    means: Sequence[float],
    lowers: Sequence[float],
    uppers: Sequence[float],
    *,
    color: str,
    marker: str,
    linestyle: str,
    label: str | None = None,
    linewidth: float = 1.25,
    markerfacecolor: str | None = None,
    log_scale: bool = False,
) -> None:
    """Plot mean curve with translucent CI95 band and high-visibility error caps."""
    if log_scale:
        yerr = _safe_log_yerr(means, lowers, uppers)
        band_lo = [
            lo if lo > 0.0 else max(1.0e-12, 0.1 * m)
            for m, lo in zip(means, lowers, strict=True)
        ]
    else:
        yerr = (
            [max(0.0, m - lo) for m, lo in zip(means, lowers, strict=True)],
            [max(0.0, hi - m) for m, hi in zip(means, uppers, strict=True)],
        )
        band_lo = list(lowers)
    band_hi = list(uppers)

    ax.fill_between(
        ns,
        band_lo,
        band_hi,
        color=color,
        alpha=0.18,
        linewidth=0.0,
        zorder=2,
    )
    ax.errorbar(
        ns,
        means,
        yerr=yerr,
        color=color,
        marker=marker,
        linestyle=linestyle,
        linewidth=linewidth,
        markersize=3.0,
        markerfacecolor=color if markerfacecolor is None else markerfacecolor,
        markeredgewidth=0.9,
        capsize=3.2,
        capthick=0.9,
        elinewidth=1.0,
        zorder=3,
        label=label,
    )


def _configure_n_axis(ax: Axes, ns: Sequence[int]) -> None:
    if not ns:
        return
    ax.set_xscale("log")
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xticks(list(ns))
    ax.set_xticklabels([str(n) for n in ns])
    n_min, n_max = float(min(ns)), float(max(ns))
    if n_min > 0.0 and n_max > n_min:
        ax.set_xlim(n_min * 0.85, n_max * 1.18)
    ax.set_xlabel("Número de dispositivos ($N$, escala log)")


class SbcFigureGenerator:
    """Driven adapter implementing IPlotExporter using pure OO matplotlib."""

    def __init__(self, *, verify_manifest: bool = True) -> None:
        self._verify_manifest = verify_manifest

    def export_campaign_figures(
        self,
        processed_dir: str,
        output_dir: str,
    ) -> tuple[ExportedArtifact, ...]:
        """Generate all 6 deterministic vector PDF figures from data/processed/."""
        proc_path = Path(processed_dir).resolve()
        out_path = Path(output_dir).resolve()
        out_path.mkdir(parents=True, exist_ok=True)

        if self._verify_manifest:
            validate_processed_manifest(proc_path)

        point_rows = _read_csv_rows(proc_path / "point_statistics.csv")
        sf_rows = _read_csv_rows(proc_path / "sf_distribution_statistics.csv")
        ring_rows = _read_csv_rows(proc_path / "stratified_jfi_statistics.csv")
        paired_rows = _read_csv_rows(proc_path / "hypothesis_paired_tests.csv")
        anova_h1 = _read_json(proc_path / "factorial_anova_and_h1.json")

        with _sbc_rc_context():
            specs: list[tuple[str, str, Figure]] = [
                (
                    "fig03",
                    "fig03_pdr_vs_density.pdf",
                    self._build_fig03_pdr(point_rows, anova_h1),
                ),
                (
                    "fig04",
                    "fig04_goodput_and_collisions.pdf",
                    self._build_fig04_goodput_collisions(point_rows),
                ),
                (
                    "fig05",
                    "fig05_sf_distribution_collisions.pdf",
                    self._build_fig05_sf_distribution(sf_rows),
                ),
                (
                    "fig06",
                    "fig06_duty_cycle_impact_h3.pdf",
                    self._build_fig06_duty_cycle_h3(point_rows, paired_rows),
                ),
                (
                    "fig07",
                    "fig07_energy_per_packet.pdf",
                    self._build_fig07_energy(point_rows),
                ),
                (
                    "fig08",
                    "fig08_jfi_spatial_fairness.pdf",
                    self._build_fig08_jfi_spatial(point_rows, ring_rows),
                ),
            ]

            artifacts: list[ExportedArtifact] = []
            for artifact_id, filename, fig in specs:
                pdf_bytes = _render_pdf_bytes(fig)
                sha256, size_bytes = _write_atomic_bytes(out_path / filename, pdf_bytes)
                artifacts.append(
                    ExportedArtifact(
                        artifact_id=artifact_id,
                        filename=filename,
                        kind="figure_pdf",
                        sha256=sha256,
                        size_bytes=size_bytes,
                    )
                )
        return tuple(artifacts)

    def _build_fig03_pdr(
        self,
        point_rows: Sequence[dict[str, str]],
        anova_h1: dict[str, Any],
    ) -> Figure:
        """Fig. 3: PDR_e2e vs N for T_app=60s and 600s with IC 95% and H1 log fit."""
        fig = Figure(figsize=(6.2, 2.7), dpi=300)
        axes = fig.subplots(1, 2, sharey=True)
        periods = _available_periods(point_rows, "factors")[:2]
        h1_map: dict[str, Any] = anova_h1.get("h1_regression", {})
        panel_tags = ("(a)", "(b)")

        for idx, period in enumerate(periods):
            ax: Axes = axes[idx]
            all_ns: list[int] = []
            for strat in _STRATEGY_ORDER:
                ns, means, lowers, uppers = _extract_point_series(
                    point_rows,
                    block="factors",
                    sf_strategy=strat,
                    app_period_s=period,
                    metric_name="pdr_end_to_end",
                )
                if not ns:
                    continue
                all_ns = ns
                st = _STYLES[strat]
                _plot_series_with_ci(
                    ax,
                    ns,
                    means,
                    lowers,
                    uppers,
                    color=st.color,
                    marker=st.marker,
                    linestyle=st.linestyle,
                    label=st.label if idx == 0 else None,
                )

            per_key = str(int(period)) if period.is_integer() else f"{period:g}"
            h1_entry = h1_map.get(per_key)
            if h1_entry and all_ns:
                b0 = float(h1_entry["intercept_beta0"])
                b1 = float(h1_entry["slope_beta1"])
                r2_log = float(h1_entry["r_squared_log"])
                n_min, n_max = min(all_ns), max(all_ns)
                xs = [n_min + (n_max - n_min) * (k / 60.0) for k in range(61)]
                ys = [b0 + b1 * math.log(x) for x in xs]
                ax.plot(
                    xs,
                    ys,
                    color="#4D4D4D",
                    linestyle=":",
                    linewidth=1.0,
                    label="Ajuste log ($H_1$)" if idx == 0 else None,
                )
                ax.text(
                    0.97,
                    0.06,
                    f"$R^2_{{\\log}} = {_fmt_pt_float(r2_log, 3).replace(',', '{,}')}$",
                    transform=ax.transAxes,
                    ha="right",
                    va="bottom",
                    fontsize=7.5,
                    bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": "#CCCCCC"},
                )

            _configure_n_axis(ax, all_ns)
            ax.set_ylim(-0.02, 1.06)
            ax.set_title(f"{panel_tags[idx]} $T_{{\\mathrm{{app}}}} = {int(period)}$ s")
            if idx == 0:
                ax.set_ylabel("$\\mathrm{PDR}_{\\mathrm{e2e}}$ (IC 95%)")

        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(
            handles,
            labels,
            loc="upper center",
            ncol=len(labels),
            frameon=False,
            bbox_to_anchor=(0.5, 1.01),
        )
        fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.89))
        return fig

    def _build_fig04_goodput_collisions(
        self,
        point_rows: Sequence[dict[str, str]],
    ) -> Figure:
        """Fig. 4: Aggregate goodput [bit/s] and PHY collision rate (60s vs 600s)."""
        fig = Figure(figsize=(6.2, 2.7), dpi=300)
        axes = fig.subplots(1, 2)
        periods = _available_periods(point_rows, "factors")[:2]
        metrics = (
            ("goodput_bps", "(a) Vazão útil ($S$) [bit/s]", "Goodput [bit/s]"),
            (
                "collision_rate_phy",
                "(b) Taxa de colisão co-canal ($R_{\\mathrm{coll}}$)",
                "$R_{\\mathrm{coll}}$ (IC 95%)",
            ),
        )

        for ax_idx, (metric_name, title, ylabel) in enumerate(metrics):
            ax: Axes = axes[ax_idx]
            all_ns: list[int] = []
            for p_idx, period in enumerate(periods):
                is_fast = p_idx == 0
                for strat in _STRATEGY_ORDER:
                    ns, means, lowers, uppers = _extract_point_series(
                        point_rows,
                        block="factors",
                        sf_strategy=strat,
                        app_period_s=period,
                        metric_name=metric_name,
                    )
                    if not ns:
                        continue
                    all_ns = ns
                    st = _STYLES[strat]
                    lbl = f"{st.label} ({int(period)} s)" if ax_idx == 0 else None
                    _plot_series_with_ci(
                        ax,
                        ns,
                        means,
                        lowers,
                        uppers,
                        color=st.color,
                        marker=st.marker,
                        linestyle=st.linestyle if is_fast else ":",
                        linewidth=1.25 if is_fast else 1.0,
                        markerfacecolor=st.color if is_fast else "white",
                        label=lbl,
                    )
            _configure_n_axis(ax, all_ns)
            ax.set_title(title)
            ax.set_ylabel(ylabel)
            if metric_name == "collision_rate_phy":
                ax.set_ylim(-0.02, 1.04)

        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(
            handles,
            labels,
            loc="upper center",
            ncol=3,
            frameon=False,
            bbox_to_anchor=(0.5, 1.02),
            columnspacing=1.0,
        )
        fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.82))
        return fig

    def _build_fig05_sf_distribution(
        self,
        sf_rows: Sequence[dict[str, str]],
    ) -> Figure:
        """Fig. 5: SF7..SF12 traffic share in factors (R=2km) and E-R (R=6km)."""
        fig = Figure(figsize=(6.2, 2.8), dpi=300)
        axes = fig.subplots(1, 2, sharey=True)

        fact_ns = sorted(
            {int(r["n_devices"]) for r in sf_rows if r["block"] == "factors"}
        )
        target_n_fact = 1000 if 1000 in fact_ns else max(fact_ns)
        fast_p = min(_available_periods(sf_rows, "factors"))

        er_ns = sorted({int(r["n_devices"]) for r in sf_rows if r["block"] == "E-R"})
        target_n_er = (
            1000 if 1000 in er_ns else (max(er_ns) if er_ns else target_n_fact)
        )
        er_periods = _available_periods(sf_rows, "E-R")
        er_p = er_periods[0] if er_periods else fast_p

        title_a = (
            f"(a) $R = 2$ km, $N = {target_n_fact}$, "
            f"$T_{{\\mathrm{{app}}}} = {int(fast_p)}$ s"
        )
        title_b = (
            f"(b) E-R: $R = 6$ km, $N = {target_n_er}$, "
            f"$T_{{\\mathrm{{app}}}} = {int(er_p)}$ s"
        )
        panel_specs: tuple[tuple[Axes, str, int, float, tuple[str, ...], str], ...] = (
            (axes[0], "factors", target_n_fact, fast_p, _STRATEGY_ORDER, title_a),
            (axes[1], "E-R", target_n_er, er_p, ("DISTANCE", "ADR"), title_b),
        )

        seen_labels: dict[str, Any] = {}
        for ax, block, n_val, period, strategies, title in panel_specs:
            bar_w = 0.78 / float(len(strategies))
            for s_idx, strat in enumerate(strategies):
                offset = (s_idx - 0.5 * (len(strategies) - 1)) * bar_w
                sub = {
                    int(r["spreading_factor"]): r
                    for r in sf_rows
                    if r["block"] == block
                    and int(r["n_devices"]) == n_val
                    and math.isclose(float(r["app_period_s"]), period, abs_tol=1e-9)
                    and r["sf_strategy"] == strat
                }
                xs = [float(i) + offset for i in range(len(_SF_LIST))]
                heights = [
                    float(sub[sf]["tx_share_mean"]) if sf in sub else 0.0
                    for sf in _SF_LIST
                ]
                lo_e = [
                    max(
                        0.0,
                        float(sub[sf]["tx_share_mean"])
                        - float(sub[sf]["tx_share_ci95_lower"]),
                    )
                    if sf in sub
                    else 0.0
                    for sf in _SF_LIST
                ]
                hi_e = [
                    max(
                        0.0,
                        float(sub[sf]["tx_share_ci95_upper"])
                        - float(sub[sf]["tx_share_mean"]),
                    )
                    if sf in sub
                    else 0.0
                    for sf in _SF_LIST
                ]
                st = _STYLES[strat]
                bars = ax.bar(
                    xs,
                    heights,
                    width=bar_w * 0.92,
                    yerr=(lo_e, hi_e),
                    color=st.color,
                    edgecolor="#222222",
                    linewidth=0.5,
                    hatch=st.hatch,
                    capsize=1.8,
                    error_kw={"elinewidth": 0.7},
                    label=st.label,
                )
                seen_labels.setdefault(st.label, bars)

            ax.set_xticks(list(range(len(_SF_LIST))))
            ax.set_xticklabels([f"SF{sf}" for sf in _SF_LIST])
            ax.set_xlabel("Fator de Espalhamento (SF)")
            ax.set_ylim(0.0, 1.08)
            ax.set_title(title)

        axes[0].set_ylabel("Fração de pacotes transmitidos (IC 95%)")
        fig.legend(
            list(seen_labels.values()),
            list(seen_labels.keys()),
            loc="upper center",
            ncol=len(seen_labels),
            frameon=False,
            bbox_to_anchor=(0.5, 1.01),
        )
        fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.89))
        return fig

    def _build_fig06_duty_cycle_h3(
        self,
        point_rows: Sequence[dict[str, str]],
        paired_rows: Sequence[dict[str, str]],
    ) -> Figure:
        """Fig. 6: 2x2 paired H3 contrast (DC_ON vs DC_OFF, ADR, T_app=60s)."""
        fig = Figure(figsize=(6.2, 4.2), dpi=300)
        axes_grid = fig.subplots(2, 2)
        edc_periods = _available_periods(point_rows, "E-DC")
        period = edc_periods[0] if edc_periods else 60.0

        sig_lookup: set[tuple[int, str]] = {
            (int(r["n_devices"]), r["metric_name"])
            for r in paired_rows
            if r["hypothesis_id"] == "H3" and r["significant"] == "True"
        }

        st_on = _STYLES["ADR"]
        st_off = _STYLES["DC_OFF"]

        # (a) dc_block_rate
        ax_a: Axes = axes_grid[0][0]
        ns_on, m_on, lo_on, hi_on = _extract_point_series(
            point_rows,
            block="factors",
            sf_strategy="ADR",
            app_period_s=period,
            metric_name="dc_block_rate",
        )
        ns_off, m_off, lo_off, hi_off = _extract_point_series(
            point_rows,
            block="E-DC",
            sf_strategy="ADR",
            app_period_s=period,
            metric_name="dc_block_rate",
        )
        _plot_series_with_ci(
            ax_a,
            ns_on,
            m_on,
            lo_on,
            hi_on,
            color=st_on.color,
            marker=st_on.marker,
            linestyle="-",
            label="DC ligado (1%)",
        )
        _plot_series_with_ci(
            ax_a,
            ns_off,
            m_off,
            lo_off,
            hi_off,
            color=st_off.color,
            marker=st_off.marker,
            linestyle=st_off.linestyle,
            label="DC desligado (E-DC)",
        )
        for n_v, y_v in zip(ns_on, hi_on, strict=True):
            if (n_v, "dc_block_rate") in sig_lookup:
                ax_a.text(n_v, y_v + 0.025, "*", ha="center", va="bottom", fontsize=9.0)
        _configure_n_axis(ax_a, ns_on)
        ax_a.set_ylim(-0.04, 0.78)
        ax_a.set_title("(a) Descartes MAC ($R_{\\mathrm{dc}}$)")
        ax_a.set_ylabel("$R_{\\mathrm{dc}}$ (IC 95%)")

        # (b) PDR_e2e and PDR_phy
        ax_b: Axes = axes_grid[0][1]
        for metric, m_ls, suffix, fill in (
            ("pdr_end_to_end", "-", "e2e", True),
            ("pdr_phy", "--", "PHY", False),
        ):
            for blk, st, tag in (
                ("factors", st_on, "DC on"),
                ("E-DC", st_off, "DC off"),
            ):
                ns, ms, los, his = _extract_point_series(
                    point_rows,
                    block=blk,
                    sf_strategy="ADR",
                    app_period_s=period,
                    metric_name=metric,
                )
                _plot_series_with_ci(
                    ax_b,
                    ns,
                    ms,
                    los,
                    his,
                    color=st.color,
                    marker=st.marker,
                    linestyle=m_ls,
                    linewidth=1.25 if fill else 1.0,
                    markerfacecolor=st.color if fill else "white",
                    label=f"{tag} ({suffix})",
                )
        for n_v, y_a, y_b in zip(
            ns_on,
            _extract_point_series(
                point_rows,
                block="factors",
                sf_strategy="ADR",
                app_period_s=period,
                metric_name="pdr_end_to_end",
            )[3],
            _extract_point_series(
                point_rows,
                block="E-DC",
                sf_strategy="ADR",
                app_period_s=period,
                metric_name="pdr_end_to_end",
            )[3],
            strict=True,
        ):
            if (n_v, "pdr_end_to_end") in sig_lookup:
                ax_b.text(
                    n_v,
                    max(y_a, y_b) + 0.02,
                    "*",
                    ha="center",
                    va="bottom",
                    fontsize=9.0,
                )
        _configure_n_axis(ax_b, ns_on)
        ax_b.set_ylim(-0.03, 1.13)
        ax_b.set_title(
            "(b) $\\mathrm{PDR}_{\\mathrm{e2e}}$ vs. $\\mathrm{PDR}_{\\mathrm{phy}}$"
        )
        ax_b.set_ylabel("PDR (IC 95%)")
        ax_b.legend(loc="upper right", fontsize=6.8, frameon=True, framealpha=0.85)

        # (c) mean_e2e_delay_ms
        ax_c: Axes = axes_grid[1][0]
        ns_d1, md1, lod1, hid1 = _extract_point_series(
            point_rows,
            block="factors",
            sf_strategy="ADR",
            app_period_s=period,
            metric_name="mean_e2e_delay_ms",
        )
        ns_d0, md0, lod0, hid0 = _extract_point_series(
            point_rows,
            block="E-DC",
            sf_strategy="ADR",
            app_period_s=period,
            metric_name="mean_e2e_delay_ms",
        )
        _plot_series_with_ci(
            ax_c,
            ns_d1,
            md1,
            lod1,
            hid1,
            color=st_on.color,
            marker=st_on.marker,
            linestyle="-",
        )
        _plot_series_with_ci(
            ax_c,
            ns_d0,
            md0,
            lod0,
            hid0,
            color=st_off.color,
            marker=st_off.marker,
            linestyle=st_off.linestyle,
        )
        y_span = max(hid1) if hid1 else 1.0
        for n_v, y_v in zip(ns_d1, hid1, strict=True):
            if (n_v, "mean_e2e_delay_ms") in sig_lookup:
                ax_c.text(
                    n_v,
                    y_v + 0.03 * y_span,
                    "*",
                    ha="center",
                    va="bottom",
                    fontsize=9.0,
                )
        _configure_n_axis(ax_c, ns_d1)
        ax_c.set_ylim(0.0, y_span * 1.15)
        ax_c.set_title("(c) Atraso médio fim a fim ($\\bar{D}$)")
        ax_c.set_ylabel("$\\bar{D}$ [ms] (IC 95%)")

        # (d) energy_per_delivered_packet_j (log scale)
        ax_d: Axes = axes_grid[1][1]
        ns_e1, me1, loe1, hie1 = _extract_point_series(
            point_rows,
            block="factors",
            sf_strategy="ADR",
            app_period_s=period,
            metric_name="energy_per_delivered_packet_j",
        )
        ns_e0, me0, loe0, hie0 = _extract_point_series(
            point_rows,
            block="E-DC",
            sf_strategy="ADR",
            app_period_s=period,
            metric_name="energy_per_delivered_packet_j",
        )
        _plot_series_with_ci(
            ax_d,
            ns_e1,
            me1,
            loe1,
            hie1,
            color=st_on.color,
            marker=st_on.marker,
            linestyle="-",
            log_scale=True,
        )
        _plot_series_with_ci(
            ax_d,
            ns_e0,
            me0,
            loe0,
            hie0,
            color=st_off.color,
            marker=st_off.marker,
            linestyle=st_off.linestyle,
            log_scale=True,
        )
        ax_d.set_yscale("log")
        all_e_pos = [v for v in (*me1, *me0, *hie1, *hie0) if v > 0.0]
        if all_e_pos:
            ax_d.set_ylim(min(all_e_pos) * 0.55, max(all_e_pos) * 3.2)
        for n_v, y1, y0 in zip(ns_e1, hie1, hie0, strict=True):
            if (n_v, "energy_per_delivered_packet_j") in sig_lookup:
                ax_d.text(
                    n_v, max(y1, y0) * 1.22, "*", ha="center", va="bottom", fontsize=9.0
                )
        _configure_n_axis(ax_d, ns_e1)
        ax_d.set_title("(d) Energia por pacote ($E_{\\mathrm{pkt}}$, log)")
        ax_d.set_ylabel("$E_{\\mathrm{pkt}}$ [J/pacote]")

        handles, labels = ax_a.get_legend_handles_labels()
        fig.legend(
            handles,
            labels,
            loc="upper center",
            ncol=2,
            frameon=False,
            bbox_to_anchor=(0.5, 1.005),
        )
        fig.text(
            0.5,
            0.005,
            "(* $p < 0{,}05$ no teste $t$ pareado em $\\mathrm{RngRun}$, $\\nu = 29$)",
            ha="center",
            va="bottom",
            fontsize=7.3,
            color="#333333",
        )
        fig.tight_layout(rect=(0.0, 0.03, 1.0, 0.93))
        return fig

    def _build_fig07_energy(
        self,
        point_rows: Sequence[dict[str, str]],
    ) -> Figure:
        """Fig. 7: Energy per delivered packet [J/pacote] in log scale (60s vs 600s)."""
        fig = Figure(figsize=(6.2, 2.7), dpi=300)
        axes = fig.subplots(1, 2, sharey=True)
        periods = _available_periods(point_rows, "factors")[:2]
        panel_tags = ("(a)", "(b)")

        for idx, period in enumerate(periods):
            ax: Axes = axes[idx]
            all_ns: list[int] = []
            for strat in _STRATEGY_ORDER:
                ns, means, lowers, uppers = _extract_point_series(
                    point_rows,
                    block="factors",
                    sf_strategy=strat,
                    app_period_s=period,
                    metric_name="energy_per_delivered_packet_j",
                )
                if not ns:
                    continue
                all_ns = ns
                st = _STYLES[strat]
                _plot_series_with_ci(
                    ax,
                    ns,
                    means,
                    lowers,
                    uppers,
                    color=st.color,
                    marker=st.marker,
                    linestyle=st.linestyle,
                    label=st.label if idx == 0 else None,
                    log_scale=True,
                )
            ax.set_yscale("log")
            _configure_n_axis(ax, all_ns)
            ax.set_title(f"{panel_tags[idx]} $T_{{\\mathrm{{app}}}} = {int(period)}$ s")
            if idx == 0:
                ax.set_ylabel("$E_{\\mathrm{pkt}}$ [J/pacote] (escala log)")

        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(
            handles,
            labels,
            loc="upper center",
            ncol=len(labels),
            frameon=False,
            bbox_to_anchor=(0.5, 1.01),
        )
        fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.89))
        return fig

    def _build_fig08_jfi_spatial(
        self,
        point_rows: Sequence[dict[str, str]],
        ring_rows: Sequence[dict[str, str]],
    ) -> Figure:
        """Fig. 8: Global JFI vs N and concentric 3D ring PDR_e2e at max density."""
        fig = Figure(figsize=(6.2, 2.8), dpi=300)
        axes = fig.subplots(1, 2)
        periods = _available_periods(point_rows, "factors")
        fast_p = min(periods)
        slow_p = max(periods)

        # (a) Global JFI vs N (factors 60s + E-R 600s)
        ax_a: Axes = axes[0]
        all_ns: list[int] = []
        for strat in _STRATEGY_ORDER:
            ns, ms, los, his = _extract_point_series(
                point_rows,
                block="factors",
                sf_strategy=strat,
                app_period_s=fast_p,
                metric_name="jfi_global",
            )
            if not ns:
                continue
            all_ns = ns
            st = _STYLES[strat]
            _plot_series_with_ci(
                ax_a,
                ns,
                ms,
                los,
                his,
                color=st.color,
                marker=st.marker,
                linestyle=st.linestyle,
                label=f"{st.label} (2 km, {int(fast_p)} s)",
            )

        er_periods = _available_periods(point_rows, "E-R")
        er_p = er_periods[0] if er_periods else slow_p
        for strat in ("DISTANCE", "ADR"):
            ns, ms, los, his = _extract_point_series(
                point_rows,
                block="E-R",
                sf_strategy=strat,
                app_period_s=er_p,
                metric_name="jfi_global",
            )
            if not ns:
                continue
            st = _STYLES[strat]
            _plot_series_with_ci(
                ax_a,
                ns,
                ms,
                los,
                his,
                color=st.color,
                marker=st.marker,
                linestyle=":",
                linewidth=1.0,
                markerfacecolor="white",
                label=f"{st.label} (6 km, {int(er_p)} s)",
            )
        _configure_n_axis(ax_a, all_ns)
        ax_a.set_ylim(-0.03, 1.06)
        ax_a.set_title("(a) Equidade global (JFI)")
        ax_a.set_ylabel("JFI (IC 95%)")

        # (b) Ring-stratified PDR_e2e at N=2000 (or max N)
        ax_b: Axes = axes[1]
        fact_ns = sorted(
            {int(r["n_devices"]) for r in ring_rows if r["block"] == "factors"}
        )
        target_n = 2000 if 2000 in fact_ns else max(fact_ns)

        bar_configs: list[tuple[str, float, str, str, bool]] = [
            ("factors", fast_p, "DISTANCE", "DISTANCE (2 km)", False),
            ("factors", fast_p, "RANDOM", "RANDOM (2 km)", False),
            ("factors", fast_p, "ADR", "ADR (2 km)", False),
            ("E-R", er_p, "DISTANCE", "DISTANCE (6 km)", True),
            ("E-R", er_p, "ADR", "ADR (6 km)", True),
        ]
        active_configs = [
            cfg
            for cfg in bar_configs
            if any(
                r["block"] == cfg[0]
                and math.isclose(float(r["app_period_s"]), cfg[1], abs_tol=1e-9)
                and r["sf_strategy"] == cfg[2]
                and int(r["n_devices"]) == target_n
                for r in ring_rows
            )
        ]

        bar_w = 0.80 / float(max(1, len(active_configs)))
        for idx, (blk, per, strat, _lbl, is_er) in enumerate(active_configs):
            offset = (idx - 0.5 * (len(active_configs) - 1)) * bar_w
            sub = {
                r["ring_id"]: r
                for r in ring_rows
                if r["block"] == blk
                and math.isclose(float(r["app_period_s"]), per, abs_tol=1e-9)
                and r["sf_strategy"] == strat
                and int(r["n_devices"]) == target_n
            }
            xs = [float(i) + offset for i in range(len(_RING_LABELS))]
            hs = [
                float(sub[rid]["mean_pdr_e2e_mean"]) if rid in sub else 0.0
                for rid, _ in _RING_LABELS
            ]
            lo_e = [
                max(
                    0.0,
                    float(sub[rid]["mean_pdr_e2e_mean"])
                    - float(sub[rid]["mean_pdr_e2e_ci95_lower"]),
                )
                if rid in sub
                else 0.0
                for rid, _ in _RING_LABELS
            ]
            hi_e = [
                max(
                    0.0,
                    float(sub[rid]["mean_pdr_e2e_ci95_upper"])
                    - float(sub[rid]["mean_pdr_e2e_mean"]),
                )
                if rid in sub
                else 0.0
                for rid, _ in _RING_LABELS
            ]
            st = _STYLES[strat]
            ax_b.bar(
                xs,
                hs,
                width=bar_w * 0.90,
                yerr=(lo_e, hi_e),
                color=st.color if not is_er else "white",
                edgecolor=st.color if is_er else "#222222",
                linewidth=1.0 if is_er else 0.5,
                hatch=("..." if is_er else st.hatch),
                capsize=1.6,
                error_kw={"elinewidth": 0.7},
            )

        ax_b.set_xticks(list(range(len(_RING_LABELS))))
        ax_b.set_xticklabels([lbl for _, lbl in _RING_LABELS])
        ax_b.set_xlabel("Coroa concêntrica 3D")
        ax_b.set_ylim(0.0, 1.06)
        ax_b.set_title(
            f"(b) $\\mathrm{{PDR}}_{{\\mathrm{{e2e}}}}$ por coroa ($N = {target_n}$)"
        )
        ax_b.set_ylabel("$\\mathrm{PDR}_{\\mathrm{e2e}}$ média (IC 95%)")

        handles, labels = ax_a.get_legend_handles_labels()
        fig.legend(
            handles,
            labels,
            loc="upper center",
            ncol=3,
            frameon=False,
            bbox_to_anchor=(0.5, 1.02),
            columnspacing=0.9,
        )
        fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.82))
        return fig
