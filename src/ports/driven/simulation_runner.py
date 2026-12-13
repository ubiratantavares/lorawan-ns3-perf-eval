"""Driven port for invoking the external ns-3 simulation engine (DIP, RNF-007)."""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from src.core.domain.entities import NodeRecord, PacketRecord, RunMetadata, ScenarioSpec


@dataclass(frozen=True, slots=True)
class SimulationExecutionOutput:
    """Immutable output carrying parsed CT-002/CT-003 and exact CSV bytes (CA-002)."""

    metadata: RunMetadata
    packets: tuple[PacketRecord, ...]
    nodes: tuple[NodeRecord, ...]
    raw_packets_csv: bytes
    raw_nodes_csv: bytes


@runtime_checkable
class INs3SimulationRunner(Protocol):
    """Port abstracting single-scenario execution in ns-3.48."""

    def run_scenario(
        self,
        scenario: ScenarioSpec,
        campaign_id: str,
    ) -> SimulationExecutionOutput: ...
