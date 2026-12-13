"""Driving (primary) adapters: CLI and parallel experiment orchestrator."""

from typing import TYPE_CHECKING

from src.adapters.driving.orchestrator import (
    ExperimentOrchestrator,
    ProcessWorkerConfig,
)

if TYPE_CHECKING:
    from src.adapters.driving.cli import build_parser, main

__all__ = [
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
