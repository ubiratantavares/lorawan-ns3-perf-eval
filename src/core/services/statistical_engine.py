"""Pure-Python statistical inference engine (RF-009, DOM-04, CA-007, RNF-007).

Implements Student-t confidence intervals, order descriptors, paired t-tests
(H2, H2-DIST, H3), three-way balanced ANOVA with replications, H1 log-linear
regression, and full campaign statistical aggregation using only the Python
standard library (zero scipy/numpy/pandas imports in src/core).
"""

import math
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from src.core.domain.exceptions import StatisticalAnalysisError
from src.core.domain.value_objects import ConfidenceInterval
from src.core.services.metrics_calculator import (
    CANONICAL_POINT_METRICS,
    RING_IDS,
    SPREADING_FACTORS,
    RunMetricsReport,
)

_LENTZ_EPS = 3.0e-15
_LENTZ_FPMIN = 1.0e-300
_LENTZ_MAX_ITER = 200
_BISECT_TOL = 1.0e-15
_BISECT_MAX_ITER = 200
_ZERO_BASELINE_TOL = 1.0e-15

H2_METRICS: tuple[str, ...] = (
    "pdr_end_to_end",
    "pdr_phy",
    "goodput_bps",
    "energy_per_delivered_packet_j",
    "collision_rate_phy",
    "jfi_global",
)

H3_METRICS: tuple[str, ...] = (
    "dc_block_rate",
    "collision_rate_phy",
    "pdr_end_to_end",
    "pdr_phy",
    "mean_e2e_delay_ms",
    "energy_per_delivered_packet_j",
)

ANOVA_METRICS: tuple[str, ...] = (
    "pdr_end_to_end",
    "goodput_bps",
    "collision_rate_phy",
    "energy_per_delivered_packet_j",
    "jfi_global",
)


def _validate_finite_float(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise StatisticalAnalysisError(f"{name} must be a finite number")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise StatisticalAnalysisError(f"{name} must be finite, got {value!r}")
    return numeric


def _validate_probability_open(value: object, name: str) -> float:
    numeric = _validate_finite_float(value, name)
    if not (0.0 < numeric < 1.0):
        raise StatisticalAnalysisError(f"{name} must be in (0, 1), got {numeric}")
    return numeric


def _validate_positive_int(value: object, name: str, *, minimum: int = 1) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise StatisticalAnalysisError(f"{name} must be an integer")
    if value < minimum:
        raise StatisticalAnalysisError(f"{name} must be >= {minimum}, got {value}")
    return value


def _validate_sample(values: Sequence[float], *, min_size: int = 2) -> list[float]:
    if len(values) < min_size:
        raise StatisticalAnalysisError(
            f"Sample size must be >= {min_size}, got {len(values)}"
        )
    out: list[float] = []
    for idx, val in enumerate(values):
        out.append(_validate_finite_float(val, f"values[{idx}]"))
    return out


def _extract_run_metric(run: RunMetricsReport, metric_name: str) -> float:
    val = getattr(run, metric_name, None)
    if val is None:
        raise StatisticalAnalysisError(
            f"Metric {metric_name!r} is undefined (None) in scenario "
            f"{run.scenario_id!r}"
        )
    return _validate_finite_float(val, f"{run.scenario_id}.{metric_name}")


def _period_key(app_period_s: float) -> str:
    if app_period_s.is_integer():
        return str(int(app_period_s))
    return f"{app_period_s:g}"


def _ols_simple(
    xs: Sequence[float], ys: Sequence[float]
) -> tuple[float, float, float, float]:
    """Ordinary least squares y = b0 + b1 * x -> (b0, b1, r_squared, sse)."""
    n = len(xs)
    if n < 2 or len(ys) != n:
        raise StatisticalAnalysisError(
            f"OLS requires >= 2 paired observations, got {n} and {len(ys)}"
        )
    x_bar = math.fsum(xs) / float(n)
    y_bar = math.fsum(ys) / float(n)
    sxx = math.fsum((x - x_bar) * (x - x_bar) for x in xs)
    if sxx <= 0.0:
        raise StatisticalAnalysisError("OLS regressor has zero variance")
    sxy = math.fsum((x - x_bar) * (y - y_bar) for x, y in zip(xs, ys, strict=True))
    b1 = sxy / sxx
    b0 = y_bar - b1 * x_bar
    sst = math.fsum((y - y_bar) * (y - y_bar) for y in ys)
    sse = math.fsum((y - (b0 + b1 * x)) ** 2 for x, y in zip(xs, ys, strict=True))
    if sst == 0.0:
        r2 = 1.0 if sse <= 1.0e-30 else 0.0
    else:
        r2 = max(0.0, min(1.0, 1.0 - (sse / sst)))
    return b0, b1, r2, sse


def _betacf(x: float, a: float, b: float) -> float:
    """Modified Lentz continued fraction for regularized incomplete beta I_x(a, b)."""
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < _LENTZ_FPMIN:
        d = _LENTZ_FPMIN
    d = 1.0 / d
    h = d

    for m in range(1, _LENTZ_MAX_ITER + 1):
        m_f = float(m)
        m2 = 2.0 * m_f

        # Even step
        aa = m_f * (b - m_f) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < _LENTZ_FPMIN:
            d = _LENTZ_FPMIN
        c = 1.0 + aa / c
        if abs(c) < _LENTZ_FPMIN:
            c = _LENTZ_FPMIN
        d = 1.0 / d
        h *= d * c

        # Odd step
        aa = -(a + m_f) * (qab + m_f) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < _LENTZ_FPMIN:
            d = _LENTZ_FPMIN
        c = 1.0 + aa / c
        if abs(c) < _LENTZ_FPMIN:
            c = _LENTZ_FPMIN
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) <= _LENTZ_EPS:
            return h

    raise StatisticalAnalysisError(
        f"Incomplete beta continued fraction failed to converge for x={x}, a={a}, b={b}"
    )


