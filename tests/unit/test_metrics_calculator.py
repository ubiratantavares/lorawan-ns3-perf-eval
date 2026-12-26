"""Unit tests for MetricsCalculator, JFI and ConfidenceInterval (RF-009, DOM-02/04)."""

import math
from dataclasses import replace
from pathlib import Path

import pytest

from src.adapters.driven import (
    FileSystemResultsAdapter,
    YamlConfigLoader,
    compute_scenario_sha256,
)
from src.core.domain import (
    ConfidenceInterval,
    HostInfo,
    NodeRecord,
    PacketRecord,
    PacketStatus,
    RunMetadata,
    ScenarioSpec,
    ScenarioValidationError,
    SimulationRun,
    StatisticalAnalysisError,
)
from src.core.services import (
    CANONICAL_POINT_METRICS,
    LoraToaCalculator,
    MetricsCalculator,
    WarmupFilter,
    compute_jains_fairness_index,
    compute_steady_sf_drift,
)
from src.core.services.metrics_calculator import derive_point_id, infer_block

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "main_factorial"


def _run(
    packets: tuple[PacketRecord, ...],
    nodes: tuple[NodeRecord, ...],
    *,
    dc: bool = True,
    radius: float = 300.0,
    scenario_id: str = "fact_n3_adr_p60_r01",
) -> SimulationRun:
    base: ScenarioSpec = YamlConfigLoader().load_scenario(
        ROOT / "configs" / "default_scenario.yaml"
    )
    topo = replace(base.topology, radius_m=radius, n_devices=len(nodes))
    lora = replace(base.lora_settings, duty_cycle_enabled=dc)
    spec = replace(
        base,
        scenario_id=scenario_id,
        warmup_seconds=100.0,
        duration_seconds=200.0,
        topology=topo,
        lora_settings=lora,
    )
    meta = RunMetadata(
        contract_version="1.0",
        scenario_id=scenario_id,
        campaign_id="unit",
        rng_seed=1,
        rng_run=1,
        ns3_version="3.48",
        lorawan_version="0.3.7",
        git_commit="a" * 40,
        git_dirty=False,
        scenario_sha256=compute_scenario_sha256(spec),
        started_at="2026-12-15T12:00:00Z",
        finished_at="2026-12-15T12:00:01Z",
        wall_clock_s=0.1,
        exit_code=0,
        host=HostInfo(os="Linux", cpu_count=12),
    )
    return SimulationRun(scenario=spec, metadata=meta, packets=packets, nodes=nodes)


def _pkt(
    t: float,
    pid: int,
    node: int,
    status: PacketStatus,
    *,
    gw: int = 0,
    dist: float = 100.0,
    sf: int = 7,
) -> PacketRecord:
    blocked = status == PacketStatus.DUTY_CYCLE_BLOCKED
    return PacketRecord(
        timestamp_s=t,
        packet_id=pid,
        node_id=node,
        gateway_id=-1 if blocked else gw,
        distance_m=dist,
        channel_hz=868_100_000.0,
        spreading_factor=sf,
        tx_power_dbm=14.0,
        rssi_dbm=None if blocked else -90.0,
        snr_db=None if blocked else 5.0,
        status=status,
    )


def _node(i: int, dist: float, energy: float = 1.0, sf: int = 7) -> NodeRecord:
    return NodeRecord(
        node_id=i,
        distance_m=dist,
        sf_initial=sf,
        sf_final=sf,
        packets_generated=1,
        energy_j=energy,
    )


def test_jfi_properties() -> None:
    assert compute_jains_fairness_index([]) == 0.0
    assert compute_jains_fairness_index([0.0, 0.0]) == 0.0
    assert compute_jains_fairness_index([0.5, 0.5, 0.5]) == pytest.approx(1.0)
    assert compute_jains_fairness_index([1.0, 0.0, 0.0, 0.0]) == pytest.approx(0.25)


def test_point_id_and_block_inference() -> None:
    assert derive_point_id("fact_n1000_adr_p60_r17") == "fact_n1000_adr_p60"
    assert derive_point_id("er_rad6000_n250_distance_p600_r30") == (
        "er_rad6000_n250_distance_p600"
    )
    assert infer_block("edc_n500_adr_p60_nodc_r03") == "E-DC"
    assert infer_block("d_single_r01") == "degenerate"
    with pytest.raises(StatisticalAnalysisError):
        infer_block("zzz_r01")


