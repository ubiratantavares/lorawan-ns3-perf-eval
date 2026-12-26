"""Command-line driving adapter for LoRaWAN ns-3 campaign validation and execution."""

import argparse
import hashlib
import json
import os
import sys
import time
import uuid
from collections.abc import Mapping, Sequence
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from pathlib import Path

from src.adapters.driven.filesystem_results_adapter import FileSystemResultsAdapter
from src.adapters.driven.latex_table_generator import LaTeXTableGenerator
from src.adapters.driven.sbc_figure_generator import (
    SbcFigureGenerator,
    validate_processed_manifest,
)
from src.adapters.driven.schema_validator import JsonSchemaContractValidator
from src.adapters.driven.subprocess_ns3_adapter import (
    SubprocessNs3Adapter,
    recommend_parallel_workers,
    resolve_git_provenance,
    resolve_host_info,
)
from src.adapters.driven.yaml_config_loader import YamlConfigLoader
from src.adapters.driving.analysis_service import CampaignAnalysisService
from src.adapters.driving.orchestrator import (
    ExperimentOrchestrator,
    ProcessWorkerConfig,
)
from src.core.domain.entities import RunMetadata, ScenarioSpec
from src.core.domain.exceptions import (
    CampaignAuditError,
    DomainError,
    ScenarioValidationError,
)
from src.core.services.calibration_auditor import CalibrationAuditor
from src.core.services.campaign_auditor import (
    AuditedRunDigest,
    CampaignCompletenessChecker,
)
from src.core.services.campaign_expander import CampaignExpander
from src.core.services.conservation_checker import PacketConservationChecker
from src.core.services.warmup_filter import WarmupFilter

_EXPECTED_SCENARIO_FILES = frozenset(
    {"scenario.json", "metadata.json", "packets.csv", "nodes.csv"}
)


