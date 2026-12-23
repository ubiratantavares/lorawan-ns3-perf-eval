"""Public exports for pure domain services (RF-008..009, CA-003..007, RNF-007)."""

from src.core.services.calibration_auditor import (
    CalibrationAuditor,
    CalibrationReport,
)
from src.core.services.campaign_auditor import (
    AuditedRunDigest,
    BlockAuditStats,
    CampaignAuditSummary,
    CampaignCompletenessChecker,
)
from src.core.services.campaign_expander import CampaignExpander
from src.core.services.conservation_checker import PacketConservationChecker
from src.core.services.lora_toa import SPEED_OF_LIGHT_M_S, LoraToaCalculator
from src.core.services.metrics_calculator import (
    CANONICAL_POINT_METRICS,
    DistanceRingMetrics,
    MetricsCalculator,
    RunMetricsReport,
    SpreadingFactorMetrics,
    compute_jains_fairness_index,
)
from src.core.services.statistical_engine import (
    MetricStatisticalSummary,
    StatisticalEngine,
    f_distribution_survival,
    percentile_linear,
    regularized_incomplete_beta,
    student_t_critical,
    student_t_two_tailed_p_value,
)
from src.core.services.warmup_filter import (
    SteadyStateRun,
    WarmupFilter,
    compute_steady_sf_drift,
)
from src.core.services.workload_scheduler import (
    build_lpt_dispatch_indices,
    estimate_scenario_cost,
)

__all__ = [
    "CANONICAL_POINT_METRICS",
    "SPEED_OF_LIGHT_M_S",
    "AuditedRunDigest",
    "BlockAuditStats",
    "CalibrationAuditor",
    "CalibrationReport",
    "CampaignAuditSummary",
    "CampaignCompletenessChecker",
    "CampaignExpander",
    "DistanceRingMetrics",
    "LoraToaCalculator",
    "MetricStatisticalSummary",
    "MetricsCalculator",
    "PacketConservationChecker",
    "RunMetricsReport",
    "SpreadingFactorMetrics",
    "StatisticalEngine",
    "SteadyStateRun",
    "WarmupFilter",
    "build_lpt_dispatch_indices",
    "compute_jains_fairness_index",
    "compute_steady_sf_drift",
    "estimate_scenario_cost",
    "f_distribution_survival",
    "percentile_linear",
    "regularized_incomplete_beta",
    "student_t_critical",
    "student_t_two_tailed_p_value",
]
