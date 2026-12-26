"""Unit tests for SbcFigureGenerator and IPlotExporter (Sprint 8.1, RNF-001/007)."""

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from src.adapters.driven import (
    LaTeXTableGenerator,
    SbcFigureGenerator,
    validate_processed_manifest,
)
from src.adapters.driven.sbc_figure_generator import _safe_log_yerr
from src.core.domain import CampaignAuditError
from src.ports.driven import IPlotExporter, ITableExporter

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"


def test_sbc_figure_generator_implements_iplotexporter() -> None:
    assert isinstance(SbcFigureGenerator(), IPlotExporter)
    assert isinstance(LaTeXTableGenerator(), ITableExporter)


def test_safe_log_yerr_guards_non_positive_lower_bound() -> None:
    lo_e, hi_e = _safe_log_yerr([10.0, 2.0], [-5.0, 1.5], [15.0, 2.5])
    # First point: ci_lower <= 0 clamped to 0.1 * mean = 1.0 -> lo_err = 9.0
    assert lo_e[0] == pytest.approx(9.0)
    assert hi_e[0] == pytest.approx(5.0)
    # Second point: normal positive lower bound
    assert lo_e[1] == pytest.approx(0.5)
    assert hi_e[1] == pytest.approx(0.5)


def test_validate_processed_manifest_rejects_missing_or_tampered(
    tmp_path: Path,
) -> None:
    with pytest.raises(CampaignAuditError):
        validate_processed_manifest(tmp_path)

    sample = tmp_path / "point_statistics.csv"
    sample.write_text("a,b\n1,2\n", encoding="utf-8")
    good_sha = hashlib.sha256(sample.read_bytes()).hexdigest()
    report = tmp_path / "sprint07_analysis_report.json"
    report.write_text(
        json.dumps({"artifact_sha256": {"point_statistics.csv": good_sha}}),
        encoding="utf-8",
    )
    assert len(validate_processed_manifest(tmp_path)) == 64

    # Tamper CSV -> must raise CampaignAuditError
    sample.write_text("a,b\n1,999\n", encoding="utf-8")
    with pytest.raises(CampaignAuditError):
        validate_processed_manifest(tmp_path)


@pytest.mark.skipif(
    not (PROCESSED / "sprint07_analysis_report.json").is_file(),
    reason="Sprint 7 processed artifacts not available",
)
def test_sbc_figure_generator_exports_six_byte_deterministic_pdfs(
    tmp_path: Path,
) -> None:
    out_a = tmp_path / "run_a"
    out_b = tmp_path / "run_b"

    gen = SbcFigureGenerator(verify_manifest=True)
    arts_a = gen.export_campaign_figures(str(PROCESSED), str(out_a))
    arts_b = gen.export_campaign_figures(str(PROCESSED), str(out_b))

    assert len(arts_a) == 6
    assert [a.artifact_id for a in arts_a] == [
        "fig03",
        "fig04",
        "fig05",
        "fig06",
        "fig07",
        "fig08",
    ]
    for art_a, art_b in zip(arts_a, arts_b, strict=True):
        assert art_a.kind == "figure_pdf"
        assert art_a.sha256 == art_b.sha256, f"Non-deterministic PDF: {art_a.filename}"
        assert art_a.size_bytes == art_b.size_bytes and art_a.size_bytes > 1000
        pdf_bytes = (out_a / art_a.filename).read_bytes()
        assert pdf_bytes.startswith(b"%PDF-")

    # Corrupt a copied processed directory and verify manifest guard triggers
    corrupt_dir = tmp_path / "corrupt_processed"
    shutil.copytree(PROCESSED, corrupt_dir)
    (corrupt_dir / "point_statistics.csv").write_text("corrupted\n", encoding="utf-8")
    with pytest.raises(CampaignAuditError):
        gen.export_campaign_figures(str(corrupt_dir), str(tmp_path / "should_fail"))


@pytest.mark.skipif(
    not (PROCESSED / "sprint07_analysis_report.json").is_file(),
    reason="Sprint 7 processed artifacts not available",
)
def test_latex_table_generator_exports_deterministic_booktabs_tables(
    tmp_path: Path,
) -> None:
    out_a = tmp_path / "tab_a"
    out_b = tmp_path / "tab_b"

    gen = LaTeXTableGenerator(verify_manifest=True)
    arts_a = gen.export_campaign_tables(str(PROCESSED), str(out_a))
    arts_b = gen.export_campaign_tables(str(PROCESSED), str(out_b))

    assert [a.artifact_id for a in arts_a] == ["tab03", "tab04"]
    for a, b in zip(arts_a, arts_b, strict=True):
        assert a.kind == "table_tex"
        assert a.sha256 == b.sha256
        content = (out_a / a.filename).read_text(encoding="utf-8")
        assert "\\toprule" in content and "\\bottomrule" in content
        assert "," in content  # Brazilian decimal comma
    tab04 = (out_a / "tab04_three_way_anova.tex").read_text(encoding="utf-8")
    assert "899" in tab04 and "100,00" in tab04
