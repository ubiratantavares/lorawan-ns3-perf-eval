"""Pure LPT (Longest Processing Time) workload ordering service (RNF-002, RNF-007)."""

import math
from collections.abc import Sequence

from src.core.domain.entities import ScenarioSpec
from src.core.domain.enums import SfStrategy

_STRATEGY_WEIGHTS: dict[SfStrategy, float] = {
    SfStrategy.FIXED_SF12: 1.35,
    SfStrategy.ADR: 1.30,
    SfStrategy.RANDOM: 1.15,
    SfStrategy.DISTANCE: 1.00,
}


def estimate_scenario_cost(scenario: ScenarioSpec) -> float:
    """Estimate relative DES computational work units for a CT-001 ScenarioSpec.

    In lorawan 0.3.7, LoraChannel::Send broadcasts every transmission across all
    registered PHYs (n_devices + n_gateways) while sub-band duty cycle throttles
    high-rate traffic, causing wall-clock cost to scale super-linearly (~O(N^2))
    with node density and sub-linearly (~sqrt) with offered generation rate.
    """
    n_phys = float(scenario.topology.n_devices + scenario.topology.n_gateways)
    rate_factor = math.sqrt(scenario.duration_seconds / scenario.traffic.app_period_s)
    est_work = (n_phys**2) * rate_factor
    weight = _STRATEGY_WEIGHTS[scenario.lora_settings.sf_strategy]
    if not scenario.lora_settings.duty_cycle_enabled:
        weight *= 1.15
    if scenario.lora_settings.realistic_channel:
        weight *= 1.05
    if scenario.topology.radius_m > 2000.0:
        weight *= 1.05
    return est_work * weight


def build_lpt_dispatch_indices(
    scenarios: Sequence[ScenarioSpec],
) -> tuple[int, ...]:
    """Return 0-based indices ordered by descending estimated cost (Graham LPT).

    Dispatching heavy scenarios (e.g., N=2000, T_app=60s) first prevents tail
    stragglers on heterogeneous hybrid CPUs (P-cores + E-cores) while allowing the
    orchestrator to reassemble results in their deterministic input order.
    """
    return tuple(
        sorted(
            range(len(scenarios)),
            key=lambda idx: (-estimate_scenario_cost(scenarios[idx]), idx),
        )
    )
