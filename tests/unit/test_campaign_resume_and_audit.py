"""Unit tests for Sprint 6 extensions: --resume, audit-campaign, and RNF-007."""

import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

import pytest

from src.adapters.driven import (
    FileSystemResultsAdapter,
    YamlConfigLoader,
    compute_scenario_sha256,
)
from src.adapters.driving import ExperimentOrchestrator
from src.adapters.driving import main as cli_main
from src.core.domain import (
    CampaignAuditError,
    DomainError,
    HostInfo,
    LoraSettings,
    NodeRecord,
    PacketRecord,
    PacketStatus,
    Region,
    ResultAlreadyExistsError,
    RunMetadata,
    ScenarioSpec,
    ScenarioValidationError,
    SfStrategy,
    StochasticConfig,
    TopologyConfig,
    TrafficConfig,
)
from src.core.services import (
    AuditedRunDigest,
    CampaignCompletenessChecker,
)
from src.ports.driven import SimulationExecutionOutput

ROOT = Path(__file__).resolve().parents[2]

SAMPLE_PACKETS_CSV = (
    b"timestamp_s,packet_id,node_id,gateway_id,distance_m,channel_hz,"
    b"spreading_factor,tx_power_dbm,rssi_dbm,snr_db,status\n"
    b"3100.000000,0,0,0,250.000000,868100000,7,14.000000,-90.000000,9.000000,SUCCESS\n"
)
SAMPLE_NODES_CSV = (
    b"node_id,distance_m,sf_initial,sf_final,packets_generated,energy_j\n"
    b"0,250.000000,7,7,1,0.025000\n"
)


def _make_spec(
    scenario_id: str = "fact_n1_distance_p600_r01",
    *,
    n_devices: int = 1,
    app_period_s: float = 600.0,
    sf_strategy: SfStrategy = SfStrategy.DISTANCE,
    rng_run: int = 1,
) -> ScenarioSpec:
    base = YamlConfigLoader().load_scenario(ROOT / "configs" / "default_scenario.yaml")
    return replace(
        base,
        scenario_id=scenario_id,
        warmup_seconds=3000.0,
        duration_seconds=6600.0,
        topology=TopologyConfig(radius_m=2000.0, n_gateways=1, n_devices=n_devices),
        lora_settings=LoraSettings(Region.EU868, 3, sf_strategy, True, False),
        traffic=TrafficConfig(app_period_s=app_period_s, payload_bytes=20),
        stochastic=StochasticConfig(rng_seed=1, rng_run=rng_run),
    )


def _make_output(
    spec: ScenarioSpec,
    campaign_id: str = "main_factorial",
    *,
    git_commit: str = "a" * 40,
    git_dirty: bool = False,
    started_at: str = "2026-12-29T10:00:00Z",
    finished_at: str = "2026-12-29T10:00:02Z",
    wall_clock_s: float = 2.0,
) -> SimulationExecutionOutput:
    packets = (
        PacketRecord(
            timestamp_s=3100.0,
            packet_id=0,
            node_id=0,
            gateway_id=0,
            distance_m=250.0,
            channel_hz=868_100_000.0,
            spreading_factor=7,
            tx_power_dbm=14.0,
            rssi_dbm=-90.0,
            snr_db=9.0,
            status=PacketStatus.SUCCESS,
        ),
    )
    nodes = tuple(
        NodeRecord(
            node_id=nid,
            distance_m=250.0,
            sf_initial=7,
            sf_final=7,
            packets_generated=1 if nid == 0 else 0,
            energy_j=0.025,
        )
        for nid in range(spec.topology.n_devices)
    )
    raw_nodes = (
        "node_id,distance_m,sf_initial,sf_final,packets_generated,energy_j\n"
        + "\n".join(
            f"{n.node_id},{n.distance_m:.6f},{n.sf_initial},{n.sf_final},"
            f"{n.packets_generated},{n.energy_j:.6f}"
            for n in nodes
        )
        + "\n"
    ).encode("utf-8")
    meta = RunMetadata(
        contract_version="1.0",
        scenario_id=spec.scenario_id,
        campaign_id=campaign_id,
        rng_seed=spec.stochastic.rng_seed,
        rng_run=spec.stochastic.rng_run,
        ns3_version="3.48",
        lorawan_version="0.3.7",
        git_commit=git_commit,
        git_dirty=git_dirty,
        scenario_sha256=compute_scenario_sha256(spec),
        started_at=started_at,
        finished_at=finished_at,
        wall_clock_s=wall_clock_s,
        exit_code=0,
        host=HostInfo(os="Linux", cpu_count=12),
    )
    return SimulationExecutionOutput(
        metadata=meta,
        packets=packets,
        nodes=nodes,
        raw_packets_csv=SAMPLE_PACKETS_CSV,
        raw_nodes_csv=raw_nodes,
    )