def test_metrics_partition_delay_rings_and_guards() -> None:
    toa7 = LoraToaCalculator.time_on_air_s(7, 20)
    payload = 20
    packets = (
        # transient (discarded in steady counts, but occupies the sub-band)
        _pkt(99.0, 0, 0, PacketStatus.SUCCESS),
        # node 0: steady, delivered by two gateways (dedup), min distance 100
        _pkt(100.0, 1, 0, PacketStatus.SUCCESS, gw=0, dist=100.0),
        _pkt(100.0, 1, 0, PacketStatus.COLLISION, gw=1, dist=150.0),
        # node 1 (middle ring): collision
        _pkt(110.0, 2, 1, PacketStatus.COLLISION, dist=150.0),
        # node 2 (outer ring): DC blocked, then under sensitivity
        _pkt(120.0, 3, 2, PacketStatus.DUTY_CYCLE_BLOCKED, dist=290.0),
        _pkt(150.0, 4, 2, PacketStatus.UNDER_SENSITIVITY, dist=290.0),
    )
    nodes = (_node(0, 100.0, 2.0), _node(1, 150.0, 4.0), _node(2, 290.0, 6.0))
    run = _run(packets, nodes)
    # scenario payload comes from default scenario
    payload = run.scenario.traffic.payload_bytes
    toa = LoraToaCalculator.time_on_air_s(7, payload)
    report = MetricsCalculator().compute(run)

    assert report.block == "factors"
    assert report.point_id == "fact_n3_adr_p60"
    assert report.steady_generated_count == 4
    assert report.steady_transmitted_count == 3
    assert report.steady_delivered_count == 1
    assert report.steady_collision_count == 1
    assert report.steady_under_sensitivity_count == 1
    assert report.steady_dc_blocked_count == 1
    closure = (
        report.steady_delivered_count
        + report.steady_collision_count
        + report.steady_under_sensitivity_count
        + report.steady_no_more_receivers_count
        + report.steady_gw_tx_busy_count
    )
    assert closure == report.steady_transmitted_count
    assert report.pdr_end_to_end == pytest.approx(1 / 4)
    assert report.pdr_phy == pytest.approx(1 / 3)
    assert report.goodput_bps == pytest.approx(8 * payload * 1 / 100.0)
    assert report.collision_rate_phy == pytest.approx(1 / 3)
    assert report.dc_block_rate == pytest.approx(1 / 4)
    assert report.energy_per_delivered_packet_j == pytest.approx(12.0)

    # Node 0 packet 0 at t=99 frees sub-band at 99 + ToA/0.01 (>> 100): MAC wait.
    wait = (99.0 + toa / 0.01) - 100.0
    phy = toa + 100.0 / 299_792_458.0
    assert report.mean_phy_delay_ms == pytest.approx(1000 * phy)
    assert report.mean_e2e_delay_ms == pytest.approx(1000 * (wait + phy))
    assert report.mean_e2e_delay_ms >= report.mean_phy_delay_ms
    assert toa7 > 0 and payload > 0

    # Rings: R=300 -> inner<=100, middle<=200, outer>200
    inner, middle, outer = report.distance_rings
    assert (inner.node_count, middle.node_count, outer.node_count) == (1, 1, 1)
    assert inner.mean_pdr_e2e == pytest.approx(1.0)
    assert middle.mean_pdr_e2e == 0.0
    assert outer.mean_pdr_e2e == 0.0
    assert outer.mean_energy_j == pytest.approx(6.0)
    assert report.jfi_global == pytest.approx(1 / 3)

    # SF decomposition (all SF7), zero-denominator guards for the others
    sf7 = report.sf_metrics[0]
    assert sf7.tx_count == 3 and sf7.tx_share == pytest.approx(1.0)
    assert sf7.collision_share == pytest.approx(1.0)
    sf12 = report.sf_metrics[-1]
    assert sf12.tx_count == 0 and sf12.collision_rate_sf == 0.0
    assert sf12.collision_share == 0.0
    assert sum(m.final_node_share for m in report.sf_metrics) == pytest.approx(1.0)


