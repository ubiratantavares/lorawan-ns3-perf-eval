"""Unit tests for StatisticalEngine Part 1: Student-t CI (CA-007) and quantiles."""

import math
import random

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scipy import special as sp_special
from scipy import stats as sp_stats

from src.core.domain import StatisticalAnalysisError
from src.core.services.metrics_calculator import (
    DistanceRingMetrics,
    RunMetricsReport,
    SpreadingFactorMetrics,
)
from src.core.services.statistical_engine import (
    StatisticalEngine,
    f_distribution_survival,
    percentile_linear,
    regularized_incomplete_beta,
    student_t_critical,
    student_t_two_tailed_p_value,
)

_CA007_TOL = 1.0e-9


@pytest.mark.parametrize("df", [1, 2, 5, 10, 29, 60, 120])
@pytest.mark.parametrize("confidence", [0.90, 0.95, 0.99])
def test_ca007_confidence_interval_grid_against_scipy(
    df: int,
    confidence: float,
) -> None:
    """CA-007: Student-t CI matches scipy.stats.t.interval within < 1e-9."""
    n = df + 1
    rng = random.Random(10_000 + df * 100 + int(round(confidence * 100)))
    sample = [rng.gauss(0.72, 0.14) for _ in range(n)]

    engine = StatisticalEngine()
    ci = engine.confidence_interval(sample, confidence_level=confidence)

    arr = np.asarray(sample, dtype=np.float64)
    sp_mean = float(np.mean(arr))
    sp_sem = float(sp_stats.sem(arr))
    sp_lo, sp_hi = sp_stats.t.interval(confidence, df=df, loc=sp_mean, scale=sp_sem)
    sp_t = float(sp_stats.t.ppf(0.5 + 0.5 * confidence, df=df))

    assert ci.sample_size == n
    assert ci.confidence_level == confidence
    assert abs(ci.t_critical - sp_t) < 1.0e-12
    assert abs(ci.mean - sp_mean) < 1.0e-12
    assert abs(ci.lower - float(sp_lo)) < _CA007_TOL
    assert abs(ci.upper - float(sp_hi)) < _CA007_TOL


@settings(max_examples=120, deadline=None)
@given(
    sample=st.lists(
        st.floats(
            min_value=-1.0e4,
            max_value=1.0e4,
            allow_nan=False,
            allow_infinity=False,
        ),
        min_size=2,
        max_size=60,
    ),
    confidence=st.sampled_from([0.80, 0.90, 0.95, 0.98, 0.99]),
)
def test_ca007_confidence_interval_hypothesis_against_scipy(
    sample: list[float],
    confidence: float,
) -> None:
    """Property-based CA-007 validation against scipy.stats.t.interval."""
    ci = StatisticalEngine().confidence_interval(sample, confidence_level=confidence)
    assert ci.lower <= ci.mean <= ci.upper
    assert ci.variance >= 0.0
    assert ci.std_dev >= 0.0
    assert ci.half_width >= 0.0

    arr = np.asarray(sample, dtype=np.float64)
    sp_sem = float(sp_stats.sem(arr))
    if sp_sem == 0.0 or not math.isfinite(sp_sem):
        assert ci.half_width == 0.0
        assert ci.lower == ci.mean == ci.upper
        return

    sp_lo, sp_hi = sp_stats.t.interval(
        confidence,
        df=len(sample) - 1,
        loc=float(np.mean(arr)),
        scale=sp_sem,
    )
    assert abs(ci.lower - float(sp_lo)) < _CA007_TOL
    assert abs(ci.upper - float(sp_hi)) < _CA007_TOL


@pytest.mark.parametrize("constant", [0.0, 0.3, -42.125, 1.0])
def test_confidence_interval_zero_variance_degenerate(constant: float) -> None:
    """Zero-variance samples (e.g., E-DC dc_block_rate == 0.0) avoid NaN."""
    ci = StatisticalEngine().confidence_interval([constant] * 30)
    assert ci.sample_size == 30
    assert ci.mean == constant
    assert ci.variance == 0.0
    assert ci.std_dev == 0.0
    assert ci.half_width == 0.0
    assert ci.lower == constant
    assert ci.upper == constant
    assert math.isfinite(ci.t_critical) and ci.t_critical > 2.0


