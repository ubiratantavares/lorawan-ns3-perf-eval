"""Parallel campaign analysis service and deterministic exporter (RF-009, RNF-001)."""

import csv
import hashlib
import io
import json
import os
import uuid
from collections.abc import Mapping, Sequence
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from pathlib import Path

from src.adapters.driven.filesystem_results_adapter import FileSystemResultsAdapter
from src.adapters.driven.schema_validator import JsonSchemaContractValidator
from src.adapters.driven.yaml_config_loader import YamlConfigLoader
from src.core.domain.exceptions import CampaignAuditError, ScenarioValidationError
from src.core.services.campaign_auditor import (
    AuditedRunDigest,
    CampaignCompletenessChecker,
)
from src.core.services.campaign_expander import CampaignExpander
from src.core.services.conservation_checker import PacketConservationChecker
from src.core.services.metrics_calculator import (
    MetricsCalculator,
    RunMetricsReport,
    derive_point_id,
)
from src.core.services.statistical_engine import (
    CampaignAnalysisBundle,
    StatisticalEngine,
)

_EXPECTED_SCENARIO_FILES = frozenset(
    {"scenario.json", "metadata.json", "packets.csv", "nodes.csv"}
)

RUN_METRICS_COLUMNS: tuple[str, ...] = (
    "scenario_id",
    "point_id",
    "block",
    "rng_seed",
    "rng_run",
    "n_devices",
    "radius_m",
    "sf_strategy",
    "app_period_s",
    "payload_bytes",
    "duty_cycle_enabled",
    "warmup_seconds",
    "effective_duration_s",
    "steady_generated_count",
    "steady_transmitted_count",
    "steady_delivered_count",
    "steady_collision_count",
    "steady_under_sensitivity_count",
    "steady_no_more_receivers_count",
    "steady_gw_tx_busy_count",
    "steady_dc_blocked_count",
    "pdr_end_to_end",
    "pdr_phy",
    "goodput_bps",
    "mean_e2e_delay_ms",
    "mean_phy_delay_ms",
    "total_steady_energy_j",
    "energy_per_delivered_packet_j",
    "collision_rate_phy",
    "dc_block_rate",
    "jfi_global",
    "jfi_phy_global",
    "nodes_sf_changed_fraction",
    "mean_sf_final",
    "steady_sf_drift",
)

POINT_STATISTICS_COLUMNS: tuple[str, ...] = (
    "point_id",
    "block",
    "n_devices",
    "radius_m",
    "sf_strategy",
    "app_period_s",
    "duty_cycle_enabled",
    "metric_name",
    "metric_category",
    "sample_size",
    "mean",
    "variance",
    "std_dev",
    "t_critical",
    "ci95_half_width",
    "ci95_lower",
    "ci95_upper",
    "min",
    "p10",
    "q1",
    "median",
    "q3",
    "p90",
    "max",
    "siqr",
)

STRATIFIED_JFI_COLUMNS: tuple[str, ...] = (
    "point_id",
    "block",
    "n_devices",
    "radius_m",
    "sf_strategy",
    "app_period_s",
    "duty_cycle_enabled",
    "ring_id",
    "lower_bound_m",
    "upper_bound_m",
    "sample_size",
    "node_count_mean",
    "jfi_pdr_e2e_mean",
    "jfi_pdr_e2e_std",
    "jfi_pdr_e2e_ci95_lower",
    "jfi_pdr_e2e_ci95_upper",
    "mean_pdr_e2e_mean",
    "mean_pdr_e2e_std",
    "mean_pdr_e2e_ci95_lower",
    "mean_pdr_e2e_ci95_upper",
    "mean_pdr_phy_mean",
    "mean_pdr_phy_ci95_lower",
    "mean_pdr_phy_ci95_upper",
    "mean_energy_j_mean",
    "mean_energy_j_ci95_lower",
    "mean_energy_j_ci95_upper",
)

SF_DISTRIBUTION_COLUMNS: tuple[str, ...] = (
    "point_id",
    "block",
    "n_devices",
    "radius_m",
    "sf_strategy",
    "app_period_s",
    "duty_cycle_enabled",
    "spreading_factor",
    "sample_size",
    "tx_share_mean",
    "tx_share_std",
    "tx_share_ci95_lower",
    "tx_share_ci95_upper",
    "collision_rate_sf_mean",
    "collision_rate_sf_std",
    "collision_rate_sf_ci95_lower",
    "collision_rate_sf_ci95_upper",
    "collision_share_mean",
    "collision_share_ci95_lower",
    "collision_share_ci95_upper",
    "dc_blocked_count_mean",
    "final_node_share_mean",
    "final_node_share_std",
    "final_node_share_ci95_lower",
    "final_node_share_ci95_upper",
)

