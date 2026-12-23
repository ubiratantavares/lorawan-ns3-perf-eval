"""Public exports for the pure domain model layer (DOM-01..03, RNF-007)."""

from src.core.domain.entities import (
    NodeRecord,
    PacketRecord,
    RunMetadata,
    ScenarioSpec,
    SimulationRun,
)
from src.core.domain.enums import PacketStatus, Region, SfStrategy
from src.core.domain.exceptions import (
    CalibrationError,
    CampaignAuditError,
    DomainError,
    PacketConservationError,
    ResultAlreadyExistsError,
    ScenarioValidationError,
    SimulationExecutionError,
    StatisticalAnalysisError,
)
from src.core.domain.value_objects import (
    ConfidenceInterval,
    HostInfo,
    LoraSettings,
    StochasticConfig,
    TopologyConfig,
    TrafficConfig,
)

__all__ = [
    "CalibrationError",
    "CampaignAuditError",
    "ConfidenceInterval",
    "DomainError",
    "HostInfo",
    "LoraSettings",
    "NodeRecord",
    "PacketConservationError",
    "PacketRecord",
    "PacketStatus",
    "Region",
    "ResultAlreadyExistsError",
    "RunMetadata",
    "ScenarioSpec",
    "ScenarioValidationError",
    "SfStrategy",
    "SimulationExecutionError",
    "SimulationRun",
    "StatisticalAnalysisError",
    "StochasticConfig",
    "TopologyConfig",
    "TrafficConfig",
]