@pytest.mark.parametrize("n", [2, 15, 30])
def test_summarize_metric_quantiles_match_numpy(n: int) -> None:
    rng = random.Random(42 + n)
    sample = [rng.uniform(0.0, 100.0) for _ in range(n)]
    summary = StatisticalEngine().summarize_metric(sample, confidence_level=0.95)
    arr = np.asarray(sample, dtype=np.float64)

    assert summary.min_val == pytest.approx(float(np.min(arr)), abs=1e-12)
    assert summary.p10 == pytest.approx(
        float(np.percentile(arr, 10.0, method="linear")), abs=1e-12
    )
    assert summary.q1 == pytest.approx(
        float(np.percentile(arr, 25.0, method="linear")), abs=1e-12
    )
    assert summary.median == pytest.approx(
        float(np.percentile(arr, 50.0, method="linear")), abs=1e-12
    )
    assert summary.q3 == pytest.approx(
        float(np.percentile(arr, 75.0, method="linear")), abs=1e-12
    )
    assert summary.p90 == pytest.approx(
        float(np.percentile(arr, 90.0, method="linear")), abs=1e-12
    )
    assert summary.max_val == pytest.approx(float(np.max(arr)), abs=1e-12)
    assert summary.siqr == pytest.approx(0.5 * (summary.q3 - summary.q1), abs=1e-12)
    assert summary.to_dict()["median"] == summary.median


def test_special_functions_against_scipy_and_edge_cases() -> None:
    for x in (0.0, 0.05, 0.35, 0.5, 0.72, 0.99, 1.0):
        for a, b in ((0.5, 0.5), (1.0, 5.0), (14.5, 0.5), (435.0, 4.0)):
            val = regularized_incomplete_beta(x, a, b)
            ref = float(sp_special.betainc(a, b, x))
            assert abs(val - ref) < 1.0e-12

    assert student_t_two_tailed_p_value(0.0, 29) == 1.0
    assert student_t_two_tailed_p_value(math.inf, 29) == 0.0
    assert student_t_two_tailed_p_value(-math.inf, 29) == 0.0
    assert student_t_two_tailed_p_value(1.0e200, 29) == 0.0
    for t_val, df in ((0.5, 1), (2.04523, 29), (-4.2, 29), (12.0, 10)):
        ref_p = float(2.0 * sp_stats.t.sf(abs(t_val), df=df))
        assert abs(student_t_two_tailed_p_value(t_val, df) - ref_p) < 1.0e-12

    assert f_distribution_survival(0.0, 4, 870) == 1.0
    assert f_distribution_survival(-1.0, 4, 870) == 1.0
    assert f_distribution_survival(math.inf, 4, 870) == 0.0
    for f_val, d1, d2 in ((0.8, 2, 30), (3.5, 4, 870), (25.0, 8, 870)):
        ref_f = float(sp_stats.f.sf(f_val, d1, d2))
        assert abs(f_distribution_survival(f_val, d1, d2) - ref_f) < 1.0e-12

    assert percentile_linear([42.0], 50.0) == 42.0


def test_statistical_engine_precondition_errors() -> None:
    engine = StatisticalEngine()
    with pytest.raises(StatisticalAnalysisError):
        engine.confidence_interval([])
    with pytest.raises(StatisticalAnalysisError):
        engine.confidence_interval([1.0])
    with pytest.raises(StatisticalAnalysisError):
        engine.confidence_interval([1.0, math.nan])
    with pytest.raises(StatisticalAnalysisError):
        engine.confidence_interval([1.0, math.inf])
    with pytest.raises(StatisticalAnalysisError):
        engine.confidence_interval([1.0, 2.0], confidence_level=0.0)
    with pytest.raises(StatisticalAnalysisError):
        engine.confidence_interval([1.0, 2.0], confidence_level=1.0)
    with pytest.raises(StatisticalAnalysisError):
        student_t_critical(0, 0.95)
    with pytest.raises(StatisticalAnalysisError):
        student_t_two_tailed_p_value(math.nan, 29)
    with pytest.raises(StatisticalAnalysisError):
        f_distribution_survival(math.nan, 2, 10)
    with pytest.raises(StatisticalAnalysisError):
        regularized_incomplete_beta(-0.1, 1.0, 1.0)
    with pytest.raises(StatisticalAnalysisError):
        regularized_incomplete_beta(0.5, 0.0, 1.0)
    with pytest.raises(StatisticalAnalysisError):
        percentile_linear([], 50.0)
    with pytest.raises(StatisticalAnalysisError):
        percentile_linear([1.0, 2.0], 101.0)