def regularized_incomplete_beta(x: float, a: float, b: float) -> float:
    """Evaluate regularized incomplete beta function I_x(a, b) via Lentz CF."""
    x_f = _validate_finite_float(x, "x")
    a_f = _validate_finite_float(a, "a")
    b_f = _validate_finite_float(b, "b")
    if not (0.0 <= x_f <= 1.0):
        raise StatisticalAnalysisError(f"x must be in [0, 1], got {x_f}")
    if a_f <= 0.0 or b_f <= 0.0:
        raise StatisticalAnalysisError(f"a and b must be > 0, got a={a_f}, b={b_f}")
    if x_f == 0.0:
        return 0.0
    if x_f == 1.0:
        return 1.0

    log_bt = (
        math.lgamma(a_f + b_f)
        - math.lgamma(a_f)
        - math.lgamma(b_f)
        + a_f * math.log(x_f)
        + b_f * math.log1p(-x_f)
    )
    bt = 0.0 if log_bt < -745.0 else math.exp(log_bt)

    if x_f < (a_f + 1.0) / (a_f + b_f + 2.0):
        result = bt * _betacf(x_f, a_f, b_f) / a_f
    else:
        result = 1.0 - bt * _betacf(1.0 - x_f, b_f, a_f) / b_f

    return min(1.0, max(0.0, result))


def student_t_two_tailed_p_value(t_stat: float, df: int) -> float:
    """Two-tailed p-value P(|T_df| >= |t_stat|) = I_{df/(df+t^2)}(df/2, 1/2)."""
    nu = _validate_positive_int(df, "df", minimum=1)
    if isinstance(t_stat, bool) or not isinstance(t_stat, (int, float)):
        raise StatisticalAnalysisError("t_stat must be a real number")
    t_val = float(t_stat)
    if math.isnan(t_val):
        raise StatisticalAnalysisError("t_stat must not be NaN")
    if math.isinf(t_val):
        return 0.0
    t_abs = abs(t_val)
    if t_abs == 0.0:
        return 1.0
    scaled = t_abs / math.sqrt(float(nu))
    if scaled > 1.0e150:
        return 0.0
    z = 1.0 / (1.0 + scaled * scaled)
    return regularized_incomplete_beta(z, 0.5 * float(nu), 0.5)


def student_t_critical(df: int, confidence_level: float = 0.95) -> float:
    """Upper critical value t_{df; 1 - alpha/2} via monotone bisection (CA-007)."""
    nu = _validate_positive_int(df, "df", minimum=1)
    level = _validate_probability_open(confidence_level, "confidence_level")
    alpha = 1.0 - level

    lo = 0.0
    hi = 1.0
    while student_t_two_tailed_p_value(hi, nu) > alpha:
        hi *= 2.0
        if hi > 1.0e150:
            raise StatisticalAnalysisError(
                f"Failed to bracket t-critical for df={nu}, confidence={level}"
            )

    for _ in range(_BISECT_MAX_ITER):
        mid = 0.5 * (lo + hi)
        if (hi - lo) <= _BISECT_TOL * max(1.0, hi):
            return mid
        p_mid = student_t_two_tailed_p_value(mid, nu)
        if p_mid > alpha:
            lo = mid
        else:
            hi = mid

    return 0.5 * (lo + hi)


def f_distribution_survival(f_stat: float, df1: int, df2: int) -> float:
    """Upper tail probability P(F_{df1, df2} >= f_stat)."""
    d1 = _validate_positive_int(df1, "df1", minimum=1)
    d2 = _validate_positive_int(df2, "df2", minimum=1)
    if isinstance(f_stat, bool) or not isinstance(f_stat, (int, float)):
        raise StatisticalAnalysisError("f_stat must be a real number")
    f_val = float(f_stat)
    if math.isnan(f_val):
        raise StatisticalAnalysisError("f_stat must not be NaN")
    if f_val <= 0.0:
        return 1.0
    if math.isinf(f_val):
        return 0.0
    ratio = (float(d1) / float(d2)) * f_val
    if ratio > 1.0e300:
        return 0.0
    x = 1.0 / (1.0 + ratio)
    return regularized_incomplete_beta(x, 0.5 * float(d2), 0.5 * float(d1))


def percentile_linear(sorted_values: Sequence[float], q: float) -> float:
    """Hyndman-Fan type 7 linear quantile (matches numpy.percentile linear)."""
    if not sorted_values:
        raise StatisticalAnalysisError("Cannot compute percentile of empty sequence")
    q_val = _validate_finite_float(q, "q")
    if not (0.0 <= q_val <= 100.0):
        raise StatisticalAnalysisError(f"Percentile q must be in [0, 100], got {q_val}")
    n = len(sorted_values)
    if n == 1:
        return float(sorted_values[0])
    pos = (n - 1) * (q_val / 100.0)
    lo_idx = math.floor(pos)
    hi_idx = min(lo_idx + 1, n - 1)
    frac = pos - lo_idx
    lo_v = float(sorted_values[lo_idx])
    hi_v = float(sorted_values[hi_idx])
    return lo_v + frac * (hi_v - lo_v)


@dataclass(frozen=True, slots=True)
class MetricStatisticalSummary:
    """Parametric Student-t CI plus order descriptors for one metric sample."""

    ci: ConfidenceInterval
    min_val: float
    p10: float
    q1: float
    median: float
    q3: float
    p90: float
    max_val: float
    siqr: float

    def to_dict(self) -> dict[str, float | int | dict[str, float | int]]:
        return {
            "ci": self.ci.to_dict(),
            "min": self.min_val,
            "p10": self.p10,
            "q1": self.q1,
            "median": self.median,
            "q3": self.q3,
            "p90": self.p90,
            "max": self.max_val,
            "siqr": self.siqr,
        }


