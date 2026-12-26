"""Deterministic booktabs LaTeX table generator from Sprint 7 outputs (RNF-001)."""

import csv
import json
import math
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from src.adapters.driven.sbc_figure_generator import (
    _write_atomic_bytes,
    validate_processed_manifest,
)
from src.ports.driven.plot_exporter import ExportedArtifact

_ANOVA_SOURCES: tuple[tuple[str, str], ...] = (
    ("A", "A ($N$)"),
    ("B", "B (Estratégia SF)"),
    ("C", "C ($T_{\\mathrm{app}}$)"),
    ("AB", "AB ($N \\times \\mathrm{SF}$)"),
    ("AC", "AC ($N \\times T_{\\mathrm{app}}$)"),
    ("BC", "BC ($\\mathrm{SF} \\times T_{\\mathrm{app}}$)"),
    ("ABC", "ABC ($N \\times \\mathrm{SF} \\times T_{\\mathrm{app}}$)"),
    ("Error", "Erro residual"),
)

_ANOVA_METRICS: tuple[tuple[str, str], ...] = (
    ("pdr_end_to_end", "$\\mathrm{PDR}_{\\mathrm{e2e}}$"),
    ("goodput_bps", "$S$"),
    ("collision_rate_phy", "$R_{\\mathrm{coll}}$"),
    ("energy_per_delivered_packet_j", "$E_{\\mathrm{pkt}}$"),
    ("jfi_global", "JFI"),
)

_METRIC_LABELS: dict[str, str] = {
    "pdr_end_to_end": "$\\mathrm{PDR}_{\\mathrm{e2e}}$",
    "energy_per_delivered_packet_j": "$E_{\\mathrm{pkt}}$ [J]",
    "dc_block_rate": "$R_{\\mathrm{dc}}$",
    "mean_e2e_delay_ms": "$\\bar{D}$ [ms]",
}


def _fmt_num(val: float, decimals: int = 4, *, signed: bool = False) -> str:
    sign = "+" if signed and val > 0.0 else ""
    return f"{sign}{val:.{decimals}f}".replace(".", ",")


def _fmt_p_value(p_val: float) -> str:
    if p_val == 0.0:
        return "$< 10^{-15}$"
    if p_val < 1.0e-3:
        exp = math.floor(math.log10(p_val))
        mant = p_val / (10.0**exp)
        mant_s = f"{mant:.2f}".replace(".", "{,}")
        return f"${mant_s} \\times 10^{{{exp}}}$"
    return _fmt_num(p_val, 3)


def _sig_stars(p_val: float | None) -> str:
    if p_val is None:
        return ""
    if p_val < 1.0e-3:
        return "$^{***}$"
    if p_val < 1.0e-2:
        return "$^{**}$"
    if p_val < 5.0e-2:
        return "$^{*}$"
    return "$^{\\mathrm{n.s.}}$"


