"""Experiment orchestrator with O(max_workers) memory bound (RF-008, RNF-002)."""

from collections.abc import Callable, Sequence
from concurrent.futures import (
    FIRST_COMPLETED,
    Executor,
    Future,
    ProcessPoolExecutor,
    wait,
)
from dataclasses import dataclass
from pathlib import Path

from src.adapters.driven.filesystem_results_adapter import FileSystemResultsAdapter
from src.adapters.driven.schema_validator import JsonSchemaContractValidator
from src.adapters.driven.subprocess_ns3_adapter import SubprocessNs3Adapter
from src.core.domain.entities import RunMetadata, ScenarioSpec, SimulationRun
from src.core.domain.exceptions import (
    ResultAlreadyExistsError,
    ScenarioValidationError,
)
from src.core.domain.value_objects import HostInfo
from src.core.services.conservation_checker import PacketConservationChecker
from src.core.services.workload_scheduler import build_lpt_dispatch_indices
from src.ports.driven.results_repository import IResultsRepository
from src.ports.driven.simulation_runner import INs3SimulationRunner


@dataclass(frozen=True, slots=True)
class ProcessWorkerConfig:
    """Picklable worker bootstrap configuration for ProcessPoolExecutor."""

    ns3_binary_path: Path
    output_root: Path
    schemas_dir: Path
    git_commit: str
    git_dirty: bool
    host: HostInfo


def _execute_and_persist_with_ports(
    scenario: ScenarioSpec,
    campaign_id: str,
    runner: INs3SimulationRunner,
    repository: IResultsRepository,
    checker: PacketConservationChecker,
) -> SimulationRun:
    if repository.exists(campaign_id, scenario.scenario_id):
        raise ResultAlreadyExistsError(
            f"CA-005: destination already exists for "
            f"{campaign_id}/{scenario.scenario_id}"
        )
    output = runner.run_scenario(scenario, campaign_id)
    checker.verify(
        output.packets,
        output.nodes,
        expected_gateways=scenario.topology.n_gateways,
    )
    repository.save_execution(campaign_id, scenario, output)
    return SimulationRun(
        scenario=scenario,
        metadata=output.metadata,
        packets=output.packets,
        nodes=output.nodes,
    )


def _run_worker_from_config(
    index: int,
    scenario: ScenarioSpec,
    campaign_id: str,
    config: ProcessWorkerConfig,
) -> tuple[int, RunMetadata]:
    """Top-level picklable worker executing ns-3, CA-004 check, and atomic write."""
    validator = JsonSchemaContractValidator(config.schemas_dir)
    runner = SubprocessNs3Adapter(
        binary_path=config.ns3_binary_path,
        validator=validator,
        git_commit=config.git_commit,
        git_dirty=config.git_dirty,
        host=config.host,
    )
    repository = FileSystemResultsAdapter(
        output_root=config.output_root,
        validator=validator,
    )
    checker = PacketConservationChecker()
    run = _execute_and_persist_with_ports(
        scenario=scenario,
        campaign_id=campaign_id,
        runner=runner,
        repository=repository,
        checker=checker,
    )
    return index, run.metadata


def _run_worker_with_ports(
    index: int,
    scenario: ScenarioSpec,
    campaign_id: str,
    runner: INs3SimulationRunner,
    repository: IResultsRepository,
    checker: PacketConservationChecker,
) -> tuple[int, RunMetadata]:
    """Top-level worker using injected port instances (picklable or thread-pooled)."""
    run = _execute_and_persist_with_ports(
        scenario=scenario,
        campaign_id=campaign_id,
        runner=runner,
        repository=repository,
        checker=checker,
    )
    return index, run.metadata


