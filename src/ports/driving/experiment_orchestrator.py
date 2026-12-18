"""Driving port for scenario and parallel campaign orchestration (DIP, RF-008)."""

from collections.abc import Callable, Sequence
from typing import Protocol, runtime_checkable

from src.core.domain.entities import RunMetadata, ScenarioSpec, SimulationRun


@runtime_checkable
class IExperimentOrchestrator(Protocol):
    """Primary use-case contract for executing single scenarios and campaigns."""

    def run_single(
        self,
        scenario: ScenarioSpec,
        campaign_id: str,
    ) -> SimulationRun: ...

    def run_campaign(
        self,
        scenarios: Sequence[ScenarioSpec],
        campaign_id: str,
        max_workers: int = 1,
        *,
        skip_existing: bool = False,
        on_progress: Callable[[int, int, RunMetadata], None] | None = None,
    ) -> tuple[RunMetadata, ...]: ...
