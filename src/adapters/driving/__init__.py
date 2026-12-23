"""Driving (primary) adapters: CLI, parallel orchestrator, and analysis service."""

from typing import TYPE_CHECKING

from src.adapters.driving.analysis_service import CampaignAnalysisService
from src.adapters.driving.orchestrator import (
    ExperimentOrchestrator,
    ProcessWorkerConfig,
)

if TYPE_CHECKING:
    from src.adapters.driving.cli import build_parser, main

__all__ = [
    "CampaignAnalysisService",
    "ExperimentOrchestrator",
    "ProcessWorkerConfig",
    "build_parser",
    "main",
]


def __getattr__(name: str) -> object:
    if name in {"build_parser", "main"}:
        from src.adapters.driving import cli

        return getattr(cli, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
