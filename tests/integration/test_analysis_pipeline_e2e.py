"""End-to-end tests for CampaignAnalysisService and CLI analyze-campaign (RF-009)."""

import csv
import hashlib
import json
import math
import shutil
from pathlib import Path

from src.adapters.driven import (
    FileSystemResultsAdapter,
    JsonSchemaContractValidator,
    YamlConfigLoader,
    compute_scenario_sha256,
)
from src.adapters.driving import CampaignAnalysisService
from src.adapters.driving import main as cli_main
from src.adapters.driving.analysis_service import (
    HYPOTHESIS_PAIRED_TESTS_COLUMNS,
    POINT_STATISTICS_COLUMNS,
    RUN_METRICS_COLUMNS,
    SF_DISTRIBUTION_COLUMNS,
    STRATIFIED_JFI_COLUMNS,
)
from src.core.domain import (
    HostInfo,
    NodeRecord,
    PacketRecord,
    PacketStatus,
    RunMetadata,
    ScenarioSpec,
)
from src.core.services import CampaignExpander
from src.ports.driven import SimulationExecutionOutput
from src.ports.driving import IAnalysisService

MINI_CAMPAIGN_YAML = """campaign_id: mini_factorial
contract_version: "1.0"

base_scenario:
  duration_seconds: 6600
  warmup_seconds: 3000
  topology: {radius_m: 2000, n_gateways: 1}
  lora_settings:
    region: EU868
    n_channels: 3
    duty_cycle_enabled: true
    realistic_channel: false
  traffic: {payload_bytes: 20}

stochastic:
  rng_seed: 1
  rng_runs: {first: 1, last: 3}

factors:
  - {name: n_devices, path: topology.n_devices, levels: [6, 12]}
  - name: sf_strategy
    path: lora_settings.sf_strategy
    levels: [RANDOM, DISTANCE, ADR]
  - {name: app_period_s, path: traffic.app_period_s, levels: [60, 600]}

complementary:
  - id: E-DC
    overrides:
      lora_settings.sf_strategy: ADR
      traffic.app_period_s: 60
      lora_settings.duty_cycle_enabled: false
    vary: [n_devices]
  - id: E-R
    overrides:
      topology.radius_m: 6000
      traffic.app_period_s: 600
    vary: [n_devices]
    levels: {sf_strategy: [DISTANCE, ADR]}
"""

EXPECTED_ARTIFACTS = (
    "run_metrics.csv",
    "point_statistics.csv",
    "stratified_jfi_statistics.csv",
    "sf_distribution_statistics.csv",
    "hypothesis_paired_tests.csv",
    "factorial_anova_and_h1.json",
    "sprint07_analysis_report.json",
)


