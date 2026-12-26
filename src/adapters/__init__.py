"""Hexagonal architecture adapters layer (OUTSIDE)."""

from typing import TYPE_CHECKING

from src.adapters.driven import (
    FileSystemResultsAdapter,
    JsonSchemaContractValidator,
    LaTeXTableGenerator,
    SbcFigureGenerator,
    SubprocessNs3Adapter,
    YamlConfigLoader,
    compute_scenario_sha256,
    resolve_git_provenance,
    resolve_host_info,
    validate_processed_manifest,
)
from src.adapters.driving import (
    CampaignAnalysisService,
    ExperimentOrchestrator,
    ProcessWorkerConfig,
)

if TYPE_CHECKING:
    from src.adapters.driving.cli import build_parser, main

__all__ = [
    "CampaignAnalysisService",
    "ExperimentOrchestrator",
    "FileSystemResultsAdapter",
    "JsonSchemaContractValidator",
    "LaTeXTableGenerator",
    "ProcessWorkerConfig",
    "SbcFigureGenerator",
    "SubprocessNs3Adapter",
    "YamlConfigLoader",
    "build_parser",
    "compute_scenario_sha256",
    "main",
    "resolve_git_provenance",
    "resolve_host_info",
    "validate_processed_manifest",
]


def __getattr__(name: str) -> object:
    if name in {"build_parser", "main"}:
        from src.adapters.driving import cli

        return getattr(cli, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