def _select_representative_ns(ns: Sequence[int]) -> list[int]:
    ordered = sorted(set(ns))
    if len(ordered) <= 2:
        return ordered
    mid = 500 if 500 in ordered else ordered[len(ordered) // 2]
    return sorted({ordered[0], mid, ordered[-1]})


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        raise FileNotFoundError(f"Required processed CSV not found: {path}")
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _read_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Required processed JSON not found: {path}")
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data


class LaTeXTableGenerator:
    """Driven adapter implementing ITableExporter with booktabs LaTeX tables."""

    def __init__(self, *, verify_manifest: bool = True) -> None:
        self._verify_manifest = verify_manifest

    def export_campaign_tables(
        self,
        processed_dir: str,
        output_dir: str,
    ) -> tuple[ExportedArtifact, ...]:
        """Generate tab03 (paired tests) and tab04 (3-way ANOVA + H1) atomically."""
        proc_path = Path(processed_dir).resolve()
        out_path = Path(output_dir).resolve()
        out_path.mkdir(parents=True, exist_ok=True)

        if self._verify_manifest:
            validate_processed_manifest(proc_path)

        paired_rows = _read_csv(proc_path / "hypothesis_paired_tests.csv")
        anova_h1 = _read_json(proc_path / "factorial_anova_and_h1.json")

        specs: list[tuple[str, str, str]] = [
            (
                "tab03",
                "tab03_paired_tests_summary.tex",
                self._render_tab03_paired_tests(paired_rows),
            ),
            (
                "tab04",
                "tab04_three_way_anova.tex",
                self._render_tab04_anova(anova_h1),
            ),
        ]

        artifacts: list[ExportedArtifact] = []
        for artifact_id, filename, tex_src in specs:
            payload = tex_src.encode("utf-8")
            sha256, size_bytes = _write_atomic_bytes(out_path / filename, payload)
            artifacts.append(
                ExportedArtifact(
                    artifact_id=artifact_id,
                    filename=filename,
                    kind="table_tex",
                    sha256=sha256,
                    size_bytes=size_bytes,
                )
            )
        return tuple(artifacts)

    def _render_tab03_paired_tests(self, rows: Sequence[dict[str, str]]) -> str:
        """Render booktabs summary of paired t-tests (H2, H2-DIST, H3)."""
        ns_h2 = sorted(
            {int(r["n_devices"]) for r in rows if r["hypothesis_id"] == "H2"}
        )
        rep_ns = _select_representative_ns(ns_h2) if ns_h2 else []
        n_lo = rep_ns[0] if rep_ns else 100
        n_hi = rep_ns[-1] if rep_ns else 2000

        periods = sorted(
            {float(r["app_period_s"]) for r in rows if r["hypothesis_id"] == "H2"}
        )
        p_fast = min(periods) if periods else 60.0
        p_slow = max(periods) if periods else 600.0

        ns_h3 = sorted(
            {int(r["n_devices"]) for r in rows if r["hypothesis_id"] == "H3"}
        )
        n_h3_mid = 250 if 250 in ns_h3 else (ns_h3[len(ns_h3) // 2] if ns_h3 else n_lo)
        n_h3_lo = ns_h3[0] if ns_h3 else n_lo
        n_h3_hi = ns_h3[-1] if ns_h3 else n_hi

        def _find(
            hyp: str,
            metric: str,
            n_dev: int,
            radius_m: float,
            period_s: float,
        ) -> dict[str, str] | None:
            for r in rows:
                if (
                    r["hypothesis_id"] == hyp
                    and r["metric_name"] == metric
                    and int(r["n_devices"]) == n_dev
                    and math.isclose(float(r["radius_m"]), radius_m, abs_tol=1e-6)
                    and math.isclose(float(r["app_period_s"]), period_s, abs_tol=1e-6)
                ):
                    return r
            return None

        desired: list[tuple[str, str, int, float, float]] = [
            # H2: ADR vs RANDOM (R=2000m)
            *[("H2", "pdr_end_to_end", n, 2000.0, p_fast) for n in rep_ns],
            ("H2", "pdr_end_to_end", n_hi, 2000.0, p_slow),
            ("H2", "energy_per_delivered_packet_j", n_hi, 2000.0, p_fast),
            # H2-DIST: ADR vs DISTANCE (R=2000m and E-R 6000m)
            ("H2-DIST", "pdr_end_to_end", n_lo, 2000.0, p_fast),
            ("H2-DIST", "pdr_end_to_end", n_hi, 2000.0, p_fast),
            ("H2-DIST", "pdr_end_to_end", n_lo, 6000.0, p_slow),
            ("H2-DIST", "pdr_end_to_end", n_hi, 6000.0, p_slow),
            # H3: DC_ON vs DC_OFF (ADR, 60s)
            ("H3", "dc_block_rate", n_h3_lo, 2000.0, p_fast),
            ("H3", "dc_block_rate", n_h3_hi, 2000.0, p_fast),
            ("H3", "pdr_end_to_end", n_h3_lo, 2000.0, p_fast),
            ("H3", "pdr_end_to_end", n_h3_mid, 2000.0, p_fast),
            ("H3", "pdr_end_to_end", n_h3_hi, 2000.0, p_fast),
            ("H3", "mean_e2e_delay_ms", n_h3_mid, 2000.0, p_fast),
            ("H3", "energy_per_delivered_packet_j", n_h3_hi, 2000.0, p_fast),
        ]

        selected: list[dict[str, str]] = []
        seen_keys: set[tuple[str, str, int, float, float]] = set()
        for key in desired:
            if key in seen_keys:
                continue
            found = _find(*key)
            if found is not None:
                seen_keys.add(key)
                selected.append(found)

        df_val = int(selected[0]["degrees_of_freedom"]) if selected else 29
        n_pairs = int(selected[0]["n_pairs"]) if selected else 30

        lines: list[str] = [
            "% Gerado por LaTeXTableGenerator (sem transcricao manual).",
            "\\begin{table}[!htb]",
            "  \\centering",
            "  \\scriptsize",
            "  \\setlength{\\tabcolsep}{3.5pt}",
            (
                "  \\caption{Síntese dos testes $t$ pareados por $\\mathrm{RngRun}$ "
                f"($n = {n_pairs}$, $\\nu = {df_val}$, $\\alpha = 0{{,}}05$) para "
                "$H_2$, $\\mathrm{H2\\text{-}DIST}$ e $H_3$.}"
            ),
            "  \\label{tab:testes_pareados}",
            "  \\begin{tabular}{@{}lllrrrrl@{}}",
            "    \\toprule",
            (
                "    \\textbf{Contraste} & \\textbf{Estrato} & \\textbf{Métrica} & "
                "$\\bar{d}$ & \\textbf{IC 95\\% ($\\bar{d}$)} & "
                "$t$ & $p$-valor & \\textbf{Sig.} \\\\"
            ),
            "    \\midrule",
        ]

        prev_hyp: str | None = None
        for r in selected:
            hyp = r["hypothesis_id"]
            if prev_hyp is not None and hyp != prev_hyp:
                lines.append("    \\midrule")
            prev_hyp = hyp

            metric = r["metric_name"]
            mean_diff_f = float(r["mean_diff"])
            lo_f = float(r["ci95_diff_lower"])
            hi_f = float(r["ci95_diff_upper"])
            if metric == "mean_e2e_delay_ms":
                dec = 1
            elif metric == "energy_per_delivered_packet_j":
                dec = 2
            elif r["significant"] == "True" and min(abs(lo_f), abs(hi_f)) < 5.0e-5:
                dec = 5
            else:
                dec = 4
            mean_d = _fmt_num(mean_diff_f, dec, signed=True)
            lo_d = _fmt_num(lo_f, dec)
            hi_d = _fmt_num(hi_f, dec)
            t_val = float(r["t_statistic"])
            t_str = "$\\pm\\infty$" if math.isinf(t_val) else _fmt_num(t_val, 2)
            p_str = _fmt_p_value(float(r["p_value"]))
            sig_str = "Sim" if r["significant"] == "True" else "Não"

            rad_km = int(round(float(r["radius_m"]) / 1000.0))
            per_s = int(round(float(r["app_period_s"])))
            stratum = f"$N={int(r['n_devices'])}$, {rad_km}\\,km, {per_s}\\,s"
            hyp_tex = (
                "$H_2$ (ADR--RND)"
                if hyp == "H2"
                else ("H2-D (ADR--DST)" if hyp == "H2-DIST" else "$H_3$ (DC on--off)")
            )
            metric_tex = _METRIC_LABELS.get(metric, metric)
            lines.append(
                f"    {hyp_tex} & {stratum} & {metric_tex} & "
                f"{mean_d} & [{lo_d}; {hi_d}] & {t_str} & {p_str} & {sig_str} \\\\"
            )

        lines.extend(
            [
                "    \\bottomrule",
                "  \\end{tabular}",
                "\\end{table}",
                "",
            ]
        )
        return "\n".join(lines)

    def _render_tab04_anova(self, anova_h1: dict[str, Any]) -> str:
        """Render booktabs three-way ANOVA (eta^2 % and F significance) + H1 note."""
        anova_map: dict[str, Any] = anova_h1["three_way_anova"]
        h1_map: dict[str, Any] = anova_h1.get("h1_regression", {})

        first_tbl = next(iter(anova_map.values()))
        total_df = int(first_tbl["total_df"])
        reps = int(first_tbl["replications"])
        a_n = len(first_tbl["factor_a_levels"])
        b_n = len(first_tbl["factor_b_levels"])
        c_n = len(first_tbl["factor_c_levels"])
        total_n = total_df + 1

        # Build lookup: (metric, source) -> component dict
        comp_by: dict[tuple[str, str], dict[str, Any]] = {}
        df_by_src: dict[str, int] = {}
        for metric_key, _ in _ANOVA_METRICS:
            tbl = anova_map[metric_key]
            for comp in tbl["components"]:
                src = str(comp["source"])
                comp_by[(metric_key, src)] = comp
                df_by_src[src] = int(comp["df"])

        h1_notes: list[str] = []
        for per_key in sorted(h1_map, key=lambda k: float(k)):
            h1 = h1_map[per_key]
            b1 = _fmt_num(float(h1["slope_beta1"]), 4).replace(",", "{,}")
            r2_log = _fmt_num(float(h1["r_squared_log"]), 4).replace(",", "{,}")
            r2_lin = _fmt_num(float(h1["r_squared_linear"]), 4).replace(",", "{,}")
            h1_notes.append(
                f"$T_{{\\mathrm{{app}}}}={per_key}$\\,s: "
                f"$\\beta_1={b1}$, $R^2_{{\\log}}={r2_log}$ "
                f"vs.\\ $R^2_{{\\mathrm{{lin}}}}={r2_lin}$"
            )
        h1_footer = "; ".join(h1_notes)

        header_metrics = " & ".join(f"\\textbf{{{lbl}}}" for _, lbl in _ANOVA_METRICS)
        lines: list[str] = [
            "% Gerado por LaTeXTableGenerator (sem transcricao manual).",
            "\\begin{table}[!htb]",
            "  \\centering",
            "  \\scriptsize",
            "  \\setlength{\\tabcolsep}{4.5pt}",
            (
                "  \\caption{ANOVA fatorial de três fatores "
                f"(${a_n} \\times {b_n} \\times {c_n}$, $r = {reps}$, "
                f"$n = {total_n}$): parcela de variação explicada "
                "$\\eta^2$ (\\%) e significância do teste $F$.}"
            ),
            "  \\label{tab:anova_fatorial}",
            "  \\begin{tabular}{@{}lrrrrrr@{}}",
            "    \\toprule",
            f"    \\textbf{{Fonte de variação}} & $\\nu$ & {header_metrics} \\\\",
            "    \\midrule",
        ]

        for src_key, src_label in _ANOVA_SOURCES:
            if src_key == "Error":
                lines.append("    \\midrule")
            df_s = df_by_src[src_key]
            cells: list[str] = []
            for metric_key, _ in _ANOVA_METRICS:
                comp = comp_by[(metric_key, src_key)]
                eta_pct = _fmt_num(100.0 * float(comp["eta_squared"]), 2)
                stars = _sig_stars(comp["p_value"])
                cells.append(f"{eta_pct}{stars}")
            lines.append(f"    {src_label} & {df_s} & {' & '.join(cells)} \\\\")

        lines.extend(
            [
                "    \\midrule",
                (
                    f"    \\textbf{{Total}} & \\textbf{{{total_df}}} & "
                    "\\textbf{100,00} & \\textbf{100,00} & \\textbf{100,00} & "
                    "\\textbf{100,00} & \\textbf{100,00} \\\\"
                ),
                "    \\bottomrule",
                "  \\end{tabular}",
                "  \\vspace{2pt}",
                (
                    "  \\parbox{0.98\\textwidth}{\\tiny\\textit{Notas:} "
                    "$^{***}\\,p < 0{,}001$; $^{**}\\,p < 0{,}01$; "
                    "$^{*}\\,p < 0{,}05$. "
                    f"Regressão $H_1$ (RANDOM, $R=2$\\,km): {h1_footer}.}}"
                ),
                "\\end{table}",
                "",
            ]
        )
        return "\n".join(lines)
