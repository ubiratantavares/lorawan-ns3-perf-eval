"""Steady-state HB/LB/JFI metric aggregation per run (RF-009, DOM-04, RNF-007)."""

import re
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass

from src.core.domain.entities import PacketRecord, SimulationRun
from src.core.domain.enums import PacketStatus
from src.core.domain.exceptions import StatisticalAnalysisError
from src.core.services.lora_toa import SPEED_OF_LIGHT_M_S, LoraToaCalculator
from src.core.services.warmup_filter import WarmupFilter, compute_steady_sf_drift

CANONICAL_POINT_METRICS: tuple[tuple[str, str], ...] = (
    ("pdr_end_to_end", "HB"),
    ("pdr_phy", "HB"),
    ("goodput_bps", "HB"),
    ("mean_e2e_delay_ms", "LB"),
    ("mean_phy_delay_ms", "LB"),
    ("energy_per_delivered_packet_j", "LB"),
    ("collision_rate_phy", "LB"),
    ("dc_block_rate", "LB"),
    ("jfi_global", "FAIRNESS"),
    ("jfi_phy_global", "FAIRNESS"),
    ("nodes_sf_changed_fraction", "DIAGNOSTIC"),
    ("mean_sf_final", "DIAGNOSTIC"),
)

RING_IDS: tuple[str, ...] = ("inner", "middle", "outer")
SPREADING_FACTORS: tuple[int, ...] = (7, 8, 9, 10, 11, 12)
_BLOCK_PREFIXES: tuple[tuple[str, str], ...] = (
    ("fact_", "factors"),
    ("edc_", "E-DC"),
    ("er_", "E-R"),
    ("d_", "degenerate"),
)
_RUN_SUFFIX_RE = re.compile(r"_r\d+$")
_DC_FRACTION = 0.01


@dataclass(frozen=True, slots=True)
class DistanceRingMetrics:
    """Per-ring (concentric 3D distance) fairness and delivery metrics."""

    ring_id: str
    lower_bound_m: float
    upper_bound_m: float
    node_count: int
    active_node_count: int
    mean_pdr_e2e: float
    mean_pdr_phy: float
    jfi_pdr_e2e: float
    mean_energy_j: float


@dataclass(frozen=True, slots=True)
class SpreadingFactorMetrics:
    """Per-SF decomposition of steady-state traffic outcomes."""

    spreading_factor: int
    tx_count: int
    success_count: int
    collision_count: int
    dc_blocked_count: int
    final_node_count: int
    tx_share: float
    collision_rate_sf: float
    collision_share: float
    final_node_share: float


@dataclass(frozen=True, slots=True)
class RunMetricsReport:
    """Steady-state metric report of one simulation run (~1.5 KiB)."""

    scenario_id: str
    point_id: str
    block: str
    rng_seed: int
    rng_run: int
    n_devices: int
    radius_m: float
    sf_strategy: str
    app_period_s: float
    payload_bytes: int
    duty_cycle_enabled: bool
    warmup_seconds: float
    effective_duration_s: float
    steady_generated_count: int
    steady_transmitted_count: int
    steady_delivered_count: int
    steady_collision_count: int
    steady_under_sensitivity_count: int
    steady_no_more_receivers_count: int
    steady_gw_tx_busy_count: int
    steady_dc_blocked_count: int
    pdr_end_to_end: float
    pdr_phy: float
    goodput_bps: float
    mean_e2e_delay_ms: float
    mean_phy_delay_ms: float
    total_steady_energy_j: float
    energy_per_delivered_packet_j: float | None
    collision_rate_phy: float
    dc_block_rate: float
    jfi_global: float
    jfi_phy_global: float
    nodes_sf_changed_fraction: float
    mean_sf_final: float
    steady_sf_drift: float
    distance_rings: tuple[DistanceRingMetrics, ...]
    sf_metrics: tuple[SpreadingFactorMetrics, ...]


def compute_jains_fairness_index(values: Sequence[float]) -> float:
    """Jain's index (sum x)^2 / (m sum x^2); 0.0 if m == 0 or sum x^2 == 0."""
    if not values:
        return 0.0
    total = 0.0
    squares = 0.0
    for x in values:
        total += x
        squares += x * x
    if squares == 0.0:
        return 0.0
    return (total * total) / (len(values) * squares)


def derive_point_id(scenario_id: str) -> str:
    """Strip the replication suffix `_r\\d+` from a scenario_id."""
    return _RUN_SUFFIX_RE.sub("", scenario_id)


def infer_block(scenario_id: str) -> str:
    """Infer the campaign block from the CampaignExpander scenario_id prefix."""
    for prefix, block in _BLOCK_PREFIXES:
        if scenario_id.startswith(prefix):
            return block
    raise StatisticalAnalysisError(
        f"Cannot infer campaign block from scenario_id {scenario_id!r}"
    )