class _TrackingRunner:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def run_scenario(
        self,
        scenario: ScenarioSpec,
        campaign_id: str,
    ) -> SimulationExecutionOutput:
        self.calls.append(scenario.scenario_id)
        return _make_output(scenario, campaign_id)


def _create_fake_ns3_binary(tmp_path: Path) -> Path:
    script = tmp_path / "fake_ns3_bin.py"
    script.write_text(
        f"#!{sys.executable}\n"
        "import pathlib, sys\n"
        "pairs = [a.lstrip('-').split('=', 1) for a in sys.argv[1:] if '=' in a]\n"
        "args = dict(pairs)\n"
        "out = pathlib.Path(args['outputDir'])\n"
        "n_dev = int(args['nDevices'])\n"
        "warmup = float(args['warmupSeconds'])\n"
        "(out / 'packets.csv').write_text(\n"
        "    'timestamp_s,packet_id,node_id,gateway_id,distance_m,channel_hz,'\n"
        "    'spreading_factor,tx_power_dbm,rssi_dbm,snr_db,status\\n'\n"
        "    f'{warmup + 10.0:.6f},0,0,0,200.000000,868100000,7,14.000000,'\n"
        "    '-90.000000,9.000000,SUCCESS\\n',\n"
        "    encoding='utf-8',\n"
        ")\n"
        "hdr = 'node_id,distance_m,sf_initial,sf_final,packets_generated,energy_j'\n"
        "rows = [hdr]\n"
        "for nid in range(n_dev):\n"
        "    gen = 1 if nid == 0 else 0\n"
        "    rows.append(f'{nid},200.000000,7,7,{gen},0.020000')\n"
        "(out / 'nodes.csv').write_text('\\n'.join(rows) + '\\n', encoding='utf-8')\n",
        encoding="utf-8",
    )
    script.chmod(0o755)
    return script


def _write_mini_campaign_yaml(tmp_path: Path) -> Path:
    yaml_path = tmp_path / "mini_campaign.yaml"
    yaml_path.write_text(
        "campaign_id: main_factorial\n"
        'contract_version: "1.0"\n'
        "base_scenario:\n"
        "  duration_seconds: 6600\n"
        "  warmup_seconds: 3000\n"
        "  topology: {radius_m: 2000, n_gateways: 1}\n"
        "  lora_settings:\n"
        "    region: EU868\n"
        "    n_channels: 3\n"
        "    duty_cycle_enabled: true\n"
        "    realistic_channel: false\n"
        "  traffic: {payload_bytes: 20}\n"
        "stochastic:\n"
        "  rng_seed: 1\n"
        "  rng_runs: {first: 1, last: 2}\n"
        "factors:\n"
        "  - {name: n_devices, path: topology.n_devices, levels: [10]}\n"
        "  - {name: sf_strategy, path: lora_settings.sf_strategy, levels: [DISTANCE]}\n"
        "  - {name: app_period_s, path: traffic.app_period_s, levels: [600]}\n"
        "complementary:\n"
        "  - id: E-DC\n"
        "    overrides:\n"
        "      lora_settings.sf_strategy: ADR\n"
        "      traffic.app_period_s: 60\n"
        "      lora_settings.duty_cycle_enabled: false\n"
        "    vary: [n_devices]\n"
        "  - id: E-R\n"
        "    overrides: {topology.radius_m: 6000, traffic.app_period_s: 600}\n"
        "    vary: [n_devices]\n"
        "    levels: {sf_strategy: [DISTANCE]}\n"
        "degenerate_tests:\n"
        "  - id: D-SINGLE\n"
        "    overrides:\n"
        "      topology.n_devices: 1\n"
        "      lora_settings.sf_strategy: DISTANCE\n"
        "      traffic.app_period_s: 600\n",
        encoding="utf-8",
    )
    return yaml_path


