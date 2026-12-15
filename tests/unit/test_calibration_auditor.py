"""Unit tests for CalibrationAuditor and CLI audit-calibration (CA-003, ADR-003)."""

from dataclasses import replace
from pathlib import Path

import pytest

from src.adapters.driven import (
    FileSystemResultsAdapter,
    JsonSchemaContractValidator,
    YamlConfigLoader,
    compute_scenario_sha256,
)
from src.adapters.driving import main as cli_main
from src.core.domain import (
    CalibrationError,
    HostInfo,
    LoraSettings,
    NodeRecord,
    PacketRecord,
    PacketStatus,
    Region,
    RunMetadata,
    SfStrategy,
    SimulationRun,
    TopologyConfig,
    TrafficConfig,
)
from src.core.services import CalibrationAuditor, LoraToaCalculator
from src.ports.driven import SimulationExecutionOutput

ROOT = Path(__file__).resolve().parents[2]


def _build_d_single_run(
    *,
    scenario_id: str = "d_single_n1_distance_p600_r01",
    n_devices: int = 1,
    statuses: tuple[PacketStatus, ...] = (
        PacketStatus.SUCCESS,
        PacketStatus.SUCCESS,
        PacketStatus.SUCCESS,
    ),
    timestamps: tuple[float, ...] = (3000.0, 3600.0, 4200.0),
    node_sf_final: int = 7,
    packet_sf: int = 7,
) -> SimulationRun:
    base = YamlConfigLoader().load_scenario(ROOT / "configs" / "default_scenario.yaml")
    spec = replace(
        base,
        scenario_id=scenario_id,
        warmup_seconds=3000.0,
        duration_seconds=4800.0,
        topology=TopologyConfig(radius_m=2000.0, n_gateways=1, n_devices=n_devices),
        lora_settings=LoraSettings(Region.EU868, 3, SfStrategy.DISTANCE, True, False),
        traffic=TrafficConfig(app_period_s=600.0, payload_bytes=20),
    )
    packets = tuple(
        PacketRecord(
            timestamp_s=ts,
            packet_id=idx,
            node_id=0,
            gateway_id=-1 if st == PacketStatus.DUTY_CYCLE_BLOCKED else 0,
            distance_m=300.0,
            channel_hz=868_100_000.0,
            spreading_factor=packet_sf,
            tx_power_dbm=14.0,
            rssi_dbm=None if st == PacketStatus.DUTY_CYCLE_BLOCKED else -92.0,
            snr_db=None if st == PacketStatus.DUTY_CYCLE_BLOCKED else 9.5,
            status=st,
        )
        for idx, (ts, st) in enumerate(zip(timestamps, statuses, strict=True))
    )
    nodes = tuple(
        NodeRecord(
            node_id=nid,
            distance_m=300.0,
            sf_initial=7,
            sf_final=node_sf_final,
            packets_generated=len(packets) if nid == 0 else 0,
            energy_j=0.05,
        )
        for nid in range(n_devices)
    )
    meta = RunMetadata(
        contract_version="1.0",
        scenario_id=scenario_id,
        campaign_id="cal_unit",
        rng_seed=1,
        rng_run=1,
        ns3_version="3.48",
        lorawan_version="0.3.7",
        git_commit="c" * 40,
        git_dirty=False,
        scenario_sha256=compute_scenario_sha256(spec),
        started_at="2026-12-15T12:00:00Z",
        finished_at="2026-12-15T12:00:01Z",
        wall_clock_s=0.12,
        exit_code=0,
        host=HostInfo(os="Linux", cpu_count=12),
    )
    return SimulationRun(scenario=spec, metadata=meta, packets=packets, nodes=nodes)


def test_calibration_auditor_evaluate_run_and_d_single_ca003_pass() -> None:
    auditor = CalibrationAuditor()
    run = _build_d_single_run()
    rep = auditor.assert_d_single_ca003(run)

    assert rep.pdr_end_to_end == pytest.approx(1.0)
    assert rep.pdr_phy == pytest.approx(1.0)
    assert rep.max_inter_tx_jitter_s == pytest.approx(0.0)
    assert rep.mean_analytic_delay_s == pytest.approx(
        LoraToaCalculator.expected_uplink_delay_s(7, 20, 300.0)
    )
    assert rep.nodes_sf_changed_count == 0
    assert rep.steady_sf_drift == pytest.approx(0.0)


