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