def test_campaign_audit_error_inheritance() -> None:
    assert issubclass(CampaignAuditError, ScenarioValidationError)
    assert issubclass(CampaignAuditError, DomainError)


def test_load_metadata_validates_sha256_exit_code_and_non_empty_csvs(
    tmp_path: Path,
) -> None:
    repo = FileSystemResultsAdapter(output_root=tmp_path)
    spec = _make_spec("scen_meta_ok")
    out = _make_output(spec, "camp_meta")
    saved_dir = Path(repo.save_execution("camp_meta", spec, out))

    loaded_meta = repo.load_metadata(
        "camp_meta",
        "scen_meta_ok",
        expected_scenario=spec,
    )
    assert loaded_meta == out.metadata

    with pytest.raises(FileNotFoundError):
        repo.load_metadata("camp_meta", "nonexistent_scen")

    # Divergent expected_scenario must fail
    altered_spec = replace(spec, duration_seconds=7200.0)
    with pytest.raises(ScenarioValidationError, match="diverges from expected"):
        repo.load_metadata(
            "camp_meta",
            "scen_meta_ok",
            expected_scenario=altered_spec,
        )

    # Empty (0-byte) packets.csv must fail
    orig_packets = (saved_dir / "packets.csv").read_bytes()
    (saved_dir / "packets.csv").write_bytes(b"")
    with pytest.raises(ScenarioValidationError, match="Missing or empty CT-003"):
        repo.load_metadata("camp_meta", "scen_meta_ok", expected_scenario=spec)
    (saved_dir / "packets.csv").write_bytes(orig_packets)

    # Non-zero exit_code in metadata.json must fail
    meta_path = saved_dir / "metadata.json"
    orig_meta_text = meta_path.read_text(encoding="utf-8")
    bad_exit = json.loads(orig_meta_text)
    bad_exit["exit_code"] = 1
    meta_path.write_text(json.dumps(bad_exit), encoding="utf-8")
    with pytest.raises(ScenarioValidationError, match="exit_code=1"):
        repo.load_metadata("camp_meta", "scen_meta_ok", expected_scenario=spec)

    # Tampered scenario_sha256 in metadata.json must fail
    bad_sha = json.loads(orig_meta_text)
    bad_sha["scenario_sha256"] = "f" * 64
    meta_path.write_text(json.dumps(bad_sha), encoding="utf-8")
    with pytest.raises(ScenarioValidationError, match="scenario_sha256 mismatch"):
        repo.load_metadata("camp_meta", "scen_meta_ok", expected_scenario=spec)


def test_orchestrator_skip_existing_preserves_ca005_lpt_and_progress(
    tmp_path: Path,
) -> None:
    repo = FileSystemResultsAdapter(output_root=tmp_path)
    runner = _TrackingRunner()

    light = _make_spec("a_light", n_devices=5, app_period_s=600.0)
    existing = _make_spec("b_existing", n_devices=50, app_period_s=600.0)
    heavy = _make_spec(
        "c_heavy",
        n_devices=500,
        app_period_s=60.0,
        sf_strategy=SfStrategy.ADR,
    )

    # Pre-populate `b_existing` and record its exact file bytes
    repo.save_execution("camp_resume", existing, _make_output(existing, "camp_resume"))
    existing_dir = tmp_path / "camp_resume" / "b_existing"
    sentinel_packets = (existing_dir / "packets.csv").read_bytes()

    # Single-thread executor makes LPT dispatch order deterministically observable
    orch = ExperimentOrchestrator(
        runner=runner,
        repository=repo,
        executor_factory=lambda _: ThreadPoolExecutor(max_workers=1),
        lpt_scheduling=True,
    )
    batch = (light, existing, heavy)

    # Default skip_existing=False enforces fail-fast CA-005 before running anything
    with pytest.raises(ResultAlreadyExistsError, match="CA-005"):
        orch.run_campaign(batch, "camp_resume", max_workers=2)
    assert runner.calls == []

    # With skip_existing=True: skips b_existing, runs c_heavy then a_light (LPT),
    # fires on_progress for the 2 pending runs, and returns input order.
    progress_events: list[tuple[int, int, str]] = []
    metas = orch.run_campaign(
        batch,
        "camp_resume",
        max_workers=2,
        skip_existing=True,
        on_progress=lambda done, total, m: progress_events.append(
            (done, total, m.scenario_id)
        ),
    )

    assert runner.calls == ["c_heavy", "a_light"]
    assert [m.scenario_id for m in metas] == ["a_light", "b_existing", "c_heavy"]
    assert progress_events == [
        (2, 3, "c_heavy"),
        (3, 3, "a_light"),
    ]
    assert (existing_dir / "packets.csv").read_bytes() == sentinel_packets

    # Idempotent re-run with pending == 0 invokes zero workers and zero callbacks
    runner.calls.clear()
    progress_events.clear()
    metas_again = orch.run_campaign(
        batch,
        "camp_resume",
        max_workers=2,
        skip_existing=True,
        on_progress=lambda done, total, m: progress_events.append(
            (done, total, m.scenario_id)
        ),
    )
    assert runner.calls == []
    assert progress_events == []
    assert [m.scenario_id for m in metas_again] == ["a_light", "b_existing", "c_heavy"]

    # Sequential max_workers=1 with skip_existing=True on a new 4th scenario
    extra = _make_spec("d_extra", n_devices=2, app_period_s=600.0)
    seq_events: list[tuple[int, int, str]] = []
    seq_metas = orch.run_campaign(
        (*batch, extra),
        "camp_resume",
        max_workers=1,
        skip_existing=True,
        on_progress=lambda done, total, m: seq_events.append(
            (done, total, m.scenario_id)
        ),
    )
    assert runner.calls == ["d_extra"]
    assert seq_events == [(4, 4, "d_extra")]
    assert len(seq_metas) == 4


