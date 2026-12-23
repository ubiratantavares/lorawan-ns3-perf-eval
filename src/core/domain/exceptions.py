"""Semantic domain exceptions for LoRaWAN ns-3 simulation orchestration (DOM-01..03)."""


class DomainError(Exception):
    """Base exception for all domain and contract violations."""


class ScenarioValidationError(DomainError):
    """Raised when CT-001, CT-002, CT-003, campaign config, or CA-001 is violated."""


class PacketConservationError(DomainError):
    """Raised when CA-004 packet conservation or DUTY_CYCLE_BLOCKED rules fail."""


class ResultAlreadyExistsError(DomainError):
    """Raised when target output directory already exists (CA-005 immutability)."""


class SimulationExecutionError(DomainError):
    """Raised when the ns-3 binary execution fails or returns non-zero exit code."""


class CalibrationError(ScenarioValidationError):
    """Raised when degenerate validation (CA-003) or calibration invariants fail."""


class CampaignAuditError(ScenarioValidationError):
    """Raised when campaign completeness, structural parity, or provenance fails."""


class StatisticalAnalysisError(DomainError):
    """Raised when statistical inference preconditions fail (RF-009, CA-007)."""
