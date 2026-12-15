"""Command-line driving adapter for LoRaWAN ns-3 campaign validation and execution."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from src.adapters.driven.filesystem_results_adapter import FileSystemResultsAdapter
from src.adapters.driven.schema_validator import JsonSchemaContractValidator
from src.adapters.driven.subprocess_ns3_adapter import (
    SubprocessNs3Adapter,
    recommend_parallel_workers,
    resolve_git_provenance,
    resolve_host_info,
)
from src.adapters.driven.yaml_config_loader import YamlConfigLoader
from src.adapters.driving.orchestrator import (
    ExperimentOrchestrator,
    ProcessWorkerConfig,
)
from src.core.domain.exceptions import DomainError, ScenarioValidationError
from src.core.services.calibration_auditor import CalibrationAuditor
from src.core.services.campaign_expander import CampaignExpander
from src.core.services.conservation_checker import PacketConservationChecker
from src.core.services.warmup_filter import WarmupFilter


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser for validate-campaign, run-scenario, run-campaign."""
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

    audit_parser = subparsers.add_parser(
        "audit-calibration",
        help="Audit persisted campaign runs (CA-003, CA-004, CA-006, ADR-003).",
    )
    audit_parser.add_argument(
        "--campaign-dir",
        type=Path,
        required=True,
        help="Path to persisted campaign directory (e.g., data/raw/main_factorial).",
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

    completed = orchestrator.run_campaign(
        scenarios=scenarios,
        campaign_id=campaign_id,
        max_workers=effective_workers,
    )
    print(
        f"[DONE] campaign_id={campaign_id} completed={len(completed)} "
        f"workers={effective_workers} output_root={repository.output_root}"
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
        raise ScenarioValidationError(f"Unknown command: {args.command!r}")
    except (DomainError, FileNotFoundError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
