"""Driven ports for deterministic SBC figure and LaTeX table export (RNF-007)."""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True, slots=True)
class ExportedArtifact:
    """Metadata of one deterministically exported figure or LaTeX table."""

    artifact_id: str
    filename: str
    kind: str  # "figure_pdf" | "table_tex"
    sha256: str
    size_bytes: int


@runtime_checkable
class IPlotExporter(Protocol):
    """Driven port exporting publication-grade PDF figures from processed tables."""

    def export_campaign_figures(
        self,
        processed_dir: str,
        output_dir: str,
    ) -> tuple[ExportedArtifact, ...]: ...


@runtime_checkable
class ITableExporter(Protocol):
    """Driven port exporting deterministic LaTeX tables from processed data."""

    def export_campaign_tables(
        self,
        processed_dir: str,
        output_dir: str,
    ) -> tuple[ExportedArtifact, ...]: ...
