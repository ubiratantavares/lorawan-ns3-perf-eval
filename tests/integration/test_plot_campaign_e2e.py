"""End-to-end integration test for CLI plot-campaign (Sprint 8.2, RNF-001/003)."""

import hashlib
import json
from pathlib import Path

from src.adapters.driving import main as cli_main
from tests.integration.test_analysis_pipeline_e2e import _build_mini_campaign


def test_cli_plot_campaign_e2e_from_analyze_campaign_output(tmp_path: Path) -> None:
    yaml_path, campaign_dir = _build_mini_campaign(tmp_path / "mini")
    processed_dir = tmp_path / "processed"

    rc_analyze = cli_main(
        [
            "analyze-campaign",
            "--campaign",
            str(yaml_path),
            "--campaign-dir",
            str(campaign_dir),
            "--output-dir",
            str(processed_dir),
            "--workers",
            "1",
        ]
    )
    assert rc_analyze == 0

    fig_dir_1 = tmp_path / "run1" / "figures"
    tab_dir_1 = tmp_path / "run1" / "tables"
    manifest_1 = tmp_path / "run1" / "manifest.json"

    rc_plot_1 = cli_main(
        [
            "plot-campaign",
            "--processed-dir",
            str(processed_dir),
            "--figures-dir",
            str(fig_dir_1),
            "--tables-dir",
            str(tab_dir_1),
            "--manifest-out",
            str(manifest_1),
        ]
    )
    assert rc_plot_1 == 0

    doc_1 = json.loads(manifest_1.read_text(encoding="utf-8"))
    assert len(doc_1["artifacts"]) == 8
    assert isinstance(doc_1["source_manifest_sha256"], str)
    assert len(doc_1["source_manifest_sha256"]) == 64

    for art in doc_1["artifacts"]:
        base = fig_dir_1 if art["kind"] == "figure_pdf" else tab_dir_1
        fpath = base / art["filename"]
        assert fpath.is_file()
        assert hashlib.sha256(fpath.read_bytes()).hexdigest() == art["sha256"]

    # Second run must be byte-identical (RNF-001)
    fig_dir_2 = tmp_path / "run2" / "figures"
    tab_dir_2 = tmp_path / "run2" / "tables"
    manifest_2 = tmp_path / "run2" / "manifest.json"
    rc_plot_2 = cli_main(
        [
            "plot-campaign",
            "--processed-dir",
            str(processed_dir),
            "--figures-dir",
            str(fig_dir_2),
            "--tables-dir",
            str(tab_dir_2),
            "--manifest-out",
            str(manifest_2),
        ]
    )
    assert rc_plot_2 == 0
    doc_2 = json.loads(manifest_2.read_text(encoding="utf-8"))
    assert [a["sha256"] for a in doc_1["artifacts"]] == [
        a["sha256"] for a in doc_2["artifacts"]
    ]

    # Tampering a processed CSV must fail with exit code 1
    (processed_dir / "point_statistics.csv").write_text("tampered\n", encoding="utf-8")
    rc_tampered = cli_main(
        [
            "plot-campaign",
            "--processed-dir",
            str(processed_dir),
            "--figures-dir",
            str(tmp_path / "fail_figs"),
            "--tables-dir",
            str(tmp_path / "fail_tabs"),
            "--manifest-out",
            str(tmp_path / "fail_manifest.json"),
        ]
    )
    assert rc_tampered == 1
