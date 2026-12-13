"""Unit tests for PacketConservationChecker enforcing CA-004 (RF-004)."""

import pytest

from src.core.domain import (
    NodeRecord,
    PacketConservationError,
    PacketRecord,
    PacketStatus,
)
from src.core.services import PacketConservationChecker


def _phy_pkt(
    packet_id: int,
    node_id: int,
    gateway_id: int = 0,
    status: PacketStatus = PacketStatus.SUCCESS,
) -> PacketRecord:
    return PacketRecord(
        timestamp_s=600.0 + packet_id,
        packet_id=packet_id,
        node_id=node_id,
        gateway_id=gateway_id,
        distance_m=500.0,
        channel_hz=868100000.0,
        spreading_factor=7,
        tx_power_dbm=14.0,
        rssi_dbm=-100.0,
        snr_db=5.0,
        status=status,
    )


def _dc_pkt(packet_id: int, node_id: int) -> PacketRecord:
    return PacketRecord(
        timestamp_s=600.0 + packet_id,
        packet_id=packet_id,
        node_id=node_id,
        gateway_id=-1,
        distance_m=500.0,
        channel_hz=868100000.0,
        spreading_factor=12,
        tx_power_dbm=14.0,
        rssi_dbm=None,
        snr_db=None,
        status=PacketStatus.DUTY_CYCLE_BLOCKED,
    )


def _node(node_id: int, packets_generated: int) -> NodeRecord:
    return NodeRecord(
        node_id=node_id,
        distance_m=500.0,
        sf_initial=7,
        sf_final=7,
        packets_generated=packets_generated,
        energy_j=0.2,
    )


def test_conservation_passes_with_single_and_multi_gateway_and_dc_blocks() -> None:
    checker = PacketConservationChecker()
    nodes = (_node(0, 3), _node(1, 1))
    packets = (
        _phy_pkt(0, node_id=0, gateway_id=0, status=PacketStatus.SUCCESS),
        _phy_pkt(0, node_id=0, gateway_id=1, status=PacketStatus.COLLISION),
        _phy_pkt(1, node_id=0, gateway_id=0, status=PacketStatus.UNDER_SENSITIVITY),
        _phy_pkt(1, node_id=0, gateway_id=1, status=PacketStatus.NO_MORE_RECEIVERS),
        _dc_pkt(2, node_id=0),
        _phy_pkt(3, node_id=1, gateway_id=0, status=PacketStatus.GW_TX_BUSY),
        _phy_pkt(3, node_id=1, gateway_id=1, status=PacketStatus.SUCCESS),
    )
    checker.verify(packets, nodes, expected_gateways=2)


def test_conservation_fails_on_eq1_node_count_mismatch() -> None:
    checker = PacketConservationChecker()
    nodes = (_node(0, 3),)
    packets = (_phy_pkt(0, node_id=0), _dc_pkt(1, node_id=0))
    with pytest.raises(PacketConservationError, match=r"Eq\.1"):
        checker.verify(packets, nodes, expected_gateways=1)


def test_conservation_fails_on_eq2_missing_gateway_outcome() -> None:
    checker = PacketConservationChecker()
    nodes = (_node(0, 2),)
    packets = (
        _phy_pkt(0, node_id=0, gateway_id=0),
        _phy_pkt(0, node_id=0, gateway_id=1),
        _phy_pkt(1, node_id=0, gateway_id=0),
    )
    with pytest.raises(PacketConservationError, match=r"Eq\.2"):
        checker.verify(packets, nodes, expected_gateways=2)

    # Also fails when second gateway emitted zero rows at all
    only_gw0 = (_phy_pkt(0, node_id=0, gateway_id=0),)
    with pytest.raises(PacketConservationError, match=r"Eq\.2"):
        checker.verify(only_gw0, (_node(0, 1),), expected_gateways=2)


def test_conservation_rejects_malformed_dc_or_duplicate_rows() -> None:
    checker = PacketConservationChecker()

    bad_dc_gw = PacketRecord(
        timestamp_s=10.0,
        packet_id=0,
        node_id=0,
        gateway_id=0,
        distance_m=100.0,
        channel_hz=868100000.0,
        spreading_factor=12,
        tx_power_dbm=14.0,
        rssi_dbm=None,
        snr_db=None,
        status=PacketStatus.DUTY_CYCLE_BLOCKED,
    )
    with pytest.raises(PacketConservationError, match="gateway_id=-1"):
        checker.verify((bad_dc_gw,), (_node(0, 1),))

    bad_phy_null = PacketRecord(
        timestamp_s=10.0,
        packet_id=0,
        node_id=0,
        gateway_id=0,
        distance_m=100.0,
        channel_hz=868100000.0,
        spreading_factor=7,
        tx_power_dbm=14.0,
        rssi_dbm=None,
        snr_db=1.0,
        status=PacketStatus.SUCCESS,
    )
    with pytest.raises(PacketConservationError, match="non-null rssi_dbm"):
        checker.verify((bad_phy_null,), (_node(0, 1),))

    # Duplicate packet_id across blocked and PHY
    with pytest.raises(PacketConservationError):
        checker.verify(
            (_dc_pkt(0, node_id=0), _phy_pkt(0, node_id=0, gateway_id=0)),
            (_node(0, 2),),
        )

    # Empty nodes
    with pytest.raises(PacketConservationError):
        checker.verify((), ())

    # Unknown node reference
    with pytest.raises(PacketConservationError):
        checker.verify((_phy_pkt(0, node_id=99),), (_node(0, 0),))