@dataclass(frozen=True, slots=True)
class PairedTTestResult:
    """Paired two-sided Student-t test on Common Random Numbers (Jain ch. 13)."""

    n_pairs: int
    degrees_of_freedom: int
    mean_a: float
    mean_b: float
    mean_diff: float
    std_diff: float
    ci_diff: ConfidenceInterval
    t_statistic: float
    p_value: float
    alpha: float
    significant: bool
    relative_gain_pct: float | None


@dataclass(frozen=True, slots=True)
class AnovaComponent:
    """Single row of a three-way balanced ANOVA table (Jain ch. 22)."""

    source: str
    ss: float
    df: int
    ms: float
    eta_squared: float
    f_statistic: float | None
    p_value: float | None

    def to_dict(self) -> dict[str, str | int | float | None]:
        return {
            "source": self.source,
            "ss": self.ss,
            "df": self.df,
            "ms": self.ms,
            "eta_squared": self.eta_squared,
            "f_statistic": self.f_statistic,
            "p_value": self.p_value,
        }


@dataclass(frozen=True, slots=True)
class ThreeWayAnovaTable:
    """Balanced three-way ANOVA (A=n_devices, B=sf_strategy, C=app_period_s)."""

    metric_name: str
    factor_a_levels: tuple[int, ...]
    factor_b_levels: tuple[str, ...]
    factor_c_levels: tuple[float, ...]
    replications: int
    total_ss: float
    total_df: int
    components: tuple[AnovaComponent, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "metric_name": self.metric_name,
            "factor_a_levels": list(self.factor_a_levels),
            "factor_b_levels": list(self.factor_b_levels),
            "factor_c_levels": list(self.factor_c_levels),
            "replications": self.replications,
            "total_ss": self.total_ss,
            "total_df": self.total_df,
            "components": [c.to_dict() for c in self.components],
        }


@dataclass(frozen=True, slots=True)
class H1PointResidual:
    """Per-density observed vs. fitted PDR and residuals for H1 (Jain ch. 14-15)."""

    n_devices: int
    ln_n: float
    mean_pdr: float
    predicted_pdr_log: float
    residual_log: float
    predicted_pdr_linear: float
    residual_linear: float

    def to_dict(self) -> dict[str, int | float]:
        return {
            "n_devices": self.n_devices,
            "ln_n": self.ln_n,
            "mean_pdr": self.mean_pdr,
            "predicted_pdr_log": self.predicted_pdr_log,
            "residual_log": self.residual_log,
            "predicted_pdr_linear": self.predicted_pdr_linear,
            "residual_linear": self.residual_linear,
        }


@dataclass(frozen=True, slots=True)
class H1MarginalDrop:
    """Adjacent-density PDR drop Delta_PDR between consecutive levels of N."""

    from_n: int
    to_n: int
    delta_pdr: float
    delta_pdr_per_device: float
    delta_pdr_per_ln_n: float

    def to_dict(self) -> dict[str, int | float]:
        return {
            "from_n": self.from_n,
            "to_n": self.to_n,
            "delta_pdr": self.delta_pdr,
            "delta_pdr_per_device": self.delta_pdr_per_device,
            "delta_pdr_per_ln_n": self.delta_pdr_per_ln_n,
        }


@dataclass(frozen=True, slots=True)
class H1RegressionResult:
    """Log-linear vs. linear degradation fit for RANDOM in factors block (H1)."""

    app_period_s: float
    intercept_beta0: float
    slope_beta1: float
    r_squared_log: float
    r_squared_linear: float
    residual_std_error: float
    replications_r_squared_log: float
    replications_r_squared_linear: float
    replications_residual_std_error: float
    n_replications_total: int
    points: tuple[H1PointResidual, ...]
    marginal_drops: tuple[H1MarginalDrop, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "app_period_s": self.app_period_s,
            "intercept_beta0": self.intercept_beta0,
            "slope_beta1": self.slope_beta1,
            "r_squared_log": self.r_squared_log,
            "r_squared_linear": self.r_squared_linear,
            "residual_std_error": self.residual_std_error,
            "replications_r_squared_log": self.replications_r_squared_log,
            "replications_r_squared_linear": self.replications_r_squared_linear,
            "replications_residual_std_error": self.replications_residual_std_error,
            "n_replications_total": self.n_replications_total,
            "points": [p.to_dict() for p in self.points],
            "marginal_drops": [d.to_dict() for d in self.marginal_drops],
        }


@dataclass(frozen=True, slots=True)
class PointMetricRow:
    """Aggregated statistics of one metric at one experimental point."""

    point_id: str
    block: str
    n_devices: int
    radius_m: float
    sf_strategy: str
    app_period_s: float
    duty_cycle_enabled: bool
    metric_name: str
    metric_category: str
    summary: MetricStatisticalSummary


@dataclass(frozen=True, slots=True)
class StratifiedJfiRow:
    """Aggregated 3D concentric-ring fairness/delivery statistics at one point."""

    point_id: str
    block: str
    n_devices: int
    radius_m: float
    sf_strategy: str
    app_period_s: float
    duty_cycle_enabled: bool
    ring_id: str
    lower_bound_m: float
    upper_bound_m: float
    sample_size: int
    node_count_mean: float
    jfi_pdr_e2e_ci: ConfidenceInterval
    mean_pdr_e2e_ci: ConfidenceInterval
    mean_pdr_phy_ci: ConfidenceInterval
    mean_energy_j_ci: ConfidenceInterval


@dataclass(frozen=True, slots=True)
class SfDistributionRow:
    """Aggregated SF7..SF12 traffic and collision statistics at one point."""

    point_id: str
    block: str
    n_devices: int
    radius_m: float
    sf_strategy: str
    app_period_s: float
    duty_cycle_enabled: bool
    spreading_factor: int
    sample_size: int
    tx_share_ci: ConfidenceInterval
    collision_rate_sf_ci: ConfidenceInterval
    collision_share_ci: ConfidenceInterval
    dc_blocked_count_mean: float
    final_node_share_ci: ConfidenceInterval