def test_metrics_no_delivery_and_dc_disabled_zero_mac_wait() -> None:
    packets = (_pkt(150.0, 1, 0, PacketStatus.COLLISION),)
    run = _run(packets, (_node(0, 10.0),), dc=False)
    r = MetricsCalculator().compute(run, block="E-DC")
    assert r.block == "E-DC"
    assert r.energy_per_delivered_packet_j is None
    assert r.mean_e2e_delay_ms == 0.0 and r.goodput_bps == 0.0

    packets = (_pkt(150.0, 1, 0, PacketStatus.SUCCESS),)
    r2 = MetricsCalculator().compute(_run(packets, (_node(0, 10.0),), dc=False))
    assert r2.mean_e2e_delay_ms == pytest.approx(r2.mean_phy_delay_ms)


def test_empty_steady_window_guards() -> None:
    r = MetricsCalculator().compute(_run((), (_node(0, 10.0),)))
    assert r.pdr_end_to_end == 0.0 and r.jfi_global == 0.0
    assert r.dc_block_rate == 0.0


def test_confidence_interval_invariants() -> None:
    ci = ConfidenceInterval(1.0, 0.25, 0.5, 30, 0.95, 2.045, 0.2, 0.8, 1.2)
    assert ci.to_dict()["sample_size"] == 30
    with pytest.raises(ScenarioValidationError):
        ConfidenceInterval(1.0, 0.25, 0.5, 30, 1.0, 2.0, 0.2, 0.8, 1.2)
    with pytest.raises(ScenarioValidationError):
        ConfidenceInterval(1.0, 0.25, 0.5, 0, 0.95, 2.0, 0.2, 0.8, 1.2)
    with pytest.raises(ScenarioValidationError):
        ConfidenceInterval(1.0, -0.1, 0.5, 30, 0.95, 2.0, 0.2, 0.8, 1.2)
    with pytest.raises(ScenarioValidationError):
        ConfidenceInterval(1.0, 0.25, 0.5, 30, 0.95, 2.0, 0.2, 1.1, 1.2)
    with pytest.raises(ScenarioValidationError):
        ConfidenceInterval(math.nan, 0.25, 0.5, 30, 0.95, 2.0, 0.2, 0.8, 1.2)


@pytest.mark.skipif(not RAW.is_dir(), reason="raw campaign data not available")
@pytest.mark.parametrize(
    "scenario_id",
    ["fact_n100_adr_p60_r01", "edc_n100_adr_p60_nodc_r01"],
)
def test_metrics_on_real_run_invariants(scenario_id: str) -> None:
    if not (RAW / scenario_id).is_dir():
        pytest.skip(f"{scenario_id} not available")
    run = FileSystemResultsAdapter(output_root=ROOT / "data" / "raw").load_run(
        "main_factorial", scenario_id
    )
    r = MetricsCalculator().compute(run)
    assert r.steady_delivered_count > 0
    assert 0.0 <= r.pdr_end_to_end <= r.pdr_phy <= 1.0
    assert r.mean_e2e_delay_ms >= r.mean_phy_delay_ms > 0.0
    assert r.energy_per_delivered_packet_j is not None
    assert 1.0 / r.n_devices - 1e-9 <= r.jfi_global <= 1.0 + 1e-9
    assert sum(x.node_count for x in r.distance_rings) == r.n_devices
    assert sum(x.tx_share for x in r.sf_metrics) == pytest.approx(1.0)
    assert (
        r.steady_delivered_count
        + r.steady_collision_count
        + r.steady_under_sensitivity_count
        + r.steady_no_more_receivers_count
        + r.steady_gw_tx_busy_count
        == r.steady_transmitted_count
    )
    if r.block == "E-DC":
        assert r.dc_block_rate == 0.0
    assert len(CANONICAL_POINT_METRICS) == 12


