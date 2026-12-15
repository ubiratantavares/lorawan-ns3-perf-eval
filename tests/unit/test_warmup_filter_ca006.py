"""Unit tests for WarmupFilter steady-state projection (RF-009, CA-006, ADR-003)."""

from dataclasses import replace
from pathlib import Path

import pytest

from src.adapters.driven import YamlConfigLoader, compute_scenario_sha256
from src.core.domain import (
    HostInfo,
    NodeRecord,
    PacketRecord,
    PacketStatus,
    RunMetadata,
    ScenarioSpec,
    ScenarioValidationError,
    SimulationRun,
)
from src.core.services import WarmupFilter

ROOT = Path(__file__).resolve().parents[2]


def _make_run(
    *,
    warmup_s: float = 3000.0,
    duration_s: float = 6600.0,
    packets: tuple[PacketRecord, ...],
    nodes: tuple[NodeRecord, ...],
) -> SimulationRun:
    base: ScenarioSpec = YamlConfigLoader().load_scenario(
        ROOT / "configs" / "default_scenario.yaml"
    )
    spec = replace(base, warmup_seconds=warmup_s, duration_seconds=duration_s)
    meta = RunMetadata(
        contract_version="1.0",
        scenario_id=spec.scenario_id,
        campaign_id="unit_ca006",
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
    timestamp_s: float,
    packet_id: int,
    *,
    node_id: int = 0,
    gateway_id: int = 0,
    sf: int = 7,
    status: PacketStatus = PacketStatus.SUCCESS,
) -> PacketRecord:
    is_dc = status == PacketStatus.DUTY_CYCLE_BLOCKED
    return PacketRecord(
        timestamp_s=timestamp_s,
        packet_id=packet_id,
        node_id=node_id,
        gateway_id=-1 if is_dc else gateway_id,
        distance_m=250.0,
        channel_hz=868_100_000.0,
        spreading_factor=sf,
        tx_power_dbm=14.0,
        rssi_dbm=None if is_dc else -95.0,
        snr_db=None if is_dc else 8.0,
        status=status,
    )


def test_warmup_filter_strict_boundary_multigw_dedup_and_pdr_denominators() -> None:
    nodes = (
        NodeRecord(0, 250.0, 12, 7, 4, 1.25),
        NodeRecord(1, 500.0, 12, 8, 2, 2.75),
    )
    packets = (
        # Transient (< 3000.0): packet_id=0 across 2 gateways -> 1 distinct discarded
        _pkt(2999.999999, 0, gateway_id=0, status=PacketStatus.SUCCESS),
        _pkt(2999.999999, 0, gateway_id=1, status=PacketStatus.COLLISION),
        # Exact boundary (== 3000.0): packet_id=1 delivered on gw 1, collided on gw 0
        _pkt(3000.0, 1, gateway_id=0, status=PacketStatus.COLLISION),
        _pkt(3000.0, 1, gateway_id=1, status=PacketStatus.SUCCESS),
        # Steady PHY loss: packet_id=2 collided on both gateways
        _pkt(3600.0, 2, gateway_id=0, status=PacketStatus.COLLISION),
        _pkt(3600.0, 2, gateway_id=1, status=PacketStatus.UNDER_SENSITIVITY),
        # Steady MAC duty-cycle drop: packet_id=3
        _pkt(4200.0, 3, node_id=1, status=PacketStatus.DUTY_CYCLE_BLOCKED),
    )
    run = _make_run(packets=packets, nodes=nodes)
    steady = WarmupFilter().apply(run)

    assert steady.effective_duration_s == pytest.approx(3600.0)
    assert steady.transient_discarded_count == 1
    assert len(steady.steady_packets) == 5
    assert all(p.timestamp_s >= 3000.0 for p in steady.steady_packets)
    assert steady.steady_transmitted_count == 2
    assert steady.steady_delivered_count == 1
    assert steady.steady_dc_blocked_count == 1
    assert steady.steady_generated_count == 3
    assert steady.pdr_phy == pytest.approx(1.0 / 2.0)
    assert steady.pdr_end_to_end == pytest.approx(1.0 / 3.0)
    assert steady.total_steady_energy_j == pytest.approx(4.00)


def test_warmup_filter_empty_steady_window_returns_zero_pdr() -> None:
    nodes = (NodeRecord(0, 100.0, 7, 7, 1, 0.0),)
    packets = (_pkt(100.0, 0, status=PacketStatus.SUCCESS),)
    steady = WarmupFilter().apply(_make_run(packets=packets, nodes=nodes))

    assert steady.transient_discarded_count == 1
    assert steady.steady_generated_count == 0
    assert steady.pdr_end_to_end == 0.0
    assert steady.pdr_phy == 0.0


def test_warmup_filter_rejects_contradictory_dc_and_phy_packet_id() -> None:
    nodes = (NodeRecord(0, 100.0, 7, 7, 1, 0.5),)
    packets = (
        _pkt(3100.0, 7, gateway_id=0, status=PacketStatus.SUCCESS),
        _pkt(3100.0, 7, status=PacketStatus.DUTY_CYCLE_BLOCKED),
    )
    with pytest.raises(ScenarioValidationError, match="both DUTY_CYCLE_BLOCKED"):
        WarmupFilter().apply(_make_run(packets=packets, nodes=nodes))
