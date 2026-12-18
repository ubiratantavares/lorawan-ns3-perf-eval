"""Driven port for immutable persistence of simulation outputs (DIP, RF-005, CA-005)."""

from typing import Protocol, runtime_checkable

from src.core.domain.entities import RunMetadata, ScenarioSpec, SimulationRun
from src.ports.driven.simulation_runner import SimulationExecutionOutput


@runtime_checkable
class IResultsRepository(Protocol):
    """Port abstracting read/write access to persisted experimental runs."""

    def exists(self, campaign_id: str, scenario_id: str) -> bool: ...

    def save_execution(
        self,
        campaign_id: str,
        scenario: ScenarioSpec,
        output: SimulationExecutionOutput,
    ) -> str: ...

    def load_metadata(
        self,
        campaign_id: str,
        scenario_id: str,
        *,
        expected_scenario: ScenarioSpec | None = None,
    ) -> RunMetadata: ...

    def load_run(self, campaign_id: str, scenario_id: str) -> SimulationRun: ...