def _format_hms(seconds: float) -> str:
    total_s = max(0, round(seconds))
    hours, rem = divmod(total_s, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def _select_campaign_blocks(
    blocks_map: Mapping[str, tuple[ScenarioSpec, ...]],
    requested_blocks: Sequence[str] | None,
) -> dict[str, tuple[ScenarioSpec, ...]]:
    if not requested_blocks:
        return dict(blocks_map)
    unknown = [b for b in requested_blocks if b not in blocks_map]
    if unknown:
        valid = ", ".join(blocks_map.keys())
        raise ScenarioValidationError(
            f"Unknown --block {unknown[0]!r}; valid blocks: {valid}"
        )
    selected_set = set(requested_blocks)
    return {
        block_id: specs
        for block_id, specs in blocks_map.items()
        if block_id in selected_set
    }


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


def _audit_scenario_worker(
    campaign_id: str,
    scenario_id: str,
    output_root: Path,
    schemas_dir: Path,
) -> AuditedRunDigest:
    """Top-level picklable worker validating one run and returning a small digest."""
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
    warmup_filter = WarmupFilter()
    warmup_filter.apply(run)
    if scenario_id.startswith("d_single_"):
        CalibrationAuditor(warmup_filter=warmup_filter).assert_d_single_ca003(run)

    return AuditedRunDigest(
        scenario=run.scenario,
        metadata=run.metadata,
        node_count=len(run.nodes),
        disk_bytes=disk_bytes,
        packets_sha256=packets_sha256,
        nodes_sha256=nodes_sha256,
    )


def _execute_audit_workers(
    *,
    campaign_id: str,
    scenario_ids: Sequence[str],
    output_root: Path,
    schemas_dir: Path,
    max_workers: int,
) -> list[AuditedRunDigest]:
    if not scenario_ids:
        return []
    if max_workers == 1:
        return [
            _audit_scenario_worker(
                campaign_id,
                sid,
                output_root,
                schemas_dir,
            )
            for sid in scenario_ids
        ]

    digests: list[AuditedRunDigest] = []
    pending_iter = iter(scenario_ids)
    in_flight: set[Future[AuditedRunDigest]] = set()

    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        for _ in range(min(max_workers, len(scenario_ids))):
            sid = next(pending_iter)
            in_flight.add(
                executor.submit(
                    _audit_scenario_worker,
                    campaign_id,
                    sid,
                    output_root,
                    schemas_dir,
                )
            )
        try:
            while in_flight:
                done, in_flight = wait(in_flight, return_when=FIRST_COMPLETED)
                for future in done:
                    digests.append(future.result())
                    next_sid = next(pending_iter, None)
                    if next_sid is not None:
                        in_flight.add(
                            executor.submit(
                                _audit_scenario_worker,
                                campaign_id,
                                next_sid,
                                output_root,
                                schemas_dir,
                            )
                        )
        except BaseException:
            for pending_future in in_flight:
                pending_future.cancel()
            raise

    return digests


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser for campaign validation, execution, and auditing."""
    parser = argparse.ArgumentParser(
        prog="lorawan-eval",
        description="Hexagonal LoRaWAN ns-3.48 campaign orchestrator (CT-001..003).",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    val_parser = subparsers.add_parser(
        "validate-campaign",
        help="Expand a campaign YAML and validate all generated CT-001 scenarios.",
    )
    val_parser.add_argument(
        "--campaign",
        type=Path,
        required=True,
        help="Path to campaign YAML (e.g., configs/campaigns/main_factorial.yaml).",
    )
    val_parser.add_argument(
        "--include-degenerate",
        action="store_true",
        help="Also expand and validate degenerate validation scenarios.",
    )

    single_parser = subparsers.add_parser(
        "run-scenario",
        help="Execute a single CT-001 scenario YAML end-to-end.",
    )
    single_parser.add_argument(
        "--scenario",
        type=Path,
        required=True,
        help="Path to CT-001 scenario YAML (e.g., configs/default_scenario.yaml).",
    )
    single_parser.add_argument(
        "--campaign-id",
        type=str,
        required=True,
        help="Campaign identifier directory under --output-root.",
    )
    single_parser.add_argument(
        "--output-root",
        type=Path,
        default=Path("data/raw"),
        help="Base output directory (default: data/raw).",
    )
    single_parser.add_argument(
        "--ns3-binary",
        type=Path,
        default=None,
        help="Optional override path to ns3.48-lorawan-eval-scenario-optimized.",
    )

    camp_parser = subparsers.add_parser(
        "run-campaign",
        help="Expand and execute a campaign YAML sequentially or in parallel.",
    )
    camp_parser.add_argument(
        "--campaign",
        type=Path,
        required=True,
        help="Path to campaign YAML (e.g., configs/campaigns/main_factorial.yaml).",
    )
    camp_parser.add_argument(
        "--campaign-id",
        type=str,
        default=None,
        help="Optional override for campaign_id from YAML.",
    )
    camp_parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help=(
            "Number of parallel worker processes "
            "(default: 1; use 0 for automatic physical-core sizing)."
        ),
    )
    camp_parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional cap on the number of expanded scenarios to execute.",
    )
    camp_parser.add_argument(
        "--block",
        action="append",
        default=None,
        help="Filter execution to experimental block(s) (e.g., factors, E-DC, E-R).",
    )
    camp_parser.add_argument(
        "--resume",
        action="store_true",
        help="Skip already persisted valid scenarios without overwriting (CA-005).",
    )
    camp_parser.add_argument(
        "--require-clean-git",
        action="store_true",
        help="Abort before execution if git working tree is dirty (git_dirty=True).",
    )
    deg_group = camp_parser.add_mutually_exclusive_group()
    deg_group.add_argument(
        "--include-degenerate",
        action="store_true",
        help="Append degenerate validation tests to the campaign batch.",
    )
    deg_group.add_argument(
        "--only-degenerate",
        action="store_true",
        help="Execute only the degenerate validation tests (D-SF12, D-SINGLE, D-NEAR).",
    )
    camp_parser.add_argument(
        "--output-root",
        type=Path,
        default=Path("data/raw"),
        help="Base output directory (default: data/raw).",
    )
    camp_parser.add_argument(
        "--ns3-binary",
        type=Path,
        default=None,
        help="Optional override path to ns3.48-lorawan-eval-scenario-optimized.",
    )

    audit_cal_parser = subparsers.add_parser(
        "audit-calibration",
        help="Audit persisted calibration runs (CA-003, CA-004, CA-006, ADR-003).",
    )
    audit_cal_parser.add_argument(
        "--campaign-dir",
        type=Path,
        required=True,
        help="Path to persisted campaign directory (e.g., data/raw/main_factorial).",
    )

    audit_camp_parser = subparsers.add_parser(
        "audit-campaign",
        help="Audit full or block-scoped campaign completeness in O(max_workers) RAM.",
    )
    audit_camp_parser.add_argument(
        "--campaign",
        type=Path,
        required=True,
        help="Path to campaign YAML (e.g., configs/campaigns/main_factorial.yaml).",
    )
    audit_camp_parser.add_argument(
        "--campaign-dir",
        type=Path,
        required=True,
        help="Path to persisted campaign directory (e.g., data/raw/main_factorial).",
    )
    audit_camp_parser.add_argument(
        "--block",
        action="append",
        default=None,
        help="Audit specific campaign block(s) (e.g., factors, E-DC, E-R).",
    )
    audit_camp_parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Parallel audit worker count (default: 1; use 0 for physical cores).",
    )
    audit_camp_parser.add_argument(
        "--allow-dirty",
        action="store_true",
        help="Allow git_dirty=True in metadata.json during exploratory audits.",
    )
    audit_camp_parser.add_argument(
        "--manifest-out",
        type=Path,
        default=None,
        help="Optional path to write consolidated JSON audit manifest with SHA-256.",
    )

    analyze_parser = subparsers.add_parser(
        "analyze-campaign",
        help=(
            "Compute steady-state metrics, Student-t CIs (CA-007), paired t-tests, "
            "ANOVA, and H1 regression in O(max_workers) RAM."
        ),
    )
    analyze_parser.add_argument(
        "--campaign",
        type=Path,
        required=True,
        help="Path to campaign YAML (e.g., configs/campaigns/main_factorial.yaml).",
    )
    analyze_parser.add_argument(
        "--campaign-dir",
        type=Path,
        required=True,
        help="Path to persisted campaign directory (e.g., data/raw/main_factorial).",
    )
    analyze_parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/processed"),
        help="Directory for atomic deterministic CSV/JSON artifacts.",
    )
    analyze_parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Parallel worker count (default: 1; use 0 for physical cores).",
    )
    analyze_parser.add_argument(
        "--confidence",
        type=float,
        default=0.95,
        help="Confidence level for Student-t intervals (default: 0.95).",
    )
    analyze_parser.add_argument(
        "--alpha",
        type=float,
        default=0.05,
        help="Significance level for paired t-tests (default: 0.05).",
    )
    analyze_parser.add_argument(
        "--allow-dirty",
        action="store_true",
        help="Allow git_dirty=True in metadata.json during exploratory analyses.",
    )

    plot_parser = subparsers.add_parser(
        "plot-campaign",
        help=(
            "Export deterministic SBC vector PDF figures (Raj Jain ch. 10) "
            "and booktabs LaTeX tables from data/processed/."
        ),
    )
    plot_parser.add_argument(
        "--processed-dir",
        type=Path,
        default=Path("data/processed"),
        help="Directory containing the 7 Sprint 7 processed artifacts.",
    )
    plot_parser.add_argument(
        "--figures-dir",
        type=Path,
        default=Path("docs/trabalho/sbc-papers/relatorio-final/figures"),
        help="Output directory for the 6 deterministic vector PDF figures.",
    )
    plot_parser.add_argument(
        "--tables-dir",
        type=Path,
        default=Path("docs/trabalho/sbc-papers/relatorio-final/tables"),
        help="Output directory for the 2 deterministic LaTeX tables.",
    )
    plot_parser.add_argument(
        "--manifest-out",
        type=Path,
        default=Path("data/processed/sprint08_figures_manifest.json"),
        help="Path for atomic JSON manifest recording SHA-256 of all outputs.",
    )
    plot_parser.add_argument(
        "--skip-input-hash-check",
        action="store_true",
        help="Skip Sprint 7 manifest SHA-256 validation (synthetic fixtures only).",
    )

    return parser


def _handle_validate_campaign(args: argparse.Namespace) -> int:
    validator = JsonSchemaContractValidator()
    loader = YamlConfigLoader(validator=validator)
    expander = CampaignExpander()

    campaign_dict = loader.load_campaign_dict(args.campaign)
    campaign_id = expander.extract_campaign_id(campaign_dict)
    blocks = expander.expand_by_block(
        campaign_dict,
        include_degenerate=bool(args.include_degenerate),
    )

    total = 0
    parts: list[str] = []
    for block_name, specs in blocks.items():
        for spec in specs:
            validator.validate_ct001(spec.to_dict())
        parts.append(f"{block_name}={len(specs)}")
        total += len(specs)

    summary = ", ".join(parts)
    print(f"[VALID] campaign_id={campaign_id}: {summary}, total={total}")
    return 0


def _handle_run_scenario(args: argparse.Namespace) -> int:
    validator = JsonSchemaContractValidator()
    loader = YamlConfigLoader(validator=validator)
    scenario = loader.load_scenario(args.scenario)

    runner = SubprocessNs3Adapter(
        binary_path=args.ns3_binary,
        validator=validator,
    )
    repository = FileSystemResultsAdapter(
        output_root=args.output_root,
        validator=validator,
    )
    orchestrator = ExperimentOrchestrator(runner=runner, repository=repository)

    run = orchestrator.run_single(scenario, campaign_id=str(args.campaign_id))
    out_dir = repository.output_root / str(args.campaign_id) / scenario.scenario_id
    print(
        f"[DONE] scenario_id={run.metadata.scenario_id} "
        f"campaign_id={run.metadata.campaign_id} "
        f"packets={len(run.packets)} nodes={len(run.nodes)} "
        f"wall_clock_s={run.metadata.wall_clock_s:.3f} path={out_dir}"
    )
    return 0


def _handle_run_campaign(args: argparse.Namespace) -> int:
    if args.limit is not None and args.limit < 1:
        raise ScenarioValidationError("--limit must be >= 1")
    if args.block and args.only_degenerate:
        raise ScenarioValidationError(
            "--block cannot be combined with --only-degenerate"
        )
    raw_workers = int(args.workers)
    if raw_workers < 0:
        raise ScenarioValidationError(
            "--workers must be >= 0 (use 0 for automatic physical-core sizing)"
        )
    effective_workers = (
        recommend_parallel_workers() if raw_workers == 0 else raw_workers
    )

    validator = JsonSchemaContractValidator()
    loader = YamlConfigLoader(validator=validator)
    expander = CampaignExpander()

    campaign_dict = loader.load_campaign_dict(args.campaign)
    campaign_id = (
        str(args.campaign_id)
        if args.campaign_id is not None
        else expander.extract_campaign_id(campaign_dict)
    )

    if args.only_degenerate:
        scenarios = expander.expand_degenerate(campaign_dict)
    elif args.block:
        blocks_map = expander.expand_by_block(
            campaign_dict,
            include_degenerate=bool(args.include_degenerate),
        )
        selected_blocks = _select_campaign_blocks(blocks_map, args.block)
        scenarios = tuple(spec for specs in selected_blocks.values() for spec in specs)
    else:
        scenarios = expander.expand(
            campaign_dict,
            include_degenerate=bool(args.include_degenerate),
        )

    for spec in scenarios:
        validator.validate_ct001(spec.to_dict())

    if args.limit is not None:
        scenarios = scenarios[: int(args.limit)]

    git_commit, git_dirty = resolve_git_provenance()
    if args.require_clean_git and git_dirty:
        raise ScenarioValidationError(
            "Git working tree is dirty (git_dirty=True); commit or clean "
            "changes before running with --require-clean-git"
        )

    host = resolve_host_info()
    runner = SubprocessNs3Adapter(
        binary_path=args.ns3_binary,
        validator=validator,
        git_commit=git_commit,
        git_dirty=git_dirty,
        host=host,
    )
    repository = FileSystemResultsAdapter(
        output_root=args.output_root,
        validator=validator,
    )
    worker_config = ProcessWorkerConfig(
        ns3_binary_path=runner.binary_path,
        output_root=repository.output_root,
        schemas_dir=validator.schemas_dir,
        git_commit=git_commit,
        git_dirty=git_dirty,
        host=host,
    )
    orchestrator = ExperimentOrchestrator(
        runner=runner,
        repository=repository,
        worker_config=worker_config,
    )

    existing_count = sum(
        1 for spec in scenarios if repository.exists(campaign_id, spec.scenario_id)
    )
    pending_count = len(scenarios) - existing_count
    if args.resume or existing_count == 0:
        print(
            f"[START] campaign_id={campaign_id} total={len(scenarios)} "
            f"existing={existing_count} pending={pending_count} "
            f"workers={effective_workers} git_commit={git_commit} "
            f"git_dirty={git_dirty}",
            flush=True,
        )

    session_t0 = time.perf_counter()

    def _on_progress(
        completed_count: int,
        total_count: int,
        meta: RunMetadata,
    ) -> None:
        session_done = max(1, completed_count - existing_count)
        elapsed_s = max(0.0, time.perf_counter() - session_t0)
        remaining = max(0, total_count - completed_count)
        eta_s = (elapsed_s / session_done) * remaining
        pct = (completed_count / total_count) * 100.0 if total_count > 0 else 100.0
        print(
            f"[PROGRESS] {completed_count}/{total_count} ({pct:.1f}%) "
            f"scenario_id={meta.scenario_id} "
            f"wall_clock_s={meta.wall_clock_s:.1f}s "
            f"elapsed={_format_hms(elapsed_s)} "
            f"eta={_format_hms(eta_s)}",
            flush=True,
        )

    completed = orchestrator.run_campaign(
        scenarios=scenarios,
        campaign_id=campaign_id,
        max_workers=effective_workers,
        skip_existing=bool(args.resume),
        on_progress=_on_progress,
    )
    print(
        f"[DONE] campaign_id={campaign_id} completed={len(completed)} "
        f"workers={effective_workers} output_root={repository.output_root}",
        flush=True,
    )
    return 0


def _handle_audit_calibration(args: argparse.Namespace) -> int:
    campaign_dir = Path(args.campaign_dir).resolve()
    if not campaign_dir.is_dir():
        raise FileNotFoundError(f"Campaign directory not found: {campaign_dir}")

    scenario_dirs = sorted(
        entry
        for entry in campaign_dir.iterdir()
        if entry.is_dir() and not entry.name.startswith(".")
    )
    if not scenario_dirs:
        raise ScenarioValidationError(
            f"No persisted scenario subdirectories found in {campaign_dir}"
        )

    validator = JsonSchemaContractValidator()
    repository = FileSystemResultsAdapter(
        output_root=campaign_dir.parent,
        validator=validator,
    )
    checker = PacketConservationChecker()
    warmup_filter = WarmupFilter()
    auditor = CalibrationAuditor(warmup_filter=warmup_filter)

    campaign_id = campaign_dir.name
    wall_clocks: list[float] = []
    total_bytes = 0

    for scen_dir in scenario_dirs:
        scenario_id = scen_dir.name
        run = repository.load_run(campaign_id, scenario_id)
        checker.verify(
            run.packets,
            run.nodes,
            expected_gateways=run.scenario.topology.n_gateways,
        )
        steady = warmup_filter.apply(run)
        report = (
            auditor.assert_d_single_ca003(run)
            if scenario_id.startswith("d_single_")
            else auditor.evaluate_run(run)
        )
        wall_clocks.append(run.metadata.wall_clock_s)
        total_bytes += sum(
            item.stat().st_size for item in scen_dir.iterdir() if item.is_file()
        )
        print(
            f"[AUDIT] scenario_id={report.scenario_id} "
            f"n_devices={report.n_devices} "
            f"sf_strategy={report.sf_strategy.value} "
            f"PDR_e2e={report.pdr_end_to_end:.4f} "
            f"sf_changed={report.nodes_sf_changed_fraction * 100.0:.1f}% "
            f"mean_sf_final={report.mean_sf_final:.2f} "
            f"steady_sf_drift={report.steady_sf_drift:.4f} "
            f"energy_j={steady.total_steady_energy_j:.4f} "
            f"wall_clock_s={run.metadata.wall_clock_s:.3f}"
        )

    sum_wall = sum(wall_clocks)
    mean_wall = sum_wall / len(wall_clocks)
    max_wall = max(wall_clocks)
    disk_mb = total_bytes / (1024**2)
    print(
        f"[SUMMARY] runs={len(wall_clocks)} "
        f"mean_wall_clock_s={mean_wall:.3f} "
        f"max_wall_clock_s={max_wall:.3f} "
        f"sum_wall_clock_s={sum_wall:.3f} "
        f"disk_mb={disk_mb:.3f}"
    )
    return 0


def _write_atomic_json(target_path: Path, payload: Mapping[str, object]) -> None:
    resolved = target_path.resolve()
    resolved.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = (
        resolved.parent / f".tmp_{resolved.name}_{os.getpid()}_{uuid.uuid4().hex}"
    )
    try:
        tmp_path.write_text(
            json.dumps(payload, indent=2) + "\n",
            encoding="utf-8",
        )
        tmp_path.replace(resolved)
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def _handle_audit_campaign(args: argparse.Namespace) -> int:
    raw_workers = int(args.workers)
    if raw_workers < 0:
        raise ScenarioValidationError(
            "--workers must be >= 0 (use 0 for automatic physical-core sizing)"
        )
    effective_workers = (
        recommend_parallel_workers() if raw_workers == 0 else raw_workers
    )

    campaign_dir = Path(args.campaign_dir).resolve()
    if not campaign_dir.is_dir():
        raise FileNotFoundError(f"Campaign directory not found: {campaign_dir}")

    validator = JsonSchemaContractValidator()
    loader = YamlConfigLoader(validator=validator)
    expander = CampaignExpander()

    campaign_dict = loader.load_campaign_dict(args.campaign)
    expected_campaign_id = expander.extract_campaign_id(campaign_dict)
    if campaign_dir.name != expected_campaign_id:
        raise CampaignAuditError(
            f"Campaign directory name {campaign_dir.name!r} does not match "
            f"YAML campaign_id {expected_campaign_id!r}"
        )

    all_blocks = expander.expand_by_block(campaign_dict, include_degenerate=False)
    selected_blocks = _select_campaign_blocks(all_blocks, args.block)

    scenario_dirs: list[Path] = []
    for entry in sorted(campaign_dir.iterdir()):
        if entry.name.startswith(".tmp_"):
            raise CampaignAuditError(
                f"Orphan temporary staging entry found in {campaign_dir}: {entry.name}"
            )
        if entry.is_symlink() or not entry.is_dir() or entry.name.startswith("."):
            raise CampaignAuditError(
                f"Unexpected stray file or hidden entry in {campaign_dir}: {entry.name}"
            )
        scenario_dirs.append(entry)

    all_valid_ids = {
        spec.scenario_id for specs in all_blocks.values() for spec in specs
    }
    present_ids = {scen_dir.name for scen_dir in scenario_dirs}

    if args.block:
        foreign_ids = sorted(present_ids - all_valid_ids)
        if foreign_ids:
            raise CampaignAuditError(
                f"Unexpected scenario directories outside campaign YAML in "
                f"{campaign_dir}: {foreign_ids[:5]}"
            )
        selected_ids = {
            spec.scenario_id for specs in selected_blocks.values() for spec in specs
        }
        target_dirs = [d for d in scenario_dirs if d.name in selected_ids]
    else:
        target_dirs = scenario_dirs

    for scen_dir in target_dirs:
        _inspect_scenario_dir_files(scen_dir)

    digests = _execute_audit_workers(
        campaign_id=expected_campaign_id,
        scenario_ids=[d.name for d in target_dirs],
        output_root=campaign_dir.parent,
        schemas_dir=validator.schemas_dir,
        max_workers=effective_workers,
    )

    summary = CampaignCompletenessChecker().verify(
        campaign_id=expected_campaign_id,
        expected_by_block=selected_blocks,
        digests=digests,
        allow_dirty=bool(args.allow_dirty),
    )

    if args.manifest_out is not None:
        block_by_sid = {
            spec.scenario_id: block_id
            for block_id, specs in selected_blocks.items()
            for spec in specs
        }
        manifest_payload = summary.to_dict()
        manifest_payload["runs"] = [
            {
                "scenario_id": digest.scenario.scenario_id,
                "block": block_by_sid[digest.scenario.scenario_id],
                "scenario_sha256": digest.metadata.scenario_sha256,
                "packets_sha256": digest.packets_sha256,
                "nodes_sha256": digest.nodes_sha256,
                "wall_clock_s": digest.metadata.wall_clock_s,
                "disk_bytes": digest.disk_bytes,
            }
            for digest in sorted(
                digests,
                key=lambda item: item.scenario.scenario_id,
            )
        ]
        _write_atomic_json(Path(args.manifest_out), manifest_payload)

    for block_id, stats in summary.block_stats.items():
        print(
            f"[AUDIT-BLOCK] block={block_id} runs={stats.runs} "
            f"mean_wall_clock_s={stats.mean_wall_clock_s:.3f} "
            f"max_wall_clock_s={stats.max_wall_clock_s:.3f} "
            f"disk_mb={stats.disk_bytes / (1024**2):.3f}",
            flush=True,
        )

    git_commit = summary.unique_git_commits[0] if summary.unique_git_commits else "none"
    print(
        f"[AUDIT-OK] campaign_id={summary.campaign_id} "
        f"runs={summary.found_runs}/{summary.expected_runs} "
        f"git_commit={git_commit} dirty_runs={summary.dirty_runs_count} "
        f"campaign_wall_clock_s={summary.campaign_wall_clock_s:.3f} "
        f"sum_wall_clock_s={summary.sum_wall_clock_s:.3f} "
        f"disk_mb={summary.total_disk_bytes / (1024**2):.3f}",
        flush=True,
    )
    return 0


def _handle_analyze_campaign(args: argparse.Namespace) -> int:
    raw_workers = int(args.workers)
    if raw_workers < 0:
        raise ScenarioValidationError(
            "--workers must be >= 0 (use 0 for automatic physical-core sizing)"
        )
    effective_workers = (
        recommend_parallel_workers() if raw_workers == 0 else raw_workers
    )

    t0 = time.perf_counter()
    service = CampaignAnalysisService()
    bundle = service.analyze_campaign(
        str(args.campaign),
        str(args.campaign_dir),
        max_workers=effective_workers,
        confidence_level=float(args.confidence),
        alpha=float(args.alpha),
        allow_dirty=bool(args.allow_dirty),
    )
    sha_map = service.export_bundle(bundle, args.output_dir)
    elapsed_s = time.perf_counter() - t0
    print(
        f"[ANALYZE-OK] campaign_id={bundle.campaign_id} "
        f"runs={bundle.found_runs}/{bundle.expected_runs} "
        f"point_rows={len(bundle.point_statistics)} "
        f"paired_tests={len(bundle.hypothesis_paired_tests)} "
        f"artifacts={len(sha_map)} "
        f"workers={effective_workers} "
        f"output_dir={Path(args.output_dir).resolve()} "
        f"elapsed_s={elapsed_s:.2f}",
        flush=True,
    )
    return 0


def _handle_plot_campaign(args: argparse.Namespace) -> int:
    import matplotlib

    t0 = time.perf_counter()
    processed_dir = Path(args.processed_dir).resolve()
    figures_dir = Path(args.figures_dir).resolve()
    tables_dir = Path(args.tables_dir).resolve()
    manifest_out = Path(args.manifest_out).resolve()

    source_sha: str | None = None
    if not bool(args.skip_input_hash_check):
        source_sha = validate_processed_manifest(processed_dir)

    fig_artifacts = SbcFigureGenerator(verify_manifest=False).export_campaign_figures(
        str(processed_dir),
        str(figures_dir),
    )
    tab_artifacts = LaTeXTableGenerator(verify_manifest=False).export_campaign_tables(
        str(processed_dir),
        str(tables_dir),
    )
    all_artifacts = fig_artifacts + tab_artifacts

    manifest_payload: dict[str, object] = {
        "processed_dir": str(processed_dir),
        "source_manifest_sha256": source_sha,
        "matplotlib_version": matplotlib.__version__,
        "artifacts": [
            {
                "artifact_id": art.artifact_id,
                "filename": art.filename,
                "kind": art.kind,
                "sha256": art.sha256,
                "size_bytes": art.size_bytes,
            }
            for art in all_artifacts
        ],
    }
    _write_atomic_json(manifest_out, manifest_payload)

    elapsed_s = time.perf_counter() - t0
    print(
        f"[PLOT-OK] figures={len(fig_artifacts)} tables={len(tab_artifacts)} "
        f"manifest={manifest_out} elapsed_s={elapsed_s:.2f}",
        flush=True,
    )
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint returning POSIX exit code (0 success, 1 domain/runtime error)."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "validate-campaign":
            return _handle_validate_campaign(args)
        if args.command == "run-scenario":
            return _handle_run_scenario(args)
        if args.command == "run-campaign":
            return _handle_run_campaign(args)
        if args.command == "audit-calibration":
            return _handle_audit_calibration(args)
        if args.command == "audit-campaign":
            return _handle_audit_campaign(args)
        if args.command == "analyze-campaign":
            return _handle_analyze_campaign(args)
        if args.command == "plot-campaign":
            return _handle_plot_campaign(args)
        raise ScenarioValidationError(f"Unknown command: {args.command!r}")
    except (DomainError, FileNotFoundError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