def test_campaign_completeness_checker_rfc3339_ordering_and_violations() -> None:
    s1 = _make_spec("fact_s1", n_devices=2, rng_run=1)
    s2 = _make_spec("edc_s2", n_devices=3, rng_run=2)
    expected = {"factors": (s1,), "E-DC": (s2,)}

    # Note: lexicographically "10:00:00.500000Z" < "10:00:00Z" ('.' < 'Z'),
    # whereas chronologically 10:00:00.500000Z is 0.5 s AFTER 10:00:00Z.
    # Also test timezone offset +02:00 vs Z.
    out1 = _make_output(
        s1,
        started_at="2026-12-29T10:00:00.500000Z",
        finished_at="2026-12-29T10:00:10Z",
        wall_clock_s=9.5,
    )
    out2 = _make_output(
        s2,
        started_at="2026-12-29T10:00:00Z",
        finished_at="2026-12-29T12:00:10.250000+02:00",  # == 10:00:10.250000Z
        wall_clock_s=10.25,
    )
    d1 = AuditedRunDigest(
        scenario=s1,
        metadata=out1.metadata,
        node_count=2,
        disk_bytes=1000,
        packets_sha256="1" * 64,
        nodes_sha256="2" * 64,
    )
    d2 = AuditedRunDigest(
        scenario=s2,
        metadata=out2.metadata,
        node_count=3,
        disk_bytes=2000,
        packets_sha256="3" * 64,
        nodes_sha256="4" * 64,
    )

    checker = CampaignCompletenessChecker()
    summary = checker.verify("main_factorial", expected, (d1, d2))

    assert summary.expected_runs == 2
    assert summary.found_runs == 2
    assert summary.earliest_started_at == "2026-12-29T10:00:00Z"
    assert summary.latest_finished_at == "2026-12-29T12:00:10.250000+02:00"
    assert summary.campaign_wall_clock_s == pytest.approx(10.25)
    assert summary.sum_wall_clock_s == pytest.approx(19.75)
    assert summary.total_disk_bytes == 3000
    assert summary.block_counts == {"factors": 1, "E-DC": 1}
    as_dict = summary.to_dict()
    assert as_dict["expected_runs"] == 2
    assert as_dict["block_stats"]["factors"]["runs"] == 1

    # 1. Missing scenario -> CampaignAuditError
    with pytest.raises(CampaignAuditError, match="missing=1"):
        checker.verify("main_factorial", expected, (d1,))

    # 2. Unexpected extra scenario -> CampaignAuditError
    s3 = _make_spec("er_extra", n_devices=1, rng_run=1)
    out3 = _make_output(s3)
    d3 = AuditedRunDigest(s3, out3.metadata, 1, 500, "5" * 64, "6" * 64)
    with pytest.raises(CampaignAuditError, match="unexpected=1"):
        checker.verify("main_factorial", expected, (d1, d2, d3))

    # 3. Persisted scenario.json diverges from YAML ScenarioSpec
    d1_diverged = replace(d1, scenario=replace(s1, warmup_seconds=600.0))
    with pytest.raises(CampaignAuditError, match="diverges from expected"):
        checker.verify("main_factorial", expected, (d1_diverged, d2))

    # 4. node_count != n_devices
    with pytest.raises(CampaignAuditError, match="Node count mismatch"):
        checker.verify("main_factorial", expected, (replace(d1, node_count=99), d2))

    # 5. Heterogeneous git_commit
    d2_other_commit = replace(d2, metadata=replace(d2.metadata, git_commit="b" * 40))
    with pytest.raises(CampaignAuditError, match="Heterogeneous git_commit"):
        checker.verify("main_factorial", expected, (d1, d2_other_commit))

    # 6. git_dirty=True rejected by default, accepted with allow_dirty=True
    d1_dirty = replace(d1, metadata=replace(d1.metadata, git_dirty=True))
    with pytest.raises(CampaignAuditError, match="git_dirty=True"):
        checker.verify("main_factorial", expected, (d1_dirty, d2))
    dirty_ok = checker.verify(
        "main_factorial",
        expected,
        (d1_dirty, d2),
        allow_dirty=True,
    )
    assert dirty_ok.dirty_runs_count == 1

    # 7. Non-zero exit_code -> CampaignAuditError
    d1_failed = replace(d1, metadata=replace(d1.metadata, exit_code=2))
    with pytest.raises(CampaignAuditError, match="non-zero exit_code"):
        checker.verify("main_factorial", expected, (d1_failed, d2))