def test_steady_sf_drift_matches_sprint05_definition() -> None:
    # window [100, 200], midpoint 150: 1st half mean SF = 8, 2nd half = 10
    packets = (
        _pkt(110.0, 1, 0, PacketStatus.SUCCESS, sf=7),
        _pkt(120.0, 2, 0, PacketStatus.COLLISION, sf=9),
        _pkt(160.0, 3, 0, PacketStatus.SUCCESS, sf=10),
        _pkt(170.0, 4, 0, PacketStatus.DUTY_CYCLE_BLOCKED, sf=10),
    )
    run = _run(packets, (_node(0, 10.0),))
    assert compute_steady_sf_drift(WarmupFilter().apply(run)) == pytest.approx(2.0)
    assert MetricsCalculator().compute(run).steady_sf_drift == pytest.approx(2.0)
    # empty second half -> 0.0
    only_first = _run(packets[:2], (_node(0, 10.0),))
    assert MetricsCalculator().compute(only_first).steady_sf_drift == 0.0


def test_sf12_to_sf7_residual_mac_delay_and_p600_equality() -> None:
    """SF12->SF7 with T_app=60s incurs residual MAC wait; T_app=600s has zero wait."""
    # Window [1000, 2000]: SF12 at t=1100 locks sub-band for 100*ToA(12, 20B) ~ 131.9s
    base = YamlConfigLoader().load_scenario(ROOT / "configs" / "default_scenario.yaml")
    toa12 = LoraToaCalculator.time_on_air_s(12, base.traffic.payload_bytes)
    toa7 = LoraToaCalculator.time_on_air_s(7, base.traffic.payload_bytes)
    cycle12 = toa12 / 0.01  # ~131.89 s > 60 s, < 600 s

    # Case A: next packet SF7 arrives 60s later -> residual wait = cycle12 - 60
    p_fast = (
        _pkt(1100.0, 1, 0, PacketStatus.SUCCESS, sf=12, dist=200.0),
        _pkt(1160.0, 2, 0, PacketStatus.SUCCESS, sf=7, dist=200.0),
    )
    run_fast = _run(p_fast, (_node(0, 200.0, sf=12),), dc=True, radius=2000.0)
    run_fast = replace(
        run_fast,
        scenario=replace(
            run_fast.scenario, warmup_seconds=1000.0, duration_seconds=2000.0
        ),
    )
    rep_fast = MetricsCalculator().compute(run_fast)
    assert rep_fast.mean_e2e_delay_ms > rep_fast.mean_phy_delay_ms
    expected_wait_ms = 1000.0 * (cycle12 - 60.0) / 2.0
    assert (rep_fast.mean_e2e_delay_ms - rep_fast.mean_phy_delay_ms) == pytest.approx(
        expected_wait_ms, rel=1e-9
    )

    # Case B: next packet SF7 arrives 600s later -> no wait (e2e == phy)
    p_slow = (
        _pkt(1100.0, 1, 0, PacketStatus.SUCCESS, sf=12, dist=200.0),
        _pkt(1700.0, 2, 0, PacketStatus.SUCCESS, sf=7, dist=200.0),
    )
    run_slow = _run(p_slow, (_node(0, 200.0, sf=12),), dc=True, radius=2000.0)
    run_slow = replace(
        run_slow,
        scenario=replace(
            run_slow.scenario, warmup_seconds=1000.0, duration_seconds=2000.0
        ),
    )
    rep_slow = MetricsCalculator().compute(run_slow)
    assert rep_slow.mean_e2e_delay_ms == pytest.approx(
        rep_slow.mean_phy_delay_ms, abs=1e-12
    )
    assert toa7 < toa12


def test_distance_rings_include_3d_boundary_nodes_above_radius() -> None:
    """Nodes at disk edge have d_3D = sqrt(R^2 + 13.8^2) > R and belong to outer."""
    radius = 2000.0
    d_edge_3d = math.sqrt(radius * radius + 13.8 * 13.8)
    assert d_edge_3d > radius
    nodes = (
        _node(0, 200.0),
        _node(1, 1000.0),
        _node(2, d_edge_3d),
    )
    packets = (
        _pkt(120.0, 1, 0, PacketStatus.SUCCESS, dist=200.0),
        _pkt(130.0, 2, 1, PacketStatus.SUCCESS, dist=1000.0),
        _pkt(140.0, 3, 2, PacketStatus.SUCCESS, dist=d_edge_3d),
    )
    rep = MetricsCalculator().compute(_run(packets, nodes, radius=radius))
    inner, middle, outer = rep.distance_rings
    assert (inner.node_count, middle.node_count, outer.node_count) == (1, 1, 1)
    assert sum(r.node_count for r in rep.distance_rings) == 3