def test_calibration_auditor_sf_convergence_and_drift_metrics() -> None:
    base = YamlConfigLoader().load_scenario(ROOT / "configs" / "default_scenario.yaml")
    spec = replace(base, warmup_seconds=3000.0, duration_seconds=6600.0)
    # First half [3000, 4800): SF10; Second half [4800, 6600]: SF7 -> drift = 3.0
    packets = (
        PacketRecord(
            3100.0,
            0,
            0,
            0,
            400.0,
            868_100_000.0,
            10,
            14.0,
            -98.0,
            6.0,
            PacketStatus.SUCCESS,
        ),
        PacketRecord(
            5000.0,
            1,
            1,
            0,
            400.0,
            868_300_000.0,
            7,
            14.0,
            -90.0,
            9.0,
            PacketStatus.SUCCESS,
        ),
    )
    nodes = (
        NodeRecord(0, 400.0, 12, 7, 1, 0.2),
        NodeRecord(1, 1800.0, 12, 12, 1, 0.8),
    )
    meta = RunMetadata(
        contract_version="1.0",
        scenario_id=spec.scenario_id,
        campaign_id="cal_drift",
        rng_seed=1,
        rng_run=1,
        ns3_version="3.48",
        lorawan_version="0.3.7",
        git_commit="d" * 40,
        git_dirty=False,
        scenario_sha256=compute_scenario_sha256(spec),
        started_at="2026-12-15T12:00:00Z",
        finished_at="2026-12-15T12:00:01Z",
        wall_clock_s=0.2,
        exit_code=0,
        host=HostInfo(os="Linux", cpu_count=12),
    )
    rep = CalibrationAuditor().evaluate_run(
        SimulationRun(scenario=spec, metadata=meta, packets=packets, nodes=nodes)
    )
    assert rep.nodes_sf_changed_count == 1
    assert rep.nodes_sf_changed_fraction == pytest.approx(0.5)
    assert rep.mean_sf_final == pytest.approx(9.5)
    assert rep.steady_sf_drift == pytest.approx(3.0)


@pytest.mark.parametrize(
    ("override_kwargs", "match_msg"),
    [
        ({"n_devices": 2}, "n_devices=1"),
        (
            {
                "statuses": (
                    PacketStatus.SUCCESS,
                    PacketStatus.UNDER_SENSITIVITY,
                    PacketStatus.SUCCESS,
                )
            },
            "pdr_end_to_end",
        ),
        (
            {
                "statuses": tuple([PacketStatus.SUCCESS] * 100)
                + (PacketStatus.DUTY_CYCLE_BLOCKED,),
                "timestamps": tuple(3000.0 + 10.0 * i for i in range(101)),
            },
            "steady_dc_blocked_count",
        ),
        (
            {
                "statuses": tuple([PacketStatus.SUCCESS] * 100)
                + (PacketStatus.COLLISION,),
                "timestamps": tuple(3000.0 + 600.0 * i for i in range(101)),
            },
            "COLLISION",
        ),
        (
            {"timestamps": (3000.0, 3600.005, 4200.005)},
            "jitter",
        ),
        (
            {"node_sf_final": 12, "packet_sf": 7},
            "ToA",
        ),
    ],
)
def test_assert_d_single_ca003_rejects_violations(
    override_kwargs: dict[str, object],
    match_msg: str,
) -> None:
    auditor = CalibrationAuditor()
    bad_run = _build_d_single_run(**override_kwargs)  # type: ignore[arg-type]
    with pytest.raises(CalibrationError, match=match_msg):
        auditor.assert_d_single_ca003(bad_run)


def test_cli_audit_calibration_success_and_failure_exit_codes(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    val = JsonSchemaContractValidator()
    repo = FileSystemResultsAdapter(output_root=tmp_path, validator=val)

    good_run = _build_d_single_run()
    raw_pkts = (
        "timestamp_s,packet_id,node_id,gateway_id,distance_m,channel_hz,"
        "spreading_factor,tx_power_dbm,rssi_dbm,snr_db,status\n"
        + "\n".join(
            f"{p.timestamp_s:.6f},{p.packet_id},{p.node_id},{p.gateway_id},"
            f"{p.distance_m:.6f},{p.channel_hz:.6f},{p.spreading_factor},"
            f"{p.tx_power_dbm:.6f},{p.rssi_dbm:.6f},{p.snr_db:.6f},{p.status.value}"
            for p in good_run.packets
        )
        + "\n"
    ).encode("utf-8")
    raw_nodes = (
        b"node_id,distance_m,sf_initial,sf_final,packets_generated,energy_j\n"
        b"0,300.000000,7,7,3,0.050000\n"
    )
    repo.save_execution(
        "cal_unit",
        good_run.scenario,
        SimulationExecutionOutput(
            metadata=good_run.metadata,
            packets=good_run.packets,
            nodes=good_run.nodes,
            raw_packets_csv=raw_pkts,
            raw_nodes_csv=raw_nodes,
        ),
    )

    rc_ok = cli_main(
        ["audit-calibration", "--campaign-dir", str(tmp_path / "cal_unit")]
    )
    assert rc_ok == 0
    out = capsys.readouterr().out
    assert "[AUDIT] scenario_id=d_single_n1_distance_p600_r01" in out
    assert "[SUMMARY] runs=1" in out

    # Missing directory -> exit code 1
    rc_missing = cli_main(
        ["audit-calibration", "--campaign-dir", str(tmp_path / "missing_camp")]
    )
    assert rc_missing == 1
    assert "[ERROR]" in capsys.readouterr().err

    # Empty campaign directory -> exit code 1
    empty_dir = tmp_path / "empty_camp"
    empty_dir.mkdir()
    rc_empty = cli_main(["audit-calibration", "--campaign-dir", str(empty_dir)])
    assert rc_empty == 1
    assert "[ERROR]" in capsys.readouterr().err