def _safe_div(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator > 0 else 0.0


def _mean(values: Sequence[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _group_by_packet(
    packets: Sequence[PacketRecord],
) -> dict[int, list[PacketRecord]]:
    groups: dict[int, list[PacketRecord]] = defaultdict(list)
    for pkt in packets:
        groups[pkt.packet_id].append(pkt)
    return groups


def _ring_of(distance_m: float, radius_m: float) -> str:
    if distance_m <= radius_m / 3.0:
        return "inner"
    if distance_m <= 2.0 * radius_m / 3.0:
        return "middle"
    return "outer"


class MetricsCalculator:
    """Pure aggregation of SteadyStateRun into RunMetricsReport (DOM-04)."""

    def compute(
        self,
        run: SimulationRun,
        *,
        block: str | None = None,
    ) -> RunMetricsReport:
        steady = WarmupFilter().apply(run)
        spec = run.scenario
        payload = spec.traffic.payload_bytes
        t_eff = steady.effective_duration_s
        warmup_s = spec.warmup_seconds
        dc_enabled = spec.lora_settings.duty_cycle_enabled
        n_nodes = len(run.nodes)

        # --- Steady-state outcome partition per packet_id (RF-004, CA-004) ---
        steady_groups = _group_by_packet(steady.steady_packets)
        collision = under = nomore = busy = 0
        node_gen: dict[int, int] = defaultdict(int)
        node_tx: dict[int, int] = defaultdict(int)
        node_succ: dict[int, int] = defaultdict(int)
        sf_tx: dict[int, int] = defaultdict(int)
        sf_succ: dict[int, int] = defaultdict(int)
        sf_coll: dict[int, int] = defaultdict(int)
        sf_dc: dict[int, int] = defaultdict(int)
        delivered_min_dist: dict[int, float] = {}

        for pid, records in steady_groups.items():
            head = records[0]
            node_gen[head.node_id] += 1
            if any(r.status == PacketStatus.DUTY_CYCLE_BLOCKED for r in records):
                sf_dc[head.spreading_factor] += 1
                continue
            node_tx[head.node_id] += 1
            sf_tx[head.spreading_factor] += 1
            successes = [r for r in records if r.status == PacketStatus.SUCCESS]
            if successes:
                node_succ[head.node_id] += 1
                sf_succ[head.spreading_factor] += 1
                delivered_min_dist[pid] = min(r.distance_m for r in successes)
                continue
            outcome = min(records, key=lambda r: (r.distance_m, r.gateway_id)).status
            if outcome == PacketStatus.COLLISION:
                collision += 1
                sf_coll[head.spreading_factor] += 1
            elif outcome == PacketStatus.UNDER_SENSITIVITY:
                under += 1
            elif outcome == PacketStatus.NO_MORE_RECEIVERS:
                nomore += 1
            elif outcome == PacketStatus.GW_TX_BUSY:
                busy += 1

        p_gen = steady.steady_generated_count
        p_tx = steady.steady_transmitted_count
        p_succ = steady.steady_delivered_count
        p_dc = steady.steady_dc_blocked_count

        # --- Delay (MAC wait reconstruction + physical delay) ---
        mean_e2e_ms, mean_phy_ms = self._delays(
            run, delivered_min_dist, warmup_s, dc_enabled, payload
        )

        energy_per_pkt = steady.total_steady_energy_j / p_succ if p_succ else None

        # --- Fairness ---
        x_e2e = {n: node_succ[n] / g for n, g in node_gen.items() if g > 0}
        x_phy = {n: node_succ[n] / t for n, t in node_tx.items() if t > 0}

        rings = self._rings(run, x_e2e, x_phy)
        sf_final_count: dict[int, int] = defaultdict(int)
        for node in run.nodes:
            sf_final_count[node.sf_final] += 1
        sf_metrics = tuple(
            SpreadingFactorMetrics(
                spreading_factor=sf,
                tx_count=sf_tx[sf],
                success_count=sf_succ[sf],
                collision_count=sf_coll[sf],
                dc_blocked_count=sf_dc[sf],
                final_node_count=sf_final_count[sf],
                tx_share=_safe_div(sf_tx[sf], p_tx),
                collision_rate_sf=_safe_div(sf_coll[sf], sf_tx[sf]),
                collision_share=_safe_div(sf_coll[sf], collision),
                final_node_share=_safe_div(sf_final_count[sf], n_nodes),
            )
            for sf in SPREADING_FACTORS
        )

        changed = sum(1 for n in run.nodes if n.sf_initial != n.sf_final)
        scenario_id = spec.scenario_id
        return RunMetricsReport(
            scenario_id=scenario_id,
            point_id=derive_point_id(scenario_id),
            block=block if block is not None else infer_block(scenario_id),
            rng_seed=spec.stochastic.rng_seed,
            rng_run=spec.stochastic.rng_run,
            n_devices=spec.topology.n_devices,
            radius_m=spec.topology.radius_m,
            sf_strategy=str(spec.lora_settings.sf_strategy.value),
            app_period_s=spec.traffic.app_period_s,
            payload_bytes=payload,
            duty_cycle_enabled=dc_enabled,
            warmup_seconds=warmup_s,
            effective_duration_s=t_eff,
            steady_generated_count=p_gen,
            steady_transmitted_count=p_tx,
            steady_delivered_count=p_succ,
            steady_collision_count=collision,
            steady_under_sensitivity_count=under,
            steady_no_more_receivers_count=nomore,
            steady_gw_tx_busy_count=busy,
            steady_dc_blocked_count=p_dc,
            pdr_end_to_end=steady.pdr_end_to_end,
            pdr_phy=steady.pdr_phy,
            goodput_bps=8.0 * payload * p_succ / t_eff,
            mean_e2e_delay_ms=mean_e2e_ms,
            mean_phy_delay_ms=mean_phy_ms,
            total_steady_energy_j=steady.total_steady_energy_j,
            energy_per_delivered_packet_j=energy_per_pkt,
            collision_rate_phy=_safe_div(collision, p_tx),
            dc_block_rate=_safe_div(p_dc, p_gen),
            jfi_global=compute_jains_fairness_index(list(x_e2e.values())),
            jfi_phy_global=compute_jains_fairness_index(list(x_phy.values())),
            nodes_sf_changed_fraction=_safe_div(changed, n_nodes),
            mean_sf_final=_mean([float(n.sf_final) for n in run.nodes]),
            steady_sf_drift=compute_steady_sf_drift(steady),
            distance_rings=rings,
            sf_metrics=sf_metrics,
        )

    @staticmethod
    def _delays(
        run: SimulationRun,
        delivered_min_dist: dict[int, float],
        warmup_s: float,
        dc_enabled: bool,
        payload: int,
    ) -> tuple[float, float]:
        """Reconstruct sub-band g1 queueing per node from t = 0 (ADR-003 §3)."""
        if not delivered_min_dist:
            return 0.0, 0.0
        toa: dict[int, float] = {
            sf: LoraToaCalculator.time_on_air_s(sf, payload) for sf in SPREADING_FACTORS
        }
        per_node: dict[int, dict[int, PacketRecord]] = defaultdict(dict)
        blocked: set[int] = {
            p.packet_id
            for p in run.packets
            if p.status == PacketStatus.DUTY_CYCLE_BLOCKED
        }
        for pkt in run.packets:
            if pkt.packet_id in blocked:
                continue
            per_node[pkt.node_id].setdefault(pkt.packet_id, pkt)

        mac_sum = 0.0
        phy_sum = 0.0
        for packets in per_node.values():
            t_free = 0.0
            ordered = sorted(
                packets.values(), key=lambda p: (p.timestamp_s, p.packet_id)
            )
            for pkt in ordered:
                t_gen = pkt.timestamp_s
                t_tx = max(t_gen, t_free) if dc_enabled else t_gen
                toa_k = toa[pkt.spreading_factor]
                if dc_enabled:
                    t_free = t_tx + toa_k / _DC_FRACTION
                dist = delivered_min_dist.get(pkt.packet_id)
                if dist is not None and t_gen >= warmup_s:
                    mac_sum += t_tx - t_gen
                    phy_sum += toa_k + dist / SPEED_OF_LIGHT_M_S
        n = len(delivered_min_dist)
        return 1000.0 * (mac_sum + phy_sum) / n, 1000.0 * phy_sum / n

    @staticmethod
    def _rings(
        run: SimulationRun,
        x_e2e: dict[int, float],
        x_phy: dict[int, float],
    ) -> tuple[DistanceRingMetrics, ...]:
        radius = run.scenario.topology.radius_m
        bounds = {
            "inner": (0.0, radius / 3.0),
            "middle": (radius / 3.0, 2.0 * radius / 3.0),
            "outer": (2.0 * radius / 3.0, radius),
        }
        members: dict[str, list[int]] = {r: [] for r in RING_IDS}
        energy: dict[str, list[float]] = {r: [] for r in RING_IDS}
        for node in run.nodes:
            ring = _ring_of(node.distance_m, radius)
            members[ring].append(node.node_id)
            energy[ring].append(node.energy_j)
        out: list[DistanceRingMetrics] = []
        for ring in RING_IDS:
            e2e = [x_e2e[n] for n in members[ring] if n in x_e2e]
            phy = [x_phy[n] for n in members[ring] if n in x_phy]
            out.append(
                DistanceRingMetrics(
                    ring_id=ring,
                    lower_bound_m=bounds[ring][0],
                    upper_bound_m=bounds[ring][1],
                    node_count=len(members[ring]),
                    active_node_count=len(e2e),
                    mean_pdr_e2e=_mean(e2e),
                    mean_pdr_phy=_mean(phy),
                    jfi_pdr_e2e=compute_jains_fairness_index(e2e),
                    mean_energy_j=_mean(energy[ring]),
                )
            )
        return tuple(out)
