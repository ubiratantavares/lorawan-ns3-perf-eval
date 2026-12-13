"""Pure packet conservation verification service enforcing CA-004 (RF-004, RNF-007)."""

from collections.abc import Sequence

from src.core.domain.entities import NodeRecord, PacketRecord
from src.core.domain.enums import PacketStatus
from src.core.domain.exceptions import PacketConservationError


class PacketConservationChecker:
    """Verifies CA-004 per-node and per-gateway packet conservation equations."""

    def verify(
        self,
        packets: Sequence[PacketRecord],
        nodes: Sequence[NodeRecord],
        *,
        expected_gateways: int | None = None,
    ) -> None:
        """Audit packet conservation equations and DUTY_CYCLE_BLOCKED semantics."""
        if expected_gateways is not None and (
            isinstance(expected_gateways, bool) or expected_gateways < 1
        ):
            raise PacketConservationError(
                f"expected_gateways must be >= 1, got {expected_gateways!r}"
            )
        if len(nodes) == 0:
            raise PacketConservationError("nodes collection must not be empty")

        generated_by_node: dict[int, int] = {}
        for node in nodes:
            if node.node_id in generated_by_node:
                raise PacketConservationError(
                    f"Duplicate node_id in nodes.csv: {node.node_id}"
                )
            generated_by_node[node.node_id] = node.packets_generated

        tx_ids_by_node: dict[int, set[int]] = {nid: set() for nid in generated_by_node}
        dc_ids_by_node: dict[int, set[int]] = {nid: set() for nid in generated_by_node}
        all_tx_ids: set[int] = set()
        all_dc_ids: set[int] = set()
        owner_by_packet_id: dict[int, int] = {}
        gw_phy_ids: dict[int, set[int]] = {}

        for pkt in packets:
            if pkt.node_id not in generated_by_node:
                raise PacketConservationError(
                    f"Packet {pkt.packet_id} references unknown node_id {pkt.node_id}"
                )
            existing_owner = owner_by_packet_id.get(pkt.packet_id)
            if existing_owner is None:
                owner_by_packet_id[pkt.packet_id] = pkt.node_id
            elif existing_owner != pkt.node_id:
                raise PacketConservationError(
                    f"Packet {pkt.packet_id} mapped to multiple nodes: "
                    f"{existing_owner} vs {pkt.node_id}"
                )

            if pkt.status == PacketStatus.DUTY_CYCLE_BLOCKED:
                self._record_blocked_packet(
                    pkt=pkt,
                    all_dc_ids=all_dc_ids,
                    all_tx_ids=all_tx_ids,
                    dc_ids_by_node=dc_ids_by_node,
                )
            else:
                self._record_phy_packet(
                    pkt=pkt,
                    expected_gateways=expected_gateways,
                    all_dc_ids=all_dc_ids,
                    all_tx_ids=all_tx_ids,
                    tx_ids_by_node=tx_ids_by_node,
                    gw_phy_ids=gw_phy_ids,
                )

        for node_id, expected_gen in generated_by_node.items():
            observed = len(tx_ids_by_node[node_id]) + len(dc_ids_by_node[node_id])
            if expected_gen != observed:
                raise PacketConservationError(
                    f"CA-004 Eq.1 violated at node {node_id}: "
                    f"packets_generated={expected_gen}, "
                    f"transmitted={len(tx_ids_by_node[node_id])}, "
                    f"duty_cycle_blocked={len(dc_ids_by_node[node_id])}"
                )

        total_tx = len(all_tx_ids)
        gateways_to_check = set(gw_phy_ids.keys())
        if expected_gateways is not None and total_tx > 0:
            gateways_to_check.update(range(expected_gateways))

        for gw_id in sorted(gateways_to_check):
            observed_ids = gw_phy_ids.get(gw_id, set())
            if len(observed_ids) != total_tx or observed_ids != all_tx_ids:
                raise PacketConservationError(
                    f"CA-004 Eq.2 violated at gateway {gw_id}: "
                    f"expected {total_tx} PHY outcomes, got {len(observed_ids)}"
                )

    @staticmethod
    def _record_blocked_packet(
        *,
        pkt: PacketRecord,
        all_dc_ids: set[int],
        all_tx_ids: set[int],
        dc_ids_by_node: dict[int, set[int]],
    ) -> None:
        if pkt.gateway_id != -1 or pkt.rssi_dbm is not None or pkt.snr_db is not None:
            raise PacketConservationError(
                f"DUTY_CYCLE_BLOCKED packet {pkt.packet_id} must have gateway_id=-1 "
                f"and null rssi_dbm/snr_db"
            )
        if pkt.packet_id in all_dc_ids:
            raise PacketConservationError(
                f"Duplicate DUTY_CYCLE_BLOCKED row for packet_id {pkt.packet_id}"
            )
        if pkt.packet_id in all_tx_ids:
            raise PacketConservationError(
                f"Packet {pkt.packet_id} cannot be both TX and DUTY_CYCLE_BLOCKED"
            )
        all_dc_ids.add(pkt.packet_id)
        dc_ids_by_node[pkt.node_id].add(pkt.packet_id)

    @staticmethod
    def _record_phy_packet(
        *,
        pkt: PacketRecord,
        expected_gateways: int | None,
        all_dc_ids: set[int],
        all_tx_ids: set[int],
        tx_ids_by_node: dict[int, set[int]],
        gw_phy_ids: dict[int, set[int]],
    ) -> None:
        if pkt.gateway_id < 0 or pkt.rssi_dbm is None or pkt.snr_db is None:
            raise PacketConservationError(
                f"PHY outcome packet {pkt.packet_id} ({pkt.status}) must have "
                f"gateway_id >= 0 and non-null rssi_dbm/snr_db"
            )
        if expected_gateways is not None and pkt.gateway_id >= expected_gateways:
            raise PacketConservationError(
                f"Packet {pkt.packet_id} references gateway_id {pkt.gateway_id} "
                f">= expected_gateways ({expected_gateways})"
            )
        if pkt.packet_id in all_dc_ids:
            raise PacketConservationError(
                f"Packet {pkt.packet_id} cannot be both DUTY_CYCLE_BLOCKED and TX"
            )
        gw_set = gw_phy_ids.setdefault(pkt.gateway_id, set())
        if pkt.packet_id in gw_set:
            raise PacketConservationError(
                f"Duplicate PHY outcome for packet {pkt.packet_id} "
                f"at gateway {pkt.gateway_id}"
            )
        gw_set.add(pkt.packet_id)
        all_tx_ids.add(pkt.packet_id)
        tx_ids_by_node[pkt.node_id].add(pkt.packet_id)
