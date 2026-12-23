"""Pure-Python statistical inference engine (RF-009, DOM-04, CA-007, RNF-007).

Implements Student-t confidence intervals, order descriptors, paired t-tests,
three-way balanced ANOVA with replications, and H1 log-linear regression using
only the Python standard library (zero scipy/numpy/pandas imports in src/core).
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from src.core.domain.exceptions import StatisticalAnalysisError
from src.core.domain.value_objects import ConfidenceInterval

_LENTZ_EPS = 3.0e-15
_LENTZ_FPMIN = 1.0e-300
_LENTZ_MAX_ITER = 200
_BISECT_TOL = 1.0e-15
_BISECT_MAX_ITER = 200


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