@dataclass(frozen=True, slots=True)
class HypothesisPairedTestRow:
    """Single row of hypothesis_paired_tests.csv (H2, H2-DIST, H3)."""

    hypothesis_id: str
    block_pair: str
    n_devices: int
    radius_m: float
    app_period_s: float
    system_a_label: str
    system_b_label: str
    point_id_a: str
    point_id_b: str
    metric_name: str
    result: PairedTTestResult


@dataclass(frozen=True, slots=True)
class CampaignAnalysisBundle:
    """Complete deterministic statistical output for an analyzed campaign."""

    campaign_id: str
    expected_runs: int
    found_runs: int
    unique_git_commits: tuple[str, ...]
    dirty_runs_count: int
    confidence_level: float
    alpha: float
    run_reports: tuple[RunMetricsReport, ...]
    point_statistics: tuple[PointMetricRow, ...]
    stratified_jfi_statistics: tuple[StratifiedJfiRow, ...]
    sf_distribution_statistics: tuple[SfDistributionRow, ...]
    hypothesis_paired_tests: tuple[HypothesisPairedTestRow, ...]
    three_way_anova: dict[str, ThreeWayAnovaTable]
    h1_regression: dict[str, H1RegressionResult]
    hypotheses_overview: dict[str, Any]


class StatisticalEngine:
    """Pure statistical inference service following Raj Jain's protocol (DOM-04)."""

    def confidence_interval(
        self,
        values: Sequence[float],
        *,
        confidence_level: float = 0.95,
    ) -> ConfidenceInterval:
        """Compute Student-t parametric confidence interval (CA-007)."""
        sample = _validate_sample(values, min_size=2)
        level = _validate_probability_open(confidence_level, "confidence_level")
        n = len(sample)
        t_crit = student_t_critical(n - 1, level)

        first = sample[0]
        if all(x == first for x in sample):
            return ConfidenceInterval(
                mean=first,
                variance=0.0,
                std_dev=0.0,
                sample_size=n,
                confidence_level=level,
                t_critical=t_crit,
                half_width=0.0,
                lower=first,
                upper=first,
            )

        mean = math.fsum(sample) / float(n)
        sum_sq = math.fsum((x - mean) * (x - mean) for x in sample)
        variance = max(0.0, sum_sq / float(n - 1))
        std_dev = math.sqrt(variance)
        half_width = t_crit * (std_dev / math.sqrt(float(n)))
        return ConfidenceInterval(
            mean=mean,
            variance=variance,
            std_dev=std_dev,
            sample_size=n,
            confidence_level=level,
            t_critical=t_crit,
            half_width=half_width,
            lower=mean - half_width,
            upper=mean + half_width,
        )

    def summarize_metric(
        self,
        values: Sequence[float],
        *,
        confidence_level: float = 0.95,
    ) -> MetricStatisticalSummary:
        """Compute Student-t CI alongside min, P10, Q1, median, Q3, P90, max, SIQR."""
        sample = _validate_sample(values, min_size=2)
        ci = self.confidence_interval(sample, confidence_level=confidence_level)
        ordered = sorted(sample)
        q1 = percentile_linear(ordered, 25.0)
        q3 = percentile_linear(ordered, 75.0)
        return MetricStatisticalSummary(
            ci=ci,
            min_val=ordered[0],
            p10=percentile_linear(ordered, 10.0),
            q1=q1,
            median=percentile_linear(ordered, 50.0),
            q3=q3,
            p90=percentile_linear(ordered, 90.0),
            max_val=ordered[-1],
            siqr=0.5 * (q3 - q1),
        )

    def paired_t_test(
        self,
        series_a: Mapping[int, float],
        series_b: Mapping[int, float],
        *,
        alpha: float = 0.05,
    ) -> PairedTTestResult:
        """Two-sided paired t-test aligned strictly by rng_run (Jain ch. 13)."""
        alpha_val = _validate_probability_open(alpha, "alpha")
        for key in series_a:
            _validate_positive_int(key, "series_a.rng_run", minimum=1)
        for key in series_b:
            _validate_positive_int(key, "series_b.rng_run", minimum=1)

        keys_a = set(series_a.keys())
        keys_b = set(series_b.keys())
        if keys_a != keys_b:
            only_a = sorted(keys_a - keys_b)
            only_b = sorted(keys_b - keys_a)
            raise StatisticalAnalysisError(
                f"Paired rng_run keys mismatch: only_in_a={only_a}, only_in_b={only_b}"
            )
        if len(keys_a) < 2:
            raise StatisticalAnalysisError(
                f"Paired t-test requires >= 2 pairs, got {len(keys_a)}"
            )

        ordered_runs = sorted(keys_a)
        xs = [
            _validate_finite_float(series_a[r], f"series_a[{r}]") for r in ordered_runs
        ]
        ys = [
            _validate_finite_float(series_b[r], f"series_b[{r}]") for r in ordered_runs
        ]
        diffs = [x - y for x, y in zip(xs, ys, strict=True)]

        n = len(ordered_runs)
        df = n - 1
        mean_a = math.fsum(xs) / float(n)
        mean_b = math.fsum(ys) / float(n)
        ci_diff = self.confidence_interval(diffs, confidence_level=1.0 - alpha_val)
        mean_diff = ci_diff.mean
        std_diff = ci_diff.std_dev

        if std_diff == 0.0:
            if mean_diff == 0.0:
                t_stat = 0.0
                p_value = 1.0
                significant = False
            else:
                t_stat = math.copysign(math.inf, mean_diff)
                p_value = 0.0
                significant = True
        else:
            se = std_diff / math.sqrt(float(n))
            t_stat = mean_diff / se
            p_value = student_t_two_tailed_p_value(t_stat, df)
            significant = p_value < alpha_val

        rel_gain = (
            None if abs(mean_b) <= _ZERO_BASELINE_TOL else 100.0 * mean_diff / mean_b
        )

        return PairedTTestResult(
            n_pairs=n,
            degrees_of_freedom=df,
            mean_a=mean_a,
            mean_b=mean_b,
            mean_diff=mean_diff,
            std_diff=std_diff,
            ci_diff=ci_diff,
            t_statistic=t_stat,
            p_value=p_value,
            alpha=alpha_val,
            significant=significant,
            relative_gain_pct=rel_gain,
        )

    def compute_three_way_anova(
        self,
        runs: Sequence[RunMetricsReport],
        metric_name: str,
    ) -> ThreeWayAnovaTable:
        """Balanced three-way ANOVA with replications over the `factors` block."""
        factor_runs = [r for r in runs if r.block == "factors"]
        if not factor_runs:
            raise StatisticalAnalysisError(
                "Three-way ANOVA requires runs from block 'factors'"
            )

        levels_a = tuple(sorted({r.n_devices for r in factor_runs}))
        levels_b = tuple(sorted({r.sf_strategy for r in factor_runs}))
        levels_c = tuple(sorted({r.app_period_s for r in factor_runs}))
        a, b, c = len(levels_a), len(levels_b), len(levels_c)
        if a < 2 or b < 2 or c < 2:
            raise StatisticalAnalysisError(
                f"Three-way ANOVA requires >= 2 levels per factor, got "
                f"a={a}, b={b}, c={c}"
            )

        cells: dict[tuple[int, str, float], list[float]] = defaultdict(list)
        for run in factor_runs:
            key = (run.n_devices, run.sf_strategy, run.app_period_s)
            cells[key].append(_extract_run_metric(run, metric_name))

        expected_keys = [
            (la, lb, lc) for la in levels_a for lb in levels_b for lc in levels_c
        ]
        missing = [k for k in expected_keys if k not in cells]
        if missing:
            raise StatisticalAnalysisError(
                f"Unbalanced three-way ANOVA design: missing {len(missing)} cell(s)"
            )
        rep_counts = {len(cells[k]) for k in expected_keys}
        if len(rep_counts) != 1:
            raise StatisticalAnalysisError(
                f"Unbalanced replications across ANOVA cells: {sorted(rep_counts)}"
            )
        r = next(iter(rep_counts))
        if r < 2:
            raise StatisticalAnalysisError(
                f"Three-way ANOVA with replications requires r >= 2, got r={r}"
            )

        all_vals = [v for k in expected_keys for v in cells[k]]
        grand_mean = math.fsum(all_vals) / float(len(all_vals))

        mean_ijk: dict[tuple[int, str, float], float] = {
            k: math.fsum(cells[k]) / float(r) for k in expected_keys
        }
        mean_a = {
            la: math.fsum(mean_ijk[(la, lb, lc)] for lb in levels_b for lc in levels_c)
            / float(b * c)
            for la in levels_a
        }
        mean_b = {
            lb: math.fsum(mean_ijk[(la, lb, lc)] for la in levels_a for lc in levels_c)
            / float(a * c)
            for lb in levels_b
        }
        mean_c = {
            lc: math.fsum(mean_ijk[(la, lb, lc)] for la in levels_a for lb in levels_b)
            / float(a * b)
            for lc in levels_c
        }
        mean_ab = {
            (la, lb): math.fsum(mean_ijk[(la, lb, lc)] for lc in levels_c) / float(c)
            for la in levels_a
            for lb in levels_b
        }
        mean_ac = {
            (la, lc): math.fsum(mean_ijk[(la, lb, lc)] for lb in levels_b) / float(b)
            for la in levels_a
            for lc in levels_c
        }
        mean_bc = {
            (lb, lc): math.fsum(mean_ijk[(la, lb, lc)] for la in levels_a) / float(a)
            for lb in levels_b
            for lc in levels_c
        }

        ss_a = float(b * c * r) * math.fsum(
            (mean_a[la] - grand_mean) ** 2 for la in levels_a
        )
        ss_b = float(a * c * r) * math.fsum(
            (mean_b[lb] - grand_mean) ** 2 for lb in levels_b
        )
        ss_c = float(a * b * r) * math.fsum(
            (mean_c[lc] - grand_mean) ** 2 for lc in levels_c
        )
        ss_ab = float(c * r) * math.fsum(
            (mean_ab[(la, lb)] - mean_a[la] - mean_b[lb] + grand_mean) ** 2
            for la in levels_a
            for lb in levels_b
        )
        ss_ac = float(b * r) * math.fsum(
            (mean_ac[(la, lc)] - mean_a[la] - mean_c[lc] + grand_mean) ** 2
            for la in levels_a
            for lc in levels_c
        )
        ss_bc = float(a * r) * math.fsum(
            (mean_bc[(lb, lc)] - mean_b[lb] - mean_c[lc] + grand_mean) ** 2
            for lb in levels_b
            for lc in levels_c
        )
        ss_abc = float(r) * math.fsum(
            (
                mean_ijk[(la, lb, lc)]
                - mean_ab[(la, lb)]
                - mean_ac[(la, lc)]
                - mean_bc[(lb, lc)]
                + mean_a[la]
                + mean_b[lb]
                + mean_c[lc]
                - grand_mean
            )
            ** 2
            for la in levels_a
            for lb in levels_b
            for lc in levels_c
        )
        ss_e = math.fsum(
            (v - mean_ijk[k]) ** 2 for k in expected_keys for v in cells[k]
        )
        total_ss = math.fsum((v - grand_mean) ** 2 for v in all_vals)

        df_a, df_b, df_c = a - 1, b - 1, c - 1
        df_ab = df_a * df_b
        df_ac = df_a * df_c
        df_bc = df_b * df_c
        df_abc = df_a * df_b * df_c
        df_e = a * b * c * (r - 1)
        total_df = a * b * c * r - 1
        ms_e = ss_e / float(df_e)

        effects: tuple[tuple[str, float, int], ...] = (
            ("A", ss_a, df_a),
            ("B", ss_b, df_b),
            ("C", ss_c, df_c),
            ("AB", ss_ab, df_ab),
            ("AC", ss_ac, df_ac),
            ("BC", ss_bc, df_bc),
            ("ABC", ss_abc, df_abc),
        )
        components: list[AnovaComponent] = []
        for source, ss, df in effects:
            ms = ss / float(df)
            eta2 = ss / total_ss if total_ss > 0.0 else 0.0
            if ms_e > 0.0:
                f_val = ms / ms_e
                f_stat: float | None = f_val
                p_val: float | None = f_distribution_survival(f_val, df, df_e)
            else:
                f_stat = None
                p_val = None
            components.append(
                AnovaComponent(
                    source=source,
                    ss=ss,
                    df=df,
                    ms=ms,
                    eta_squared=eta2,
                    f_statistic=f_stat,
                    p_value=p_val,
                )
            )
        components.append(
            AnovaComponent(
                source="Error",
                ss=ss_e,
                df=df_e,
                ms=ms_e,
                eta_squared=ss_e / total_ss if total_ss > 0.0 else 0.0,
                f_statistic=None,
                p_value=None,
            )
        )

        return ThreeWayAnovaTable(
            metric_name=metric_name,
            factor_a_levels=levels_a,
            factor_b_levels=levels_b,
            factor_c_levels=levels_c,
            replications=r,
            total_ss=total_ss,
            total_df=total_df,
            components=tuple(components),
        )

    def evaluate_h1_degradation(
        self,
        runs: Sequence[RunMetricsReport],
    ) -> dict[str, H1RegressionResult]:
        """Log-linear vs. linear PDR(N) regression for RANDOM in factors (H1)."""
        random_factors = [
            r for r in runs if r.block == "factors" and r.sf_strategy == "RANDOM"
        ]
        if not random_factors:
            raise StatisticalAnalysisError(
                "H1 evaluation requires RANDOM runs in block 'factors'"
            )

        by_period: dict[float, list[RunMetricsReport]] = defaultdict(list)
        for run in random_factors:
            by_period[run.app_period_s].append(run)

        results: dict[str, H1RegressionResult] = {}
        for period in sorted(by_period):
            period_runs = by_period[period]
            by_n: dict[int, list[float]] = defaultdict(list)
            for run in period_runs:
                by_n[run.n_devices].append(run.pdr_end_to_end)

            ns = sorted(by_n)
            if len(ns) < 2:
                raise StatisticalAnalysisError(
                    f"H1 evaluation for app_period_s={period} requires >= 2 "
                    f"n_devices levels, got {len(ns)}"
                )

            ln_ns = [math.log(float(n)) for n in ns]
            lin_ns = [float(n) for n in ns]
            mean_pdrs = [math.fsum(by_n[n]) / float(len(by_n[n])) for n in ns]

            b0, b1, r2_log, sse_log = _ols_simple(ln_ns, mean_pdrs)
            g0, g1, r2_lin, _ = _ols_simple(lin_ns, mean_pdrs)
            rse_pts = math.sqrt(sse_log / float(len(ns) - 2)) if len(ns) > 2 else 0.0

            rep_ln_x = [math.log(float(r.n_devices)) for r in period_runs]
            rep_lin_x = [float(r.n_devices) for r in period_runs]
            rep_y = [r.pdr_end_to_end for r in period_runs]
            _, _, rep_r2_log, rep_sse_log = _ols_simple(rep_ln_x, rep_y)
            _, _, rep_r2_lin, _ = _ols_simple(rep_lin_x, rep_y)
            n_rep_total = len(period_runs)
            rep_rse = (
                math.sqrt(rep_sse_log / float(n_rep_total - 2))
                if n_rep_total > 2
                else 0.0
            )

            points = tuple(
                H1PointResidual(
                    n_devices=n,
                    ln_n=ln_n,
                    mean_pdr=mp,
                    predicted_pdr_log=b0 + b1 * ln_n,
                    residual_log=mp - (b0 + b1 * ln_n),
                    predicted_pdr_linear=g0 + g1 * float(n),
                    residual_linear=mp - (g0 + g1 * float(n)),
                )
                for n, ln_n, mp in zip(ns, ln_ns, mean_pdrs, strict=True)
            )

            drops = tuple(
                H1MarginalDrop(
                    from_n=ns[i],
                    to_n=ns[i + 1],
                    delta_pdr=mean_pdrs[i + 1] - mean_pdrs[i],
                    delta_pdr_per_device=(mean_pdrs[i + 1] - mean_pdrs[i])
                    / float(ns[i + 1] - ns[i]),
                    delta_pdr_per_ln_n=(mean_pdrs[i + 1] - mean_pdrs[i])
                    / (ln_ns[i + 1] - ln_ns[i]),
                )
                for i in range(len(ns) - 1)
            )

            results[_period_key(period)] = H1RegressionResult(
                app_period_s=period,
                intercept_beta0=b0,
                slope_beta1=b1,
                r_squared_log=r2_log,
                r_squared_linear=r2_lin,
                residual_std_error=rse_pts,
                replications_r_squared_log=rep_r2_log,
                replications_r_squared_linear=rep_r2_lin,
                replications_residual_std_error=rep_rse,
                n_replications_total=n_rep_total,
                points=points,
                marginal_drops=drops,
            )

        return results

    def evaluate_hypothesis_contrasts(
        self,
        runs: Sequence[RunMetricsReport],
        *,
        alpha: float = 0.05,
    ) -> tuple[HypothesisPairedTestRow, ...]:
        """Execute paired t-test battery for H2, H2-DIST, and H3 (ADR-002)."""
        _validate_probability_open(alpha, "alpha")
        groups: dict[
            tuple[str, int, float, str, float, bool], list[RunMetricsReport]
        ] = defaultdict(list)
        for run in runs:
            key = (
                run.block,
                run.n_devices,
                run.radius_m,
                run.sf_strategy,
                run.app_period_s,
                run.duty_cycle_enabled,
            )
            groups[key].append(run)

        def _series(
            group_runs: Sequence[RunMetricsReport], metric_name: str
        ) -> dict[int, float]:
            mapping: dict[int, float] = {}
            for r in group_runs:
                if r.rng_run in mapping:
                    raise StatisticalAnalysisError(
                        f"Duplicate rng_run={r.rng_run} in point {r.point_id!r}"
                    )
                mapping[r.rng_run] = _extract_run_metric(r, metric_name)
            return mapping

        rows: list[HypothesisPairedTestRow] = []

        def _add_pair(
            hypothesis_id: str,
            block_pair: str,
            label_a: str,
            label_b: str,
            runs_a: Sequence[RunMetricsReport],
            runs_b: Sequence[RunMetricsReport],
            metrics: Sequence[str],
        ) -> None:
            head_a = runs_a[0]
            head_b = runs_b[0]
            for metric_name in metrics:
                res = self.paired_t_test(
                    _series(runs_a, metric_name),
                    _series(runs_b, metric_name),
                    alpha=alpha,
                )
                rows.append(
                    HypothesisPairedTestRow(
                        hypothesis_id=hypothesis_id,
                        block_pair=block_pair,
                        n_devices=head_a.n_devices,
                        radius_m=head_a.radius_m,
                        app_period_s=head_a.app_period_s,
                        system_a_label=label_a,
                        system_b_label=label_b,
                        point_id_a=head_a.point_id,
                        point_id_b=head_b.point_id,
                        metric_name=metric_name,
                        result=res,
                    )
                )

        # H2: ADR vs RANDOM in factors
        factors_strata = sorted(
            {
                (r.n_devices, r.radius_m, r.app_period_s, r.duty_cycle_enabled)
                for r in runs
                if r.block == "factors"
            },
            key=lambda t: (t[1], t[2], t[0]),
        )
        for n_dev, rad, period, dc in factors_strata:
            adr = groups.get(("factors", n_dev, rad, "ADR", period, dc))
            rnd = groups.get(("factors", n_dev, rad, "RANDOM", period, dc))
            if adr and rnd:
                _add_pair(
                    "H2", "factors_vs_factors", "ADR", "RANDOM", adr, rnd, H2_METRICS
                )

        # H2-DIST: ADR vs DISTANCE in factors and E-R
        for blk in ("factors", "E-R"):
            strata = sorted(
                {
                    (r.n_devices, r.radius_m, r.app_period_s, r.duty_cycle_enabled)
                    for r in runs
                    if r.block == blk
                },
                key=lambda t: (t[1], t[2], t[0]),
            )
            for n_dev, rad, period, dc in strata:
                adr = groups.get((blk, n_dev, rad, "ADR", period, dc))
                dist = groups.get((blk, n_dev, rad, "DISTANCE", period, dc))
                if adr and dist:
                    _add_pair(
                        "H2-DIST",
                        f"{blk}_vs_{blk}",
                        "ADR",
                        "DISTANCE",
                        adr,
                        dist,
                        H2_METRICS,
                    )

        # H3: DC_ON (factors) vs DC_OFF (E-DC)
        edc_strata = sorted(
            {
                (r.n_devices, r.radius_m, r.sf_strategy, r.app_period_s)
                for r in runs
                if r.block == "E-DC"
            },
            key=lambda t: (t[1], t[3], t[0], t[2]),
        )
        for n_dev, rad, strat, period in edc_strata:
            dc_on = groups.get(("factors", n_dev, rad, strat, period, True))
            dc_off = groups.get(("E-DC", n_dev, rad, strat, period, False))
            if dc_on and dc_off:
                _add_pair(
                    "H3",
                    "factors_vs_E-DC",
                    "DC_ON",
                    "DC_OFF",
                    dc_on,
                    dc_off,
                    H3_METRICS,
                )

        return tuple(rows)

    def analyze_runs(
        self,
        campaign_id: str,
        run_reports: Sequence[RunMetricsReport],
        *,
        expected_runs: int,
        unique_git_commits: Sequence[str],
        dirty_runs_count: int,
        confidence_level: float = 0.95,
        alpha: float = 0.05,
    ) -> CampaignAnalysisBundle:
        """Aggregate ordered RunMetricsReports into all campaign statistical tables."""
        level = _validate_probability_open(confidence_level, "confidence_level")
        alpha_val = _validate_probability_open(alpha, "alpha")
        if not run_reports:
            raise StatisticalAnalysisError("Cannot analyze empty run_reports sequence")

        # Preserve deterministic point ordering from ordered run_reports
        points_order: list[str] = []
        by_point: dict[str, list[RunMetricsReport]] = {}
        for report in run_reports:
            if report.point_id not in by_point:
                points_order.append(report.point_id)
                by_point[report.point_id] = []
            by_point[report.point_id].append(report)

        point_rows: list[PointMetricRow] = []
        ring_rows: list[StratifiedJfiRow] = []
        sf_rows: list[SfDistributionRow] = []

        for point_id in points_order:
            group = by_point[point_id]
            head = group[0]
            n_runs = len(group)

            # 12 canonical metrics
            for metric_name, category in CANONICAL_POINT_METRICS:
                vals = [_extract_run_metric(r, metric_name) for r in group]
                summary = self.summarize_metric(vals, confidence_level=level)
                point_rows.append(
                    PointMetricRow(
                        point_id=point_id,
                        block=head.block,
                        n_devices=head.n_devices,
                        radius_m=head.radius_m,
                        sf_strategy=head.sf_strategy,
                        app_period_s=head.app_period_s,
                        duty_cycle_enabled=head.duty_cycle_enabled,
                        metric_name=metric_name,
                        metric_category=category,
                        summary=summary,
                    )
                )

            # 3 concentric rings
            for ring_idx, ring_id in enumerate(RING_IDS):
                ring_samples = [r.distance_rings[ring_idx] for r in group]
                first_ring = ring_samples[0]
                node_count_mean = math.fsum(
                    float(x.node_count) for x in ring_samples
                ) / float(n_runs)
                ring_rows.append(
                    StratifiedJfiRow(
                        point_id=point_id,
                        block=head.block,
                        n_devices=head.n_devices,
                        radius_m=head.radius_m,
                        sf_strategy=head.sf_strategy,
                        app_period_s=head.app_period_s,
                        duty_cycle_enabled=head.duty_cycle_enabled,
                        ring_id=ring_id,
                        lower_bound_m=first_ring.lower_bound_m,
                        upper_bound_m=first_ring.upper_bound_m,
                        sample_size=n_runs,
                        node_count_mean=node_count_mean,
                        jfi_pdr_e2e_ci=self.confidence_interval(
                            [x.jfi_pdr_e2e for x in ring_samples],
                            confidence_level=level,
                        ),
                        mean_pdr_e2e_ci=self.confidence_interval(
                            [x.mean_pdr_e2e for x in ring_samples],
                            confidence_level=level,
                        ),
                        mean_pdr_phy_ci=self.confidence_interval(
                            [x.mean_pdr_phy for x in ring_samples],
                            confidence_level=level,
                        ),
                        mean_energy_j_ci=self.confidence_interval(
                            [x.mean_energy_j for x in ring_samples],
                            confidence_level=level,
                        ),
                    )
                )

            # 6 spreading factors (SF7..SF12)
            for sf_idx, sf in enumerate(SPREADING_FACTORS):
                sf_samples = [r.sf_metrics[sf_idx] for r in group]
                dc_mean = math.fsum(
                    float(x.dc_blocked_count) for x in sf_samples
                ) / float(n_runs)
                sf_rows.append(
                    SfDistributionRow(
                        point_id=point_id,
                        block=head.block,
                        n_devices=head.n_devices,
                        radius_m=head.radius_m,
                        sf_strategy=head.sf_strategy,
                        app_period_s=head.app_period_s,
                        duty_cycle_enabled=head.duty_cycle_enabled,
                        spreading_factor=sf,
                        sample_size=n_runs,
                        tx_share_ci=self.confidence_interval(
                            [x.tx_share for x in sf_samples],
                            confidence_level=level,
                        ),
                        collision_rate_sf_ci=self.confidence_interval(
                            [x.collision_rate_sf for x in sf_samples],
                            confidence_level=level,
                        ),
                        collision_share_ci=self.confidence_interval(
                            [x.collision_share for x in sf_samples],
                            confidence_level=level,
                        ),
                        dc_blocked_count_mean=dc_mean,
                        final_node_share_ci=self.confidence_interval(
                            [x.final_node_share for x in sf_samples],
                            confidence_level=level,
                        ),
                    )
                )

        paired_rows = self.evaluate_hypothesis_contrasts(run_reports, alpha=alpha_val)
        anova_tables = {
            metric: self.compute_three_way_anova(run_reports, metric)
            for metric in ANOVA_METRICS
        }
        h1_results = self.evaluate_h1_degradation(run_reports)
        overview = _build_hypotheses_overview(h1_results, paired_rows, anova_tables)

        return CampaignAnalysisBundle(
            campaign_id=campaign_id,
            expected_runs=expected_runs,
            found_runs=len(run_reports),
            unique_git_commits=tuple(unique_git_commits),
            dirty_runs_count=dirty_runs_count,
            confidence_level=level,
            alpha=alpha_val,
            run_reports=tuple(run_reports),
            point_statistics=tuple(point_rows),
            stratified_jfi_statistics=tuple(ring_rows),
            sf_distribution_statistics=tuple(sf_rows),
            hypothesis_paired_tests=paired_rows,
            three_way_anova=anova_tables,
            h1_regression=h1_results,
            hypotheses_overview=overview,
        )