def _persist_synthetic_run(
    repo: FileSystemResultsAdapter,
    spec: ScenarioSpec,
    *,
    campaign_id: str,
    git_dirty: bool = False,
) -> None:
    n_dev = spec.topology.n_devices
    radius = spec.topology.radius_m
    run_idx = spec.stochastic.rng_run
    dc_on = spec.lora_settings.duty_cycle_enabled
    strat = spec.lora_settings.sf_strategy.value

    # Spread nodes across inner, middle, outer (including 3D boundary > radius)
    ring_fracs = (0.15, 0.50, 1.0)
    nodes: list[NodeRecord] = []
    packets: list[PacketRecord] = []
    pkt_id = 0

    for nid in range(n_dev):
        frac = ring_fracs[nid % 3]
        r2d = frac * radius
        dist_3d = math.sqrt(r2d * r2d + 13.8 * 13.8)
        sf_init = 12 if strat == "ADR" else (7 + (nid % 6))
        sf_fin = 7 if strat == "DISTANCE" else (7 + ((nid + run_idx) % 3))
        node_pkts = 0

        # Transient packet (< warmup)
        packets.append(
            PacketRecord(
                timestamp_s=100.0 + nid * 0.5,
                packet_id=pkt_id,
                node_id=nid,
                gateway_id=0,
                distance_m=dist_3d,
                channel_hz=868_100_000.0,
                spreading_factor=sf_init,
                tx_power_dbm=14.0,
                rssi_dbm=-95.0,
                snr_db=6.0,
                status=PacketStatus.SUCCESS,
            )
        )
        pkt_id += 1
        node_pkts += 1

        # Steady packets: mix SUCCESS, COLLISION, and optional DC block
        for k in range(3):
            t_s = 3200.0 + k * 200.0 + nid * 0.1 + run_idx * 0.01
            if dc_on and spec.traffic.app_period_s == 60.0 and k == 2 and nid == 0:
                status = PacketStatus.DUTY_CYCLE_BLOCKED
            elif k == 1 and (nid + run_idx) % (3 if strat == "ADR" else 2) == 0:
                status = PacketStatus.COLLISION
            else:
                status = PacketStatus.SUCCESS

            is_dc = status == PacketStatus.DUTY_CYCLE_BLOCKED
            packets.append(
                PacketRecord(
                    timestamp_s=t_s,
                    packet_id=pkt_id,
                    node_id=nid,
                    gateway_id=-1 if is_dc else 0,
                    distance_m=dist_3d,
                    channel_hz=868_100_000.0,
                    spreading_factor=sf_fin,
                    tx_power_dbm=14.0,
                    rssi_dbm=None if is_dc else -95.0,
                    snr_db=None if is_dc else 6.0,
                    status=status,
                )
            )
            pkt_id += 1
            node_pkts += 1

        nodes.append(
            NodeRecord(
                node_id=nid,
                distance_m=dist_3d,
                sf_initial=sf_init,
                sf_final=sf_fin,
                packets_generated=node_pkts,
                energy_j=0.12 + 0.01 * (nid % 3) + 0.002 * run_idx,
            )
        )

    pkt_lines = [
        "timestamp_s,packet_id,node_id,gateway_id,distance_m,channel_hz,"
        "spreading_factor,tx_power_dbm,rssi_dbm,snr_db,status"
    ]
    for p in packets:
        rssi_s = "" if p.rssi_dbm is None else f"{p.rssi_dbm:.6f}"
        snr_s = "" if p.snr_db is None else f"{p.snr_db:.6f}"
        pkt_lines.append(
            f"{p.timestamp_s:.6f},{p.packet_id},{p.node_id},{p.gateway_id},"
            f"{p.distance_m:.6f},{int(p.channel_hz)},{p.spreading_factor},"
            f"{p.tx_power_dbm:.6f},{rssi_s},{snr_s},{p.status.value}"
        )
    node_lines = ["node_id,distance_m,sf_initial,sf_final,packets_generated,energy_j"]
    for n in nodes:
        node_lines.append(
            f"{n.node_id},{n.distance_m:.6f},{n.sf_initial},{n.sf_final},"
            f"{n.packets_generated},{n.energy_j:.6f}"
        )

    meta = RunMetadata(
        contract_version="1.0",
        scenario_id=spec.scenario_id,
        campaign_id=campaign_id,
        rng_seed=spec.stochastic.rng_seed,
        rng_run=spec.stochastic.rng_run,
        ns3_version="3.48",
        lorawan_version="0.3.7",
        git_commit="b" * 40,
        git_dirty=git_dirty,
        scenario_sha256=compute_scenario_sha256(spec),
        started_at="2027-01-06T10:00:00Z",
        finished_at="2027-01-06T10:00:01Z",
        wall_clock_s=1.0,
        exit_code=0,
        host=HostInfo(os="Linux", cpu_count=12),
    )
    out = SimulationExecutionOutput(
        metadata=meta,
        packets=tuple(packets),
        nodes=tuple(nodes),
        raw_packets_csv=("\n".join(pkt_lines) + "\n").encode("utf-8"),
        raw_nodes_csv=("\n".join(node_lines) + "\n").encode("utf-8"),
    )
    repo.save_execution(campaign_id, spec, out)


def _build_mini_campaign(
    tmp_path: Path,
    *,
    git_dirty: bool = False,
) -> tuple[Path, Path]:
    tmp_path.mkdir(parents=True, exist_ok=True)
    yaml_path = tmp_path / "mini_factorial.yaml"
    yaml_path.write_text(MINI_CAMPAIGN_YAML, encoding="utf-8")
    raw_root = tmp_path / "raw"
    validator = JsonSchemaContractValidator()
    loader = YamlConfigLoader(validator=validator)
    repo = FileSystemResultsAdapter(output_root=raw_root, validator=validator)

    campaign_dict = loader.load_campaign_dict(yaml_path)
    expander = CampaignExpander()
    campaign_id = expander.extract_campaign_id(campaign_dict)
    blocks = expander.expand_by_block(campaign_dict, include_degenerate=False)
    for specs in blocks.values():
        for spec in specs:
            _persist_synthetic_run(
                repo, spec, campaign_id=campaign_id, git_dirty=git_dirty
            )
    return yaml_path, raw_root / campaign_id


def test_analysis_service_implements_driving_port() -> None:
    assert isinstance(CampaignAnalysisService(), IAnalysisService)