def _make_report(
    *,
    block: str,
    n_devices: int,
    radius_m: float,
    sf_strategy: str,
    app_period_s: float,
    duty_cycle_enabled: bool,
    rng_run: int,
    pdr_end_to_end: float,
    goodput_bps: float = 100.0,
    collision_rate_phy: float = 0.1,
    dc_block_rate: float = 0.0,
    mean_e2e_delay_ms: float = 100.0,
    energy_per_delivered_packet_j: float | None = 0.5,
    jfi_global: float = 0.9,
) -> RunMetricsReport:
    prefix = {"factors": "fact", "E-DC": "edc", "E-R": "er"}[block]
    dc_tag = "" if duty_cycle_enabled else "_nodc"
    rad_tag = f"_rad{int(radius_m)}" if block == "E-R" else ""
    point_id = (
        f"{prefix}{rad_tag}_n{n_devices}_{sf_strategy.lower()}"
        f"_p{int(app_period_s)}{dc_tag}"
    )
    scenario_id = f"{point_id}_r{rng_run:02d}"
    rings = (
        DistanceRingMetrics(
            "inner",
            0.0,
            radius_m / 3.0,
            n_devices // 3,
            n_devices // 3,
            pdr_end_to_end,
            min(1.0, pdr_end_to_end + 0.02),
            jfi_global,
            1.0,
        ),
        DistanceRingMetrics(
            "middle",
            radius_m / 3.0,
            2.0 * radius_m / 3.0,
            n_devices // 3,
            n_devices // 3,
            pdr_end_to_end,
            min(1.0, pdr_end_to_end + 0.02),
            jfi_global,
            1.2,
        ),
        DistanceRingMetrics(
            "outer",
            2.0 * radius_m / 3.0,
            radius_m,
            n_devices - 2 * (n_devices // 3),
            n_devices - 2 * (n_devices // 3),
            pdr_end_to_end,
            min(1.0, pdr_end_to_end + 0.02),
            jfi_global,
            1.4,
        ),
    )
    sf_metrics = tuple(
        SpreadingFactorMetrics(
            spreading_factor=sf,
            tx_count=100 if sf == 7 else 0,
            success_count=80 if sf == 7 else 0,
            collision_count=10 if sf == 7 else 0,
            dc_blocked_count=0,
            final_node_count=n_devices if sf == 7 else 0,
            tx_share=1.0 if sf == 7 else 0.0,
            collision_rate_sf=collision_rate_phy if sf == 7 else 0.0,
            collision_share=1.0 if sf == 7 else 0.0,
            final_node_share=1.0 if sf == 7 else 0.0,
        )
        for sf in range(7, 13)
    )
    return RunMetricsReport(
        scenario_id=scenario_id,
        point_id=point_id,
        block=block,
        rng_seed=1,
        rng_run=rng_run,
        n_devices=n_devices,
        radius_m=radius_m,
        sf_strategy=sf_strategy,
        app_period_s=app_period_s,
        payload_bytes=20,
        duty_cycle_enabled=duty_cycle_enabled,
        warmup_seconds=3000.0,
        effective_duration_s=3600.0,
        steady_generated_count=100,
        steady_transmitted_count=100,
        steady_delivered_count=max(1, int(round(pdr_end_to_end * 100))),
        steady_collision_count=10,
        steady_under_sensitivity_count=0,
        steady_no_more_receivers_count=0,
        steady_gw_tx_busy_count=0,
        steady_dc_blocked_count=0,
        pdr_end_to_end=pdr_end_to_end,
        pdr_phy=min(1.0, pdr_end_to_end + 0.01),
        goodput_bps=goodput_bps,
        mean_e2e_delay_ms=mean_e2e_delay_ms,
        mean_phy_delay_ms=50.0,
        total_steady_energy_j=10.0,
        energy_per_delivered_packet_j=energy_per_delivered_packet_j,
        collision_rate_phy=collision_rate_phy,
        dc_block_rate=dc_block_rate,
        jfi_global=jfi_global,
        jfi_phy_global=jfi_global,
        nodes_sf_changed_fraction=0.5,
        mean_sf_final=8.0,
        steady_sf_drift=0.01,
        distance_rings=rings,
        sf_metrics=sf_metrics,
    )


def test_paired_t_test_matches_scipy_and_duality() -> None:
    rng = random.Random(2027)
    series_a = {r: 0.78 + rng.gauss(0.0, 0.03) for r in range(1, 31)}
    series_b = {r: 0.71 + rng.gauss(0.0, 0.03) for r in range(1, 31)}

    res = StatisticalEngine().paired_t_test(series_a, series_b, alpha=0.05)
    sp = sp_stats.ttest_rel(
        [series_a[r] for r in range(1, 31)],
        [series_b[r] for r in range(1, 31)],
    )

    assert res.n_pairs == 30
    assert res.degrees_of_freedom == 29
    assert abs(res.t_statistic - float(sp.statistic)) < _CA007_TOL
    assert abs(res.p_value - float(sp.pvalue)) < _CA007_TOL
    assert res.significant == (res.p_value < res.alpha)
    excludes_zero = (res.ci_diff.lower > 0.0) or (res.ci_diff.upper < 0.0)
    assert res.significant == excludes_zero
    assert res.relative_gain_pct == pytest.approx(
        100.0 * res.mean_diff / res.mean_b, abs=1e-12
    )


def test_paired_t_test_zero_variance_zero_baseline_and_errors() -> None:
    engine = StatisticalEngine()

    # Zero baseline (e.g., H3 dc_block_rate in E-DC == 0.0) -> relative_gain_pct None
    a_pos = {1: 0.10, 2: 0.12, 3: 0.11, 4: 0.13}
    b_zero = {1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0}
    res_zero_base = engine.paired_t_test(a_pos, b_zero, alpha=0.05)
    assert res_zero_base.relative_gain_pct is None
    assert res_zero_base.significant is True

    # Zero variance and zero diff
    eq = engine.paired_t_test({1: 0.5, 2: 0.5, 3: 0.5}, {1: 0.5, 2: 0.5, 3: 0.5})
    assert eq.t_statistic == 0.0 and eq.p_value == 1.0 and eq.significant is False

    # Zero variance and non-zero constant diff
    const_diff = engine.paired_t_test(
        {1: 1.0, 2: 2.0, 3: 3.0}, {1: 0.5, 2: 1.5, 3: 2.5}
    )
    assert math.isinf(const_diff.t_statistic) and const_diff.t_statistic > 0.0
    assert const_diff.p_value == 0.0 and const_diff.significant is True

    # Misaligned rng_run keys rejected
    with pytest.raises(StatisticalAnalysisError):
        engine.paired_t_test({1: 0.5, 2: 0.6}, {1: 0.5, 3: 0.6})
    with pytest.raises(StatisticalAnalysisError):
        engine.paired_t_test({1: 0.5}, {1: 0.4})


def test_three_way_anova_identities_and_scipy_f_pvalue() -> None:
    rng = random.Random(99)
    a_levels = (100, 500)
    b_levels = ("ADR", "DISTANCE", "RANDOM")
    c_levels = (60.0, 600.0)
    reps = 4

    runs = []
    for n_dev in a_levels:
        for strat in b_levels:
            for period in c_levels:
                base = (
                    0.9
                    - 0.0004 * n_dev
                    + (0.12 if strat == "ADR" else 0.05 if strat == "DISTANCE" else 0.0)
                    + (0.08 if period == 600.0 else 0.0)
                )
                for r in range(1, reps + 1):
                    runs.append(
                        _make_report(
                            block="factors",
                            n_devices=n_dev,
                            radius_m=2000.0,
                            sf_strategy=strat,
                            app_period_s=period,
                            duty_cycle_enabled=True,
                            rng_run=r,
                            pdr_end_to_end=base + rng.gauss(0.0, 0.015),
                        )
                    )

    table = StatisticalEngine().compute_three_way_anova(runs, "pdr_end_to_end")
    assert table.total_df == 2 * 3 * 2 * 4 - 1
    assert sum(c.df for c in table.components) == table.total_df
    assert sum(c.ss for c in table.components) == pytest.approx(
        table.total_ss, abs=1e-12
    )
    assert sum(c.eta_squared for c in table.components) == pytest.approx(1.0, abs=1e-12)

    df_err = [c for c in table.components if c.source == "Error"][0].df
    assert df_err == 2 * 3 * 2 * (4 - 1)
    for comp in table.components:
        if comp.source == "Error":
            assert comp.f_statistic is None and comp.p_value is None
        else:
            assert comp.f_statistic is not None and comp.p_value is not None
            ref_p = float(sp_stats.f.sf(comp.f_statistic, comp.df, df_err))
            assert abs(comp.p_value - ref_p) < _CA007_TOL

    # Serialized dict check
    payload = table.to_dict()
    assert payload["total_df"] == 47
    assert len(payload["components"]) == 8

    # Unbalanced design raises StatisticalAnalysisError
    with pytest.raises(StatisticalAnalysisError):
        StatisticalEngine().compute_three_way_anova(runs[:-1], "pdr_end_to_end")


def test_h1_log_linear_regression_exact_curve_and_marginal_drops() -> None:
    ns = (100, 250, 500, 1000, 2000)
    beta0, beta1 = 1.25, -0.11
    runs = []
    for n in ns:
        exact_pdr = beta0 + beta1 * math.log(float(n))
        for r in range(1, 4):
            runs.append(
                _make_report(
                    block="factors",
                    n_devices=n,
                    radius_m=2000.0,
                    sf_strategy="RANDOM",
                    app_period_s=60.0,
                    duty_cycle_enabled=True,
                    rng_run=r,
                    pdr_end_to_end=exact_pdr,
                )
            )

    res_map = StatisticalEngine().evaluate_h1_degradation(runs)
    assert "60" in res_map
    h1 = res_map["60"]
    assert h1.intercept_beta0 == pytest.approx(beta0, abs=1e-12)
    assert h1.slope_beta1 == pytest.approx(beta1, abs=1e-12)
    assert h1.r_squared_log == pytest.approx(1.0, abs=1e-12)
    assert h1.r_squared_log > h1.r_squared_linear
    assert h1.residual_std_error == pytest.approx(0.0, abs=1e-12)
    assert h1.replications_r_squared_log == pytest.approx(1.0, abs=1e-12)
    assert h1.n_replications_total == 15
    assert len(h1.points) == 5
    assert len(h1.marginal_drops) == 4
    assert all(d.delta_pdr < 0.0 for d in h1.marginal_drops)
    assert h1.to_dict()["slope_beta1"] == h1.slope_beta1


def test_analyze_runs_full_minimatrix_bundle() -> None:
    rng = random.Random(7)
    runs = []
    # factors: 2 N x 3 SF x 2 period x 3 reps = 36 runs (12 points)
    for n_dev in (100, 500):
        for strat in ("ADR", "DISTANCE", "RANDOM"):
            for period in (60.0, 600.0):
                for r in range(1, 4):
                    pdr = 0.9 - 0.0005 * n_dev + (0.05 if strat == "ADR" else 0.0)
                    runs.append(
                        _make_report(
                            block="factors",
                            n_devices=n_dev,
                            radius_m=2000.0,
                            sf_strategy=strat,
                            app_period_s=period,
                            duty_cycle_enabled=True,
                            rng_run=r,
                            pdr_end_to_end=pdr + rng.gauss(0.0, 0.01),
                            dc_block_rate=0.05 if period == 60.0 else 0.0,
                        )
                    )
    # E-DC: 2 N x 1 SF (ADR) x 1 period (60) x 3 reps = 6 runs (2 points)
    for n_dev in (100, 500):
        for r in range(1, 4):
            runs.append(
                _make_report(
                    block="E-DC",
                    n_devices=n_dev,
                    radius_m=2000.0,
                    sf_strategy="ADR",
                    app_period_s=60.0,
                    duty_cycle_enabled=False,
                    rng_run=r,
                    pdr_end_to_end=0.85 - 0.0004 * n_dev + rng.gauss(0.0, 0.01),
                    dc_block_rate=0.0,
                )
            )
    # E-R: 2 N x 2 SF (ADR, DISTANCE) x 1 period (600) x 3 reps = 12 runs (4 points)
    for n_dev in (100, 500):
        for strat in ("ADR", "DISTANCE"):
            for r in range(1, 4):
                runs.append(
                    _make_report(
                        block="E-R",
                        n_devices=n_dev,
                        radius_m=6000.0,
                        sf_strategy=strat,
                        app_period_s=600.0,
                        duty_cycle_enabled=True,
                        rng_run=r,
                        pdr_end_to_end=0.75 - 0.0003 * n_dev + rng.gauss(0.0, 0.01),
                    )
                )

    bundle = StatisticalEngine().analyze_runs(
        "mini",
        runs,
        expected_runs=len(runs),
        unique_git_commits=("a" * 40,),
        dirty_runs_count=0,
    )
    # 12 + 2 + 4 = 18 points
    assert bundle.found_runs == 54
    assert len(bundle.point_statistics) == 18 * 12
    assert len(bundle.stratified_jfi_statistics) == 18 * 3
    assert len(bundle.sf_distribution_statistics) == 18 * 6
    # H2: 4 pairs * 6 = 24; H2-DIST: (4 + 2) pairs * 6 = 36; H3: 2 pairs * 6 = 12 -> 72
    assert len(bundle.hypothesis_paired_tests) == 72
    assert set(bundle.three_way_anova.keys()) == {
        "pdr_end_to_end",
        "goodput_bps",
        "collision_rate_phy",
        "energy_per_delivered_packet_j",
        "jfi_global",
    }
    assert set(bundle.h1_regression.keys()) == {"60", "600"}
    assert "H1" in bundle.hypotheses_overview
    assert bundle.hypotheses_overview["H3"]["total_tests"] == 12