class ExperimentOrchestrator:
    """Coordinates simulation runs, CA-004 checks, and CA-005 persistence."""

    def __init__(
        self,
        runner: INs3SimulationRunner,
        repository: IResultsRepository,
        conservation_checker: PacketConservationChecker | None = None,
        *,
        worker_config: ProcessWorkerConfig | None = None,
        executor_factory: Callable[[int], Executor] | None = None,
        lpt_scheduling: bool = True,
    ) -> None:
        self._runner = runner
        self._repository = repository
        self._checker = conservation_checker or PacketConservationChecker()
        self._worker_config = worker_config
        self._executor_factory = executor_factory
        self._lpt_scheduling = lpt_scheduling

    def run_single(
        self,
        scenario: ScenarioSpec,
        campaign_id: str,
    ) -> SimulationRun:
        """Execute, verify (CA-004), and persist (CA-005) a single ScenarioSpec."""
        if not campaign_id or not campaign_id.strip():
            raise ScenarioValidationError("campaign_id must be a non-empty string")
        return _execute_and_persist_with_ports(
            scenario=scenario,
            campaign_id=campaign_id,
            runner=self._runner,
            repository=self._repository,
            checker=self._checker,
        )

    def run_campaign(
        self,
        scenarios: Sequence[ScenarioSpec],
        campaign_id: str,
        max_workers: int = 1,
        *,
        skip_existing: bool = False,
        on_progress: Callable[[int, int, RunMetadata], None] | None = None,
    ) -> tuple[RunMetadata, ...]:
        """Execute a batch of scenarios in O(max_workers) RAM returning RunMetadata."""
        if not campaign_id or not campaign_id.strip():
            raise ScenarioValidationError("campaign_id must be a non-empty string")
        if isinstance(max_workers, bool) or max_workers < 1:
            raise ScenarioValidationError(
                f"max_workers must be an integer >= 1, got {max_workers!r}"
            )
        if not isinstance(skip_existing, bool):
            raise ScenarioValidationError("skip_existing must be a boolean")
        if len(scenarios) == 0:
            return ()

        seen_ids: set[str] = set()
        for spec in scenarios:
            if spec.scenario_id in seen_ids:
                raise ScenarioValidationError(
                    f"Duplicate scenario_id in campaign batch: {spec.scenario_id!r}"
                )
            seen_ids.add(spec.scenario_id)

        ordered_metadata: list[RunMetadata | None] = [None] * len(scenarios)
        pending: list[tuple[int, ScenarioSpec]] = []
        for idx, spec in enumerate(scenarios):
            if self._repository.exists(campaign_id, spec.scenario_id):
                if not skip_existing:
                    raise ResultAlreadyExistsError(
                        f"CA-005: destination already exists for "
                        f"{campaign_id}/{spec.scenario_id}"
                    )
                ordered_metadata[idx] = self._repository.load_metadata(
                    campaign_id,
                    spec.scenario_id,
                    expected_scenario=spec,
                )
            else:
                pending.append((idx, spec))

        if not pending:
            return tuple(meta for meta in ordered_metadata if meta is not None)

        total_count = len(scenarios)
        completed_count = total_count - len(pending)

        if max_workers == 1:
            for idx, spec in pending:
                run = self.run_single(spec, campaign_id)
                ordered_metadata[idx] = run.metadata
                completed_count += 1
                if on_progress is not None:
                    on_progress(completed_count, total_count, run.metadata)
            return tuple(meta for meta in ordered_metadata if meta is not None)

        return self._run_parallel_sliding_window(
            pending=pending,
            ordered_metadata=ordered_metadata,
            completed_count=completed_count,
            total_count=total_count,
            campaign_id=campaign_id,
            max_workers=max_workers,
            on_progress=on_progress,
        )

    def _run_parallel_sliding_window(
        self,
        *,
        pending: Sequence[tuple[int, ScenarioSpec]],
        ordered_metadata: list[RunMetadata | None],
        completed_count: int,
        total_count: int,
        campaign_id: str,
        max_workers: int,
        on_progress: Callable[[int, int, RunMetadata], None] | None,
    ) -> tuple[RunMetadata, ...]:
        factory = self._executor_factory or (
            lambda workers: ProcessPoolExecutor(max_workers=workers)
        )
        pending_specs = [spec for _, spec in pending]
        dispatch_order = (
            build_lpt_dispatch_indices(pending_specs)
            if self._lpt_scheduling
            else tuple(range(len(pending_specs)))
        )
        pending_iter = iter(pending[pos] for pos in dispatch_order)
        in_flight: set[Future[tuple[int, RunMetadata]]] = set()
        current_completed = completed_count

        with factory(max_workers) as executor:
            for _ in range(min(max_workers, len(pending))):
                orig_idx, spec = next(pending_iter)
                in_flight.add(self._submit_task(executor, orig_idx, spec, campaign_id))

            try:
                while in_flight:
                    done, in_flight = wait(in_flight, return_when=FIRST_COMPLETED)
                    for future in done:
                        completed_idx, metadata = future.result()
                        ordered_metadata[completed_idx] = metadata
                        current_completed += 1
                        if on_progress is not None:
                            on_progress(current_completed, total_count, metadata)
                        next_item = next(pending_iter, None)
                        if next_item is not None:
                            next_idx, next_spec = next_item
                            in_flight.add(
                                self._submit_task(
                                    executor,
                                    next_idx,
                                    next_spec,
                                    campaign_id,
                                )
                            )
            except BaseException:
                for pending_future in in_flight:
                    pending_future.cancel()
                raise

        return tuple(meta for meta in ordered_metadata if meta is not None)

    def _submit_task(
        self,
        executor: Executor,
        index: int,
        scenario: ScenarioSpec,
        campaign_id: str,
    ) -> Future[tuple[int, RunMetadata]]:
        if self._worker_config is not None:
            return executor.submit(
                _run_worker_from_config,
                index,
                scenario,
                campaign_id,
                self._worker_config,
            )
        return executor.submit(
            _run_worker_with_ports,
            index,
            scenario,
            campaign_id,
            self._runner,
            self._repository,
            self._checker,
        )