def test_cli_run_campaign_flags_and_audit_campaign_parallel_e2e(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    fake_bin = _create_fake_ns3_binary(tmp_path)
    yaml_path = _write_mini_campaign_yaml(tmp_path)
    out_root = tmp_path / "raw_out"
    manifest_path = tmp_path / "processed" / "manifest.json"

    # 1. --require-clean-git aborts when git_dirty=True
    monkeypatch.setattr(
        "src.adapters.driving.cli.resolve_git_provenance",
        lambda: ("c" * 40, True),
    )
    rc_dirty = cli_main(
        [
            "run-campaign",
            "--campaign",
            str(yaml_path),
            "--require-clean-git",
            "--output-root",
            str(out_root),
            "--ns3-binary",
            str(fake_bin),
        ]
    )
    assert rc_dirty == 1
    assert "git_dirty=True" in capsys.readouterr().err

    # 2. Invalid --block or --block + --only-degenerate fails cleanly
    monkeypatch.setattr(
        "src.adapters.driving.cli.resolve_git_provenance",
        lambda: ("c" * 40, False),
    )
    assert (
        cli_main(
            [
                "run-campaign",
                "--campaign",
                str(yaml_path),
                "--block",
                "UNKNOWN_BLK",
                "--output-root",
                str(out_root),
                "--ns3-binary",
                str(fake_bin),
            ]
        )
        == 1
    )
    capsys.readouterr()
    assert (
        cli_main(
            [
                "run-campaign",
                "--campaign",
                str(yaml_path),
                "--block",
                "E-DC",
                "--only-degenerate",
                "--output-root",
                str(out_root),
                "--ns3-binary",
                str(fake_bin),
            ]
        )
        == 1
    )
    capsys.readouterr()

    # 3. Execute factors (2 runs) + E-DC (2 runs) with duplicate --block deduplication
    rc_part1 = cli_main(
        [
            "run-campaign",
            "--campaign",
            str(yaml_path),
            "--block",
            "E-DC",
            "--block",
            "factors",
            "--block",
            "E-DC",
            "--workers",
            "2",
            "--require-clean-git",
            "--output-root",
            str(out_root),
            "--ns3-binary",
            str(fake_bin),
        ]
    )
    assert rc_part1 == 0
    part1_out = capsys.readouterr().out
    assert (
        "[START] campaign_id=main_factorial total=4 existing=0 pending=4" in part1_out
    )
    assert "[PROGRESS]" in part1_out
    assert "eta=" in part1_out
    assert "[DONE] campaign_id=main_factorial completed=4" in part1_out

    # 4. Selective block checkpoint audit (--block E-DC while E-R is still pending)
    camp_dir = out_root / "main_factorial"
    rc_aud_blk = cli_main(
        [
            "audit-campaign",
            "--campaign",
            str(yaml_path),
            "--campaign-dir",
            str(camp_dir),
            "--block",
            "E-DC",
            "--workers",
            "2",
        ]
    )
    assert rc_aud_blk == 0
    assert "runs=2/2" in capsys.readouterr().out

    # Full audit fails while E-R (2 runs) is still missing
    assert (
        cli_main(
            [
                "audit-campaign",
                "--campaign",
                str(yaml_path),
                "--campaign-dir",
                str(camp_dir),
            ]
        )
        == 1
    )
    assert "missing=2" in capsys.readouterr().err

    # 5. Re-running WITHOUT --resume fails under CA-005
    assert (
        cli_main(
            [
                "run-campaign",
                "--campaign",
                str(yaml_path),
                "--workers",
                "2",
                "--output-root",
                str(out_root),
                "--ns3-binary",
                str(fake_bin),
            ]
        )
        == 1
    )
    assert "CA-005" in capsys.readouterr().err

    # 6. Re-running WITH --resume executes only the 2 remaining E-R scenarios
    rc_resume = cli_main(
        [
            "run-campaign",
            "--campaign",
            str(yaml_path),
            "--workers",
            "2",
            "--resume",
            "--require-clean-git",
            "--output-root",
            str(out_root),
            "--ns3-binary",
            str(fake_bin),
        ]
    )
    assert rc_resume == 0
    resume_out = capsys.readouterr().out
    assert (
        "[START] campaign_id=main_factorial total=6 existing=4 pending=2" in resume_out
    )
    assert "[DONE] campaign_id=main_factorial completed=6" in resume_out

    # 7. Hygiene rejections in audit-campaign: .tmp_*, stray root file, extra inner file
    orphan_tmp = camp_dir / ".tmp_orphan_123"
    orphan_tmp.mkdir()
    assert (
        cli_main(
            [
                "audit-campaign",
                "--campaign",
                str(yaml_path),
                "--campaign-dir",
                str(camp_dir),
            ]
        )
        == 1
    )
    assert ".tmp_orphan_123" in capsys.readouterr().err
    orphan_tmp.rmdir()

    stray_file = camp_dir / "notes.txt"
    stray_file.write_text("stray", encoding="utf-8")
    assert (
        cli_main(
            [
                "audit-campaign",
                "--campaign",
                str(yaml_path),
                "--campaign-dir",
                str(camp_dir),
            ]
        )
        == 1
    )
    assert "notes.txt" in capsys.readouterr().err
    stray_file.unlink()

    first_scen_dir = sorted(camp_dir.iterdir())[0]
    extra_inner = first_scen_dir / "extra.log"
    extra_inner.write_text("extra", encoding="utf-8")
    assert (
        cli_main(
            [
                "audit-campaign",
                "--campaign",
                str(yaml_path),
                "--campaign-dir",
                str(camp_dir),
            ]
        )
        == 1
    )
    assert "extra.log" in capsys.readouterr().err
    extra_inner.unlink()

    # 8. Full parallel audit succeeds and writes SHA-256 manifest
    rc_full_audit = cli_main(
        [
            "audit-campaign",
            "--campaign",
            str(yaml_path),
            "--campaign-dir",
            str(camp_dir),
            "--workers",
            "2",
            "--manifest-out",
            str(manifest_path),
        ]
    )
    assert rc_full_audit == 0
    audit_out = capsys.readouterr().out
    assert "[AUDIT-OK] campaign_id=main_factorial runs=6/6" in audit_out
    assert manifest_path.is_file()

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["expected_runs"] == 6
    assert manifest["found_runs"] == 6
    assert manifest["unique_git_commits"] == ["c" * 40]
    assert manifest["dirty_runs_count"] == 0
    assert manifest["failed_exit_codes_count"] == 0
    assert len(manifest["runs"]) == 6

    sample_entry = manifest["runs"][0]
    sample_dir = camp_dir / sample_entry["scenario_id"]
    assert (
        sample_entry["packets_sha256"]
        == hashlib.sha256((sample_dir / "packets.csv").read_bytes()).hexdigest()
    )
    assert (
        sample_entry["nodes_sha256"]
        == hashlib.sha256((sample_dir / "nodes.csv").read_bytes()).hexdigest()
    )