def test_cli_analyze_campaign_e2e_determinism_and_schemas(tmp_path: Path) -> None:
    yaml_path, campaign_dir = _build_mini_campaign(tmp_path)
    out_w1 = tmp_path / "processed_w1"
    out_w2 = tmp_path / "processed_w2"

    rc1 = cli_main(
        [
            "analyze-campaign",
            "--campaign",
            str(yaml_path),
            "--campaign-dir",
            str(campaign_dir),
            "--output-dir",
            str(out_w1),
            "--workers",
            "1",
        ]
    )
    rc2 = cli_main(
        [
            "analyze-campaign",
            "--campaign",
            str(yaml_path),
            "--campaign-dir",
            str(campaign_dir),
            "--output-dir",
            str(out_w2),
            "--workers",
            "2",
        ]
    )
    assert rc1 == 0
    assert rc2 == 0

    # RNF-001: byte-identical SHA-256 across --workers 1 and --workers 2
    for fname in EXPECTED_ARTIFACTS:
        p1 = out_w1 / fname
        p2 = out_w2 / fname
        assert p1.is_file() and p2.is_file()
        sha1 = hashlib.sha256(p1.read_bytes()).hexdigest()
        sha2 = hashlib.sha256(p2.read_bytes()).hexdigest()
        assert sha1 == sha2, f"Non-deterministic output across workers in {fname}"

    # Verify report manifest hashes and exact CSV schemas + row counts
    report = json.loads(
        (out_w1 / "sprint07_analysis_report.json").read_text(encoding="utf-8")
    )
    assert report["campaign_id"] == "mini_factorial"
    assert report["expected_runs"] == report["found_runs"] == 54
    assert report["dirty_runs_count"] == 0
    assert len(report["artifact_sha256"]) == 6
    for fname, expected_sha in report["artifact_sha256"].items():
        actual_sha = hashlib.sha256((out_w1 / fname).read_bytes()).hexdigest()
        assert actual_sha == expected_sha

    expected_csv_specs = [
        ("run_metrics.csv", RUN_METRICS_COLUMNS, 54),
        ("point_statistics.csv", POINT_STATISTICS_COLUMNS, 18 * 12),
        ("stratified_jfi_statistics.csv", STRATIFIED_JFI_COLUMNS, 18 * 3),
        ("sf_distribution_statistics.csv", SF_DISTRIBUTION_COLUMNS, 18 * 6),
        ("hypothesis_paired_tests.csv", HYPOTHESIS_PAIRED_TESTS_COLUMNS, 72),
    ]
    for fname, cols, expected_rows in expected_csv_specs:
        with (out_w1 / fname).open(encoding="utf-8") as fh:
            reader = csv.reader(fh)
            header = tuple(next(reader))
            data_rows = list(reader)
        assert header == cols, f"Schema mismatch in {fname}"
        assert len(data_rows) == expected_rows, f"Row count mismatch in {fname}"

    anova_doc = json.loads(
        (out_w1 / "factorial_anova_and_h1.json").read_text(encoding="utf-8")
    )
    assert anova_doc["campaign_id"] == "mini_factorial"
    assert len(anova_doc["three_way_anova"]) == 5
    assert set(anova_doc["h1_regression"].keys()) == {"60", "600"}
    for table in anova_doc["three_way_anova"].values():
        assert sum(c["df"] for c in table["components"]) == 35
        assert abs(sum(c["eta_squared"] for c in table["components"]) - 1.0) < 1e-9


def test_cli_analyze_campaign_rejects_corrupted_or_dirty_inputs(tmp_path: Path) -> None:
    yaml_path, campaign_dir = _build_mini_campaign(tmp_path / "dirty", git_dirty=True)
    out_dir = tmp_path / "out_dirty"

    # 1. git_dirty=True rejected without --allow-dirty
    rc_fail = cli_main(
        [
            "analyze-campaign",
            "--campaign",
            str(yaml_path),
            "--campaign-dir",
            str(campaign_dir),
            "--output-dir",
            str(out_dir),
        ]
    )
    assert rc_fail == 1

    # Accepted with --allow-dirty
    rc_ok = cli_main(
        [
            "analyze-campaign",
            "--campaign",
            str(yaml_path),
            "--campaign-dir",
            str(campaign_dir),
            "--output-dir",
            str(out_dir),
            "--allow-dirty",
        ]
    )
    assert rc_ok == 0

    # 2. Orphan .tmp_* directory rejected
    orphan = campaign_dir / ".tmp_leftover"
    orphan.mkdir()
    rc_tmp = cli_main(
        [
            "analyze-campaign",
            "--campaign",
            str(yaml_path),
            "--campaign-dir",
            str(campaign_dir),
            "--output-dir",
            str(out_dir),
            "--allow-dirty",
        ]
    )
    assert rc_tmp == 1
    orphan.rmdir()

    # 3. Missing scenario rejected
    first_scen = sorted(campaign_dir.iterdir())[0]
    shutil.rmtree(first_scen)
    rc_missing = cli_main(
        [
            "analyze-campaign",
            "--campaign",
            str(yaml_path),
            "--campaign-dir",
            str(campaign_dir),
            "--output-dir",
            str(out_dir),
            "--allow-dirty",
        ]
    )
    assert rc_missing == 1

    # 4. Negative --workers rejected
    rc_neg = cli_main(
        [
            "analyze-campaign",
            "--campaign",
            str(yaml_path),
            "--campaign-dir",
            str(campaign_dir),
            "--workers",
            "-1",
        ]
    )
    assert rc_neg == 1
