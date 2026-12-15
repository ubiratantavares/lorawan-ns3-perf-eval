"""Calibration auditor for CA-003, ADR convergence, and ADR-003 checks (RNF-007)."""

from dataclasses import dataclass

from src.core.domain.entities import PacketRecord, SimulationRun
from src.core.domain.enums import PacketStatus, SfStrategy
from src.core.domain.exceptions import CalibrationError
from src.core.domain.value_objects import require_float
from src.core.services.lora_toa import LoraToaCalculator
from src.core.services.warmup_filter import SteadyStateRun, WarmupFilter


@dataclass(frozen=True, slots=True)
class CalibrationReport:
    """Steady-state diagnostic summary for calibration and degenerate runs."""

    scenario_id: str
    sf_strategy: SfStrategy
    n_devices: int
    warmup_seconds: float
    effective_duration_s: float
    pdr_end_to_end: float
    pdr_phy: float
    mean_analytic_delay_s: float
    max_inter_tx_jitter_s: float
    nodes_sf_changed_count: int
    nodes_sf_changed_fraction: float
    mean_sf_final: float
    steady_sf_drift: float


class CalibrationAuditor:
    """Pure service auditing degenerate invariants (CA-003) and ADR convergence."""

    def __init__(self, warmup_filter: WarmupFilter | None = None) -> None:
        self._warmup_filter = warmup_filter or WarmupFilter()

    def evaluate_run(self, run: SimulationRun) -> CalibrationReport:
        """Compute steady-state PDR, ToA delay, inter-TX jitter, and SF convergence."""
        steady = self._warmup_filter.apply(run)
        payload_bytes = run.scenario.traffic.payload_bytes
        app_period_s = run.scenario.traffic.app_period_s

        mean_delay_s = self._compute_mean_analytic_delay_s(
            steady.steady_packets,
            payload_bytes=payload_bytes,
        )
        max_jitter_s = self._compute_max_inter_tx_jitter_s(
            steady.steady_packets,
            app_period_s=app_period_s,
        )
        sf_changed_count = sum(1 for n in run.nodes if n.sf_final != n.sf_initial)
        node_count = len(run.nodes)
        sf_changed_fraction = sf_changed_count / node_count if node_count > 0 else 0.0
        mean_sf_final = (
            sum(n.sf_final for n in run.nodes) / node_count if node_count > 0 else 0.0
        )
        steady_drift = self._compute_steady_sf_drift(steady)

        return CalibrationReport(
            scenario_id=run.scenario.scenario_id,
            sf_strategy=run.scenario.lora_settings.sf_strategy,
            n_devices=run.scenario.topology.n_devices,
            warmup_seconds=run.scenario.warmup_seconds,
            effective_duration_s=steady.effective_duration_s,
            pdr_end_to_end=steady.pdr_end_to_end,
            pdr_phy=steady.pdr_phy,
            mean_analytic_delay_s=mean_delay_s,
            max_inter_tx_jitter_s=max_jitter_s,
            nodes_sf_changed_count=sf_changed_count,
            nodes_sf_changed_fraction=sf_changed_fraction,
            mean_sf_final=mean_sf_final,
            steady_sf_drift=steady_drift,
        )

    def assert_d_single_ca003(
        self,
        run: SimulationRun,
        *,
        tolerance_s: float = 0.001,
    ) -> CalibrationReport:
        """Enforce CA-003 degenerate D-SINGLE physical and statistical invariants."""
        tol = require_float(tolerance_s, "tolerance_s", exclusive_minimum=0.0)
        if run.scenario.topology.n_devices != 1 or len(run.nodes) != 1:
            raise CalibrationError(
                f"CA-003 requires single-node D-SINGLE scenario (n_devices=1), got "
                f"n_devices={run.scenario.topology.n_devices}, nodes={len(run.nodes)}"
            )

        steady = self._warmup_filter.apply(run)
        report = self.evaluate_run(run)

        if steady.steady_transmitted_count == 0:
            raise CalibrationError(
                f"CA-003 failed for {run.scenario.scenario_id!r}: "
                f"zero steady-state transmissions"
            )
        if report.pdr_end_to_end < 0.99:
            raise CalibrationError(
                f"CA-003 failed for {run.scenario.scenario_id!r}: "
                f"pdr_end_to_end={report.pdr_end_to_end:.4f} < 0.99"
            )
        if steady.steady_dc_blocked_count != 0:
            raise CalibrationError(
                f"CA-003 failed for {run.scenario.scenario_id!r}: "
                f"steady_dc_blocked_count={steady.steady_dc_blocked_count} != 0"
            )
        if any(p.status == PacketStatus.COLLISION for p in steady.steady_packets):
            raise CalibrationError(
                f"CA-003 failed for {run.scenario.scenario_id!r}: "
                f"unexpected COLLISION in single-device scenario"
            )
        if report.max_inter_tx_jitter_s >= tol:
            raise CalibrationError(
                f"CA-003 failed for {run.scenario.scenario_id!r}: "
                f"MAC postponement jitter {report.max_inter_tx_jitter_s:.6f}s >= "
                f"{tol:.6f}s"
            )

        expected_toa_s = LoraToaCalculator.time_on_air_s(
            spreading_factor=run.nodes[0].sf_final,
            app_payload_bytes=run.scenario.traffic.payload_bytes,
        )
        if abs(report.mean_analytic_delay_s - expected_toa_s) >= tol:
            raise CalibrationError(
                f"CA-003 failed for {run.scenario.scenario_id!r}: "
                f"|mean_delay ({report.mean_analytic_delay_s:.6f}s) - "
                f"ToA ({expected_toa_s:.6f}s)| >= {tol:.6f}s"
            )

        return report

    @staticmethod
    def _compute_mean_analytic_delay_s(
        steady_packets: tuple[PacketRecord, ...],
        *,
        payload_bytes: int,
    ) -> float:
        delivered_by_id: dict[int, tuple[int, float]] = {}
        for pkt in steady_packets:
            if pkt.status != PacketStatus.SUCCESS:
                continue
            existing = delivered_by_id.get(pkt.packet_id)
            if existing is None or pkt.distance_m < existing[1]:
                delivered_by_id[pkt.packet_id] = (pkt.spreading_factor, pkt.distance_m)
        if not delivered_by_id:
            return 0.0
        total_delay = sum(
            LoraToaCalculator.expected_uplink_delay_s(
                spreading_factor=sf,
                app_payload_bytes=payload_bytes,
                distance_m=dist_m,
            )
            for sf, dist_m in delivered_by_id.values()
        )
        return total_delay / len(delivered_by_id)

    @staticmethod
    def _compute_max_inter_tx_jitter_s(
        steady_packets: tuple[PacketRecord, ...],
        *,
        app_period_s: float,
    ) -> float:
        tx_by_node: dict[int, dict[int, float]] = {}
        for pkt in steady_packets:
            if pkt.status == PacketStatus.DUTY_CYCLE_BLOCKED:
                continue
            node_txs = tx_by_node.setdefault(pkt.node_id, {})
            node_txs.setdefault(pkt.packet_id, pkt.timestamp_s)

        max_jitter = 0.0
        for pkt_times in tx_by_node.values():
            ordered_ts = sorted(pkt_times.values())
            for idx in range(len(ordered_ts) - 1):
                delta = ordered_ts[idx + 1] - ordered_ts[idx]
                jitter = abs(delta - app_period_s)
                if jitter > max_jitter:
                    max_jitter = jitter
        return max_jitter

    @staticmethod
    def _compute_steady_sf_drift(steady: SteadyStateRun) -> float:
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