HYPOTHESIS_PAIRED_TESTS_COLUMNS: tuple[str, ...] = (
    "hypothesis_id",
    "block_pair",
    "n_devices",
    "radius_m",
    "app_period_s",
    "system_a_label",
    "system_b_label",
    "point_id_a",
    "point_id_b",
    "metric_name",
    "n_pairs",
    "mean_a",
    "mean_b",
    "mean_diff",
    "std_diff",
    "ci95_diff_lower",
    "ci95_diff_upper",
    "t_statistic",
    "degrees_of_freedom",
    "p_value",
    "alpha",
    "significant",
    "relative_gain_pct",
)


def _fmt(value: object) -> str:
    """Deterministic lossless CSV formatting for IEEE floats, ints, bools, None."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "True" if value else "False"
    if isinstance(value, float):
        return repr(value)
    return str(value)


def _inspect_scenario_dir_files(scen_dir: Path) -> int:
    entries = list(scen_dir.iterdir())
    entry_names = frozenset(entry.name for entry in entries)
    if entry_names != _EXPECTED_SCENARIO_FILES:
        missing = sorted(_EXPECTED_SCENARIO_FILES - entry_names)
        extra = sorted(entry_names - _EXPECTED_SCENARIO_FILES)
        raise CampaignAuditError(
            f"Scenario directory {scen_dir} must contain exact 4 artifacts; "
            f"missing={missing}, extra={extra}"
        )
    disk_bytes = 0
    for entry in entries:
        if entry.is_symlink() or not entry.is_file():
            raise CampaignAuditError(
                f"Non-regular file entry {entry} inside {scen_dir}"
            )
        size = entry.stat().st_size
        if size <= 0:
            raise CampaignAuditError(
                f"Empty artifact file (0 bytes) {entry} inside {scen_dir}"
            )
        disk_bytes += size
    return disk_bytes


def _analyze_scenario_worker(
    campaign_id: str,
    scenario_id: str,
    block: str,
    output_root: Path,
    schemas_dir: Path,
) -> tuple[AuditedRunDigest, RunMetricsReport]:
    """Top-level picklable worker returning lightweight (digest, report) in O(1) RAM."""
    scen_dir = output_root / campaign_id / scenario_id
    disk_bytes = _inspect_scenario_dir_files(scen_dir)
    packets_sha256 = hashlib.sha256((scen_dir / "packets.csv").read_bytes()).hexdigest()
    nodes_sha256 = hashlib.sha256((scen_dir / "nodes.csv").read_bytes()).hexdigest()

    validator = JsonSchemaContractValidator(schemas_dir)
    repository = FileSystemResultsAdapter(
        output_root=output_root,
        validator=validator,
    )
    run = repository.load_run(campaign_id, scenario_id)
    PacketConservationChecker().verify(
        run.packets,
        run.nodes,
        expected_gateways=run.scenario.topology.n_gateways,
    )
    report = MetricsCalculator().compute(run, block=block)
    digest = AuditedRunDigest(
        scenario=run.scenario,
        metadata=run.metadata,
        node_count=len(run.nodes),
        disk_bytes=disk_bytes,
        packets_sha256=packets_sha256,
        nodes_sha256=nodes_sha256,
    )
    return digest, report


def _execute_analysis_workers(
    *,
    campaign_id: str,
    tasks: Sequence[tuple[str, str]],
    output_root: Path,
    schemas_dir: Path,
    max_workers: int,
) -> list[tuple[AuditedRunDigest, RunMetricsReport]]:
    if not tasks:
        return []
    if max_workers == 1:
        return [
            _analyze_scenario_worker(
                campaign_id,
                sid,
                block,
                output_root,
                schemas_dir,
            )
            for sid, block in tasks
        ]

    results: list[tuple[AuditedRunDigest, RunMetricsReport]] = []
    pending_iter = iter(tasks)
    in_flight: set[Future[tuple[AuditedRunDigest, RunMetricsReport]]] = set()

    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        for _ in range(min(max_workers, len(tasks))):
            sid, block = next(pending_iter)
            in_flight.add(
                executor.submit(
                    _analyze_scenario_worker,
                    campaign_id,
                    sid,
                    block,
                    output_root,
                    schemas_dir,
                )
            )
        try:
            while in_flight:
                done, in_flight = wait(in_flight, return_when=FIRST_COMPLETED)
                for future in done:
                    results.append(future.result())
                    next_item = next(pending_iter, None)
                    if next_item is not None:
                        next_sid, next_block = next_item
                        in_flight.add(
                            executor.submit(
                                _analyze_scenario_worker,
                                campaign_id,
                                next_sid,
                                next_block,
                                output_root,
                                schemas_dir,
                            )
                        )
        except BaseException:
            for pending_future in in_flight:
                pending_future.cancel()
            raise

    return results


def _write_atomic_bytes(target_path: Path, payload: bytes) -> str:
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
    return hashlib.sha256(payload).hexdigest()


def _serialize_csv_bytes(
    header: Sequence[str],
    rows: Sequence[Sequence[object]],
) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header)
    for row in rows:
        writer.writerow([_fmt(val) for val in row])
    return buf.getvalue().encode("utf-8")


def _serialize_json_bytes(payload: Mapping[str, object]) -> bytes:
    text = json.dumps(payload, indent=2, allow_nan=False) + "\n"
    return text.encode("utf-8")


class CampaignAnalysisService:
    """Driving adapter implementing IAnalysisService in O(max_workers) RAM."""

    def __init__(
        self,
        validator: JsonSchemaContractValidator | None = None,
        statistical_engine: StatisticalEngine | None = None,
    ) -> None:
        self._validator = validator or JsonSchemaContractValidator()
        self._engine = statistical_engine or StatisticalEngine()

    def analyze_campaign(
        self,
        campaign_yaml_path: str,
        campaign_dir: str,
        *,
        max_workers: int = 1,
        confidence_level: float = 0.95,
        alpha: float = 0.05,
        allow_dirty: bool = False,
    ) -> CampaignAnalysisBundle:
        """Audit, aggregate, and infer statistics over a persisted campaign."""
        if isinstance(max_workers, bool) or max_workers < 1:
            raise ScenarioValidationError(
                f"max_workers must be an integer >= 1, got {max_workers!r}"
            )

        resolved_dir = Path(campaign_dir).resolve()
        if not resolved_dir.is_dir():
            raise FileNotFoundError(f"Campaign directory not found: {resolved_dir}")

        loader = YamlConfigLoader(validator=self._validator)
        expander = CampaignExpander()
        campaign_dict = loader.load_campaign_dict(Path(campaign_yaml_path))
        expected_campaign_id = expander.extract_campaign_id(campaign_dict)
        if resolved_dir.name != expected_campaign_id:
            raise CampaignAuditError(
                f"Campaign directory name {resolved_dir.name!r} does not match "
                f"YAML campaign_id {expected_campaign_id!r}"
            )

        all_blocks = expander.expand_by_block(campaign_dict, include_degenerate=False)

        # Deterministic sort order matching CampaignExpander
        sort_key_by_sid: dict[str, tuple[int, int, int, str]] = {}
        block_by_sid: dict[str, str] = {}
        point_index_map: dict[tuple[int, str], int] = {}
        for block_idx, (block_id, specs) in enumerate(all_blocks.items()):
            for spec in specs:
                point_id = derive_point_id(spec.scenario_id)
                pt_key = (block_idx, point_id)
                if pt_key not in point_index_map:
                    point_index_map[pt_key] = len(point_index_map)
                sort_key_by_sid[spec.scenario_id] = (
                    block_idx,
                    point_index_map[pt_key],
                    spec.stochastic.rng_run,
                    spec.scenario_id,
                )
                block_by_sid[spec.scenario_id] = block_id

        # Inspect directory entries strictly (reject .tmp_*, stray files, symlinks)
        scenario_dirs: list[Path] = []
        for entry in sorted(resolved_dir.iterdir()):
            if entry.name.startswith(".tmp_"):
                raise CampaignAuditError(
                    f"Orphan temporary staging entry found in "
                    f"{resolved_dir}: {entry.name}"
                )
            if entry.is_symlink() or not entry.is_dir() or entry.name.startswith("."):
                raise CampaignAuditError(
                    f"Unexpected stray file or hidden entry in "
                    f"{resolved_dir}: {entry.name}"
                )
            scenario_dirs.append(entry)

        present_ids = {d.name for d in scenario_dirs}
        expected_ids = set(block_by_sid.keys())
        missing = sorted(expected_ids - present_ids)
        unexpected = sorted(present_ids - expected_ids)
        if missing or unexpected:
            raise CampaignAuditError(
                f"Campaign completeness check failed for {expected_campaign_id!r}: "
                f"expected={len(expected_ids)}, found={len(present_ids)}, "
                f"missing={len(missing)} ({missing[:5]}), "
                f"unexpected={len(unexpected)} ({unexpected[:5]})"
            )

        for scen_dir in scenario_dirs:
            _inspect_scenario_dir_files(scen_dir)

        tasks = [
            (sid, block_by_sid[sid])
            for sid in sorted(expected_ids, key=lambda s: sort_key_by_sid[s])
        ]
        pairs = _execute_analysis_workers(
            campaign_id=expected_campaign_id,
            tasks=tasks,
            output_root=resolved_dir.parent,
            schemas_dir=self._validator.schemas_dir,
            max_workers=max_workers,
        )

        digests = [digest for digest, _ in pairs]
        summary = CampaignCompletenessChecker().verify(
            campaign_id=expected_campaign_id,
            expected_by_block=all_blocks,
            digests=digests,
            allow_dirty=allow_dirty,
        )

        ordered_reports = [
            report
            for _, report in sorted(
                pairs,
                key=lambda item: sort_key_by_sid[item[1].scenario_id],
            )
        ]

        return self._engine.analyze_runs(
            expected_campaign_id,
            ordered_reports,
            expected_runs=summary.expected_runs,
            unique_git_commits=summary.unique_git_commits,
            dirty_runs_count=summary.dirty_runs_count,
            confidence_level=confidence_level,
            alpha=alpha,
        )

    def export_bundle(
        self,
        bundle: CampaignAnalysisBundle,
        output_dir: str | Path,
    ) -> dict[str, str]:
        """Atomically export all 7 deterministic artifacts and return SHA-256 map."""
        out_path = Path(output_dir).resolve()
        out_path.mkdir(parents=True, exist_ok=True)
        artifact_sha256: dict[str, str] = {}

        # 1. run_metrics.csv (35 columns)
        run_rows = [
            (
                r.scenario_id,
                r.point_id,
                r.block,
                r.rng_seed,
                r.rng_run,
                r.n_devices,
                r.radius_m,
                r.sf_strategy,
                r.app_period_s,
                r.payload_bytes,
                r.duty_cycle_enabled,
                r.warmup_seconds,
                r.effective_duration_s,
                r.steady_generated_count,
                r.steady_transmitted_count,
                r.steady_delivered_count,
                r.steady_collision_count,
                r.steady_under_sensitivity_count,
                r.steady_no_more_receivers_count,
                r.steady_gw_tx_busy_count,
                r.steady_dc_blocked_count,
                r.pdr_end_to_end,
                r.pdr_phy,
                r.goodput_bps,
                r.mean_e2e_delay_ms,
                r.mean_phy_delay_ms,
                r.total_steady_energy_j,
                r.energy_per_delivered_packet_j,
                r.collision_rate_phy,
                r.dc_block_rate,
                r.jfi_global,
                r.jfi_phy_global,
                r.nodes_sf_changed_fraction,
                r.mean_sf_final,
                r.steady_sf_drift,
            )
            for r in bundle.run_reports
        ]
        artifact_sha256["run_metrics.csv"] = _write_atomic_bytes(
            out_path / "run_metrics.csv",
            _serialize_csv_bytes(RUN_METRICS_COLUMNS, run_rows),
        )

        # 2. point_statistics.csv (25 columns)
        point_rows = [
            (
                row.point_id,
                row.block,
                row.n_devices,
                row.radius_m,
                row.sf_strategy,
                row.app_period_s,
                row.duty_cycle_enabled,
                row.metric_name,
                row.metric_category,
                row.summary.ci.sample_size,
                row.summary.ci.mean,
                row.summary.ci.variance,
                row.summary.ci.std_dev,
                row.summary.ci.t_critical,
                row.summary.ci.half_width,
                row.summary.ci.lower,
                row.summary.ci.upper,
                row.summary.min_val,
                row.summary.p10,
                row.summary.q1,
                row.summary.median,
                row.summary.q3,
                row.summary.p90,
                row.summary.max_val,
                row.summary.siqr,
            )
            for row in bundle.point_statistics
        ]
        artifact_sha256["point_statistics.csv"] = _write_atomic_bytes(
            out_path / "point_statistics.csv",
            _serialize_csv_bytes(POINT_STATISTICS_COLUMNS, point_rows),
        )

        # 3. stratified_jfi_statistics.csv (26 columns)
        jfi_rows = [
            (
                row.point_id,
                row.block,
                row.n_devices,
                row.radius_m,
                row.sf_strategy,
                row.app_period_s,
                row.duty_cycle_enabled,
                row.ring_id,
                row.lower_bound_m,
                row.upper_bound_m,
                row.sample_size,
                row.node_count_mean,
                row.jfi_pdr_e2e_ci.mean,
                row.jfi_pdr_e2e_ci.std_dev,
                row.jfi_pdr_e2e_ci.lower,
                row.jfi_pdr_e2e_ci.upper,
                row.mean_pdr_e2e_ci.mean,
                row.mean_pdr_e2e_ci.std_dev,
                row.mean_pdr_e2e_ci.lower,
                row.mean_pdr_e2e_ci.upper,
                row.mean_pdr_phy_ci.mean,
                row.mean_pdr_phy_ci.lower,
                row.mean_pdr_phy_ci.upper,
                row.mean_energy_j_ci.mean,
                row.mean_energy_j_ci.lower,
                row.mean_energy_j_ci.upper,
            )
            for row in bundle.stratified_jfi_statistics
        ]
        artifact_sha256["stratified_jfi_statistics.csv"] = _write_atomic_bytes(
            out_path / "stratified_jfi_statistics.csv",
            _serialize_csv_bytes(STRATIFIED_JFI_COLUMNS, jfi_rows),
        )

        # 4. sf_distribution_statistics.csv (25 columns)
        sf_rows = [
            (
                row.point_id,
                row.block,
                row.n_devices,
                row.radius_m,
                row.sf_strategy,
                row.app_period_s,
                row.duty_cycle_enabled,
                row.spreading_factor,
                row.sample_size,
                row.tx_share_ci.mean,
                row.tx_share_ci.std_dev,
                row.tx_share_ci.lower,
                row.tx_share_ci.upper,
                row.collision_rate_sf_ci.mean,
                row.collision_rate_sf_ci.std_dev,
                row.collision_rate_sf_ci.lower,
                row.collision_rate_sf_ci.upper,
                row.collision_share_ci.mean,
                row.collision_share_ci.lower,
                row.collision_share_ci.upper,
                row.dc_blocked_count_mean,
                row.final_node_share_ci.mean,
                row.final_node_share_ci.std_dev,
                row.final_node_share_ci.lower,
                row.final_node_share_ci.upper,
            )
            for row in bundle.sf_distribution_statistics
        ]
        artifact_sha256["sf_distribution_statistics.csv"] = _write_atomic_bytes(
            out_path / "sf_distribution_statistics.csv",
            _serialize_csv_bytes(SF_DISTRIBUTION_COLUMNS, sf_rows),
        )

        # 5. hypothesis_paired_tests.csv (23 columns)
        paired_rows = [
            (
                row.hypothesis_id,
                row.block_pair,
                row.n_devices,
                row.radius_m,
                row.app_period_s,
                row.system_a_label,
                row.system_b_label,
                row.point_id_a,
                row.point_id_b,
                row.metric_name,
                row.result.n_pairs,
                row.result.mean_a,
                row.result.mean_b,
                row.result.mean_diff,
                row.result.std_diff,
                row.result.ci_diff.lower,
                row.result.ci_diff.upper,
                row.result.t_statistic,
                row.result.degrees_of_freedom,
                row.result.p_value,
                row.result.alpha,
                row.result.significant,
                row.result.relative_gain_pct,
            )
            for row in bundle.hypothesis_paired_tests
        ]
        artifact_sha256["hypothesis_paired_tests.csv"] = _write_atomic_bytes(
            out_path / "hypothesis_paired_tests.csv",
            _serialize_csv_bytes(HYPOTHESIS_PAIRED_TESTS_COLUMNS, paired_rows),
        )

        # 6. factorial_anova_and_h1.json
        anova_h1_payload: dict[str, object] = {
            "campaign_id": bundle.campaign_id,
            "three_way_anova": {
                metric: table.to_dict()
                for metric, table in bundle.three_way_anova.items()
            },
            "h1_regression": {
                period: res.to_dict() for period, res in bundle.h1_regression.items()
            },
        }
        artifact_sha256["factorial_anova_and_h1.json"] = _write_atomic_bytes(
            out_path / "factorial_anova_and_h1.json",
            _serialize_json_bytes(anova_h1_payload),
        )

        # 7. sprint07_analysis_report.json
        report_payload: dict[str, object] = {
            "campaign_id": bundle.campaign_id,
            "expected_runs": bundle.expected_runs,
            "found_runs": bundle.found_runs,
            "unique_git_commits": list(bundle.unique_git_commits),
            "dirty_runs_count": bundle.dirty_runs_count,
            "confidence_level": bundle.confidence_level,
            "alpha": bundle.alpha,
            "artifact_sha256": artifact_sha256,
            "hypotheses_overview": bundle.hypotheses_overview,
        }
        report_sha = _write_atomic_bytes(
            out_path / "sprint07_analysis_report.json",
            _serialize_json_bytes(report_payload),
        )
        return {**artifact_sha256, "sprint07_analysis_report.json": report_sha}
