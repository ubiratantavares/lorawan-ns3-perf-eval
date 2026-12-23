"""Transient warm-up discarding filter for steady-state projection (CA-006, RNF-007)."""

import math
from dataclasses import dataclass

from src.core.domain.entities import (
    NodeRecord,
    PacketRecord,
    ScenarioSpec,
    SimulationRun,
)
from src.core.domain.enums import PacketStatus
from src.core.domain.exceptions import ScenarioValidationError


@dataclass(frozen=True, slots=True)
class SteadyStateRun:
    """Steady-state projection of a SimulationRun over [T_warmup, T_sim] (CA-006)."""

    scenario: ScenarioSpec
    effective_duration_s: float
    steady_packets: tuple[PacketRecord, ...]
    nodes: tuple[NodeRecord, ...]
    transient_discarded_count: int
    steady_generated_count: int
    steady_transmitted_count: int
    steady_delivered_count: int
    steady_dc_blocked_count: int
    total_steady_energy_j: float

    @property
    def pdr_end_to_end(self) -> float:
        """End-to-end PDR = P_succ / P_gen over steady-state window (ADR-003 §3)."""
        if self.steady_generated_count == 0:
            return 0.0
        return self.steady_delivered_count / self.steady_generated_count

    @property
    def pdr_phy(self) -> float:
        """PHY delivery ratio = P_succ / P_tx over steady-state window (ADR-003 §3)."""
        if self.steady_transmitted_count == 0:
            return 0.0
        return self.steady_delivered_count / self.steady_transmitted_count


class WarmupFilter:
    """Pure service discarding transient cold-start records (CA-006, Jain ch. 24)."""

    def apply(self, run: SimulationRun) -> SteadyStateRun:
        """Filter packets with timestamp_s < warmup_seconds and deduplicate counts."""
        warmup_s = run.scenario.warmup_seconds
        effective_duration_s = run.scenario.duration_seconds - warmup_s
        if effective_duration_s <= 0.0 or not math.isfinite(effective_duration_s):
            raise ScenarioValidationError(
                f"CA-001/CA-006 violated: non-positive effective_duration_s "
                f"({effective_duration_s})"
            )

        total_steady_energy_j = 0.0
        for node in run.nodes:
            if not math.isfinite(node.energy_j) or node.energy_j < 0.0:
                raise ScenarioValidationError(
                    f"CA-006 violated: invalid steady-state energy_j={node.energy_j} "
                    f"for node_id={node.node_id}"
                )
            total_steady_energy_j += node.energy_j

        transient_ids: set[int] = set()
        transmitted_ids: set[int] = set()
        delivered_ids: set[int] = set()
        dc_blocked_ids: set[int] = set()
        steady_records: list[PacketRecord] = []

        for pkt in run.packets:
            if pkt.timestamp_s < warmup_s:
                transient_ids.add(pkt.packet_id)
                continue
            steady_records.append(pkt)
            if pkt.status == PacketStatus.DUTY_CYCLE_BLOCKED:
                dc_blocked_ids.add(pkt.packet_id)
            else:
                transmitted_ids.add(pkt.packet_id)
                if pkt.status == PacketStatus.SUCCESS:
                    delivered_ids.add(pkt.packet_id)

        overlap = dc_blocked_ids & transmitted_ids
        if overlap:
            raise ScenarioValidationError(
                f"CA-004/CA-006 violated: packet_id(s) {sorted(overlap)} recorded as "
                f"both DUTY_CYCLE_BLOCKED and PHY-transmitted"
            )

        steady_tx = len(transmitted_ids)
        steady_dc = len(dc_blocked_ids)
        return SteadyStateRun(
            scenario=run.scenario,
            effective_duration_s=effective_duration_s,
            steady_packets=tuple(steady_records),
            nodes=run.nodes,
            transient_discarded_count=len(transient_ids),
            steady_generated_count=steady_tx + steady_dc,
            steady_transmitted_count=steady_tx,
            steady_delivered_count=len(delivered_ids),
            steady_dc_blocked_count=steady_dc,
            total_steady_energy_j=total_steady_energy_j,
        )


def compute_steady_sf_drift(steady: SteadyStateRun) -> float:
    """Return |mean SF (2nd half) - mean SF (1st half)| over the steady window.

    The window [T_warmup, T_sim] is split at its midpoint; packets are unique by
    packet_id (DUTY_CYCLE_BLOCKED included). Returns 0.0 if a half is empty.
    Diagnostic indicator of residual ADR adaptation (sprint05.md, ADR-003).
    """
    midpoint_s = steady.scenario.warmup_seconds + 0.5 * steady.effective_duration_s
    unique_packets: dict[int, tuple[float, int]] = {}
    for pkt in steady.steady_packets:
        unique_packets.setdefault(
            pkt.packet_id,
            (pkt.timestamp_s, pkt.spreading_factor),
        )
    first_half = [sf for ts, sf in unique_packets.values() if ts < midpoint_s]
    second_half = [sf for ts, sf in unique_packets.values() if ts >= midpoint_s]
    if not first_half or not second_half:
        return 0.0
    mean_first = sum(first_half) / len(first_half)
    mean_second = sum(second_half) / len(second_half)
    return abs(mean_second - mean_first)