def _build_hypotheses_overview(
    h1_results: Mapping[str, H1RegressionResult],
    paired_rows: Sequence[HypothesisPairedTestRow],
    anova_tables: Mapping[str, ThreeWayAnovaTable],
) -> dict[str, Any]:
    """Build compact structured summary of H1, H2, H2-DIST, H3, and ANOVA."""

    def _summarize_hypothesis(hyp_id: str) -> dict[str, Any]:
        subset = [r for r in paired_rows if r.hypothesis_id == hyp_id]
        by_metric: dict[str, dict[str, Any]] = {}
        for metric in sorted({r.metric_name for r in subset}):
            m_rows = [r for r in subset if r.metric_name == metric]
            sig_rows = [r for r in m_rows if r.result.significant]
            gains = [
                r.result.relative_gain_pct
                for r in m_rows
                if r.result.relative_gain_pct is not None
            ]
            by_metric[metric] = {
                "total_strata": len(m_rows),
                "significant_strata": len(sig_rows),
                "min_mean_diff": min(r.result.mean_diff for r in m_rows),
                "max_mean_diff": max(r.result.mean_diff for r in m_rows),
                "min_relative_gain_pct": min(gains) if gains else None,
                "max_relative_gain_pct": max(gains) if gains else None,
            }
        return {"total_tests": len(subset), "by_metric": by_metric}

    h1_summary = {
        period_key: {
            "slope_beta1": res.slope_beta1,
            "r_squared_log": res.r_squared_log,
            "r_squared_linear": res.r_squared_linear,
            "log_better_than_linear": res.r_squared_log >= res.r_squared_linear,
            "monotone_non_increasing": all(
                d.delta_pdr <= 0.0 for d in res.marginal_drops
            ),
        }
        for period_key, res in h1_results.items()
    }

    anova_summary = {
        metric: {
            comp.source: {
                "eta_squared": comp.eta_squared,
                "p_value": comp.p_value,
            }
            for comp in table.components
        }
        for metric, table in anova_tables.items()
    }

    return {
        "H1": h1_summary,
        "H2": _summarize_hypothesis("H2"),
        "H2-DIST": _summarize_hypothesis("H2-DIST"),
        "H3": _summarize_hypothesis("H3"),
        "three_way_anova_eta_squared": anova_summary,
    }
