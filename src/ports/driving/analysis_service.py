"""Driving port for steady-state metric aggregation and inference (RNF-007)."""

from typing import Protocol, runtime_checkable

from src.core.services.statistical_engine import CampaignAnalysisBundle


@runtime_checkable
class IAnalysisService(Protocol):
    """Primary driving port for steady-state metric aggregation and inference."""

    def analyze_campaign(
        self,
        campaign_yaml_path: str,
        campaign_dir: str,
        *,
        max_workers: int = 1,
        confidence_level: float = 0.95,
        alpha: float = 0.05,
        allow_dirty: bool = False,
    ) -> CampaignAnalysisBundle: ...
