"""Immutable domain value objects enforcing CT-001 and CT-002 invariants (DOM-02)."""

import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Self

from src.core.domain.enums import Region, SfStrategy
from src.core.domain.exceptions import ScenarioValidationError


def require_mapping(value: object, context: str) -> Mapping[str, Any]:
    """Ensure value is a string-keyed mapping."""
    if not isinstance(value, Mapping):
        raise ScenarioValidationError(
            f"{context} must be a mapping, got {type(value).__name__}"
        )
    for key in value:
        if not isinstance(key, str):
            raise ScenarioValidationError(f"{context} keys must be strings")
    return value


def require_keys(
    data: Mapping[str, Any],
    required: frozenset[str],
    optional: frozenset[str],
    context: str,
) -> None:
    """Validate required keys and reject unexpected properties."""
    present = frozenset(data.keys())
    missing = sorted(required - present)
    if missing:
        raise ScenarioValidationError(
            f"{context} missing required fields: {', '.join(missing)}"
        )
    unexpected = sorted(present - (required | optional))
    if unexpected:
        raise ScenarioValidationError(
            f"{context} has unexpected fields: {', '.join(unexpected)}"
        )


def require_bool(value: object, field: str) -> bool:
    """Validate strict boolean value."""
    if not isinstance(value, bool):
        raise ScenarioValidationError(f"{field} must be a boolean")
    return value


def require_int(
    value: object,
    field: str,
    *,
    minimum: int | None = None,
    maximum: int | None = None,
) -> int:
    """Validate strict integer value (rejecting booleans) and bounds."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ScenarioValidationError(f"{field} must be an integer")
    if minimum is not None and value < minimum:
        raise ScenarioValidationError(f"{field} must be >= {minimum}, got {value}")
    if maximum is not None and value > maximum:
        raise ScenarioValidationError(f"{field} must be <= {maximum}, got {value}")
    return value


def require_float(
    value: object,
    field: str,
    *,
    minimum: float | None = None,
    exclusive_minimum: float | None = None,
    maximum: float | None = None,
) -> float:
    """Validate finite numeric value (rejecting booleans) and bounds."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ScenarioValidationError(f"{field} must be a finite number")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ScenarioValidationError(f"{field} must be finite, got {value}")
    if minimum is not None and numeric < minimum:
        raise ScenarioValidationError(f"{field} must be >= {minimum}, got {numeric}")
    if exclusive_minimum is not None and numeric <= exclusive_minimum:
        raise ScenarioValidationError(
            f"{field} must be > {exclusive_minimum}, got {numeric}"
        )
    if maximum is not None and numeric > maximum:
        raise ScenarioValidationError(f"{field} must be <= {maximum}, got {numeric}")
    return numeric


@dataclass(frozen=True, slots=True)
class TopologyConfig:
    """Spatial cell geometry and node counts (RF-001, CT-001)."""

    radius_m: float
    n_gateways: int
    n_devices: int

    def __post_init__(self) -> None:
        normalized_radius = require_float(
            self.radius_m,
            "topology.radius_m",
            minimum=100.0,
            maximum=10000.0,
        )
        object.__setattr__(self, "radius_m", normalized_radius)
        require_int(self.n_gateways, "topology.n_gateways", minimum=1)
        require_int(self.n_devices, "topology.n_devices", minimum=1)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Self:
        mapping = require_mapping(data, "topology")
        require_keys(
            mapping,
            frozenset({"radius_m", "n_gateways", "n_devices"}),
            frozenset(),
            "topology",
        )
        return cls(
            radius_m=require_float(
                mapping["radius_m"],
                "topology.radius_m",
                minimum=100.0,
                maximum=10000.0,
            ),
            n_gateways=require_int(
                mapping["n_gateways"],
                "topology.n_gateways",
                minimum=1,
            ),
            n_devices=require_int(
                mapping["n_devices"],
                "topology.n_devices",
                minimum=1,
            ),
        )

    def to_dict(self) -> dict[str, float | int]:
        return {
            "radius_m": self.radius_m,
            "n_gateways": self.n_gateways,
            "n_devices": self.n_devices,
        }


@dataclass(frozen=True, slots=True)
class LoraSettings:
    """LoRa PHY/MAC configuration parameters (RF-002, RF-006, RF-007, ADR-004)."""

    region: Region
    n_channels: int
    sf_strategy: SfStrategy
    duty_cycle_enabled: bool
    realistic_channel: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.region, Region):
            raise ScenarioValidationError(f"Unsupported region: {self.region!r}")
        require_int(
            self.n_channels,
            "lora_settings.n_channels",
            minimum=1,
            maximum=8,
        )
        if not isinstance(self.sf_strategy, SfStrategy):
            raise ScenarioValidationError(
                f"Unsupported sf_strategy: {self.sf_strategy!r}"
            )
        require_bool(self.duty_cycle_enabled, "lora_settings.duty_cycle_enabled")
        require_bool(self.realistic_channel, "lora_settings.realistic_channel")

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Self:
        mapping = require_mapping(data, "lora_settings")
        require_keys(
            mapping,
            frozenset({"region", "n_channels", "sf_strategy", "duty_cycle_enabled"}),
            frozenset({"realistic_channel"}),
            "lora_settings",
        )
        raw_region = mapping["region"]
        if not isinstance(raw_region, str):
            raise ScenarioValidationError("lora_settings.region must be a string")
        try:
            region = Region(raw_region)
        except ValueError as exc:
            raise ScenarioValidationError(
                f"Invalid lora_settings.region: {raw_region!r}"
            ) from exc

        raw_strategy = mapping["sf_strategy"]
        if not isinstance(raw_strategy, str):
            raise ScenarioValidationError("lora_settings.sf_strategy must be a string")
        try:
            sf_strategy = SfStrategy(raw_strategy)
        except ValueError as exc:
            raise ScenarioValidationError(
                f"Invalid lora_settings.sf_strategy: {raw_strategy!r}"
            ) from exc

        realistic = (
            require_bool(
                mapping["realistic_channel"],
                "lora_settings.realistic_channel",
            )
            if "realistic_channel" in mapping
            else False
        )
        return cls(
            region=region,
            n_channels=require_int(
                mapping["n_channels"],
                "lora_settings.n_channels",
                minimum=1,
                maximum=8,
            ),
            sf_strategy=sf_strategy,
            duty_cycle_enabled=require_bool(
                mapping["duty_cycle_enabled"],
                "lora_settings.duty_cycle_enabled",
            ),
            realistic_channel=realistic,
        )

    def to_dict(self) -> dict[str, str | int | bool]:
        return {
            "region": self.region.value,
            "n_channels": self.n_channels,
            "sf_strategy": self.sf_strategy.value,
            "duty_cycle_enabled": self.duty_cycle_enabled,
            "realistic_channel": self.realistic_channel,
        }


@dataclass(frozen=True, slots=True)
class TrafficConfig:
    """Periodic application traffic parameters (CT-001)."""

    app_period_s: float
    payload_bytes: int

    def __post_init__(self) -> None:
        normalized_period = require_float(
            self.app_period_s,
            "traffic.app_period_s",
            exclusive_minimum=0.0,
        )
        object.__setattr__(self, "app_period_s", normalized_period)
        require_int(
            self.payload_bytes,
            "traffic.payload_bytes",
            minimum=1,
            maximum=222,
        )

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Self:
        mapping = require_mapping(data, "traffic")
        require_keys(
            mapping,
            frozenset({"app_period_s", "payload_bytes"}),
            frozenset(),
            "traffic",
        )
        return cls(
            app_period_s=require_float(
                mapping["app_period_s"],
                "traffic.app_period_s",
                exclusive_minimum=0.0,
            ),
            payload_bytes=require_int(
                mapping["payload_bytes"],
                "traffic.payload_bytes",
                minimum=1,
                maximum=222,
            ),
        )

    def to_dict(self) -> dict[str, float | int]:
        return {
            "app_period_s": self.app_period_s,
            "payload_bytes": self.payload_bytes,
        }


@dataclass(frozen=True, slots=True)
class StochasticConfig:
    """Stochastic seed and independent replication run control (RF-003, CT-001)."""

    rng_seed: int
    rng_run: int

    def __post_init__(self) -> None:
        require_int(self.rng_seed, "stochastic.rng_seed", minimum=1)
        require_int(self.rng_run, "stochastic.rng_run", minimum=1)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Self:
        mapping = require_mapping(data, "stochastic")
        require_keys(
            mapping,
            frozenset({"rng_seed", "rng_run"}),
            frozenset(),
            "stochastic",
        )
        return cls(
            rng_seed=require_int(mapping["rng_seed"], "stochastic.rng_seed", minimum=1),
            rng_run=require_int(mapping["rng_run"], "stochastic.rng_run", minimum=1),
        )

    def to_dict(self) -> dict[str, int]:
        return {
            "rng_seed": self.rng_seed,
            "rng_run": self.rng_run,
        }


@dataclass(frozen=True, slots=True)
class HostInfo:
    """Execution host provenance metadata (CT-002)."""

    os: str
    cpu_count: int

    def __post_init__(self) -> None:
        if not isinstance(self.os, str) or not self.os.strip():
            raise ScenarioValidationError("host.os must be a non-empty string")
        require_int(self.cpu_count, "host.cpu_count", minimum=1)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Self:
        mapping = require_mapping(data, "host")
        require_keys(
            mapping,
            frozenset({"os", "cpu_count"}),
            frozenset(),
            "host",
        )
        raw_os = mapping["os"]
        if not isinstance(raw_os, str) or not raw_os.strip():
            raise ScenarioValidationError("host.os must be a non-empty string")
        return cls(
            os=raw_os,
            cpu_count=require_int(mapping["cpu_count"], "host.cpu_count", minimum=1),
        )

    def to_dict(self) -> dict[str, str | int]:
        return {
            "os": self.os,
            "cpu_count": self.cpu_count,
        }


_CI_TOLERANCE = 1e-12


@dataclass(frozen=True, slots=True)
class ConfidenceInterval:
    """Student-t parametric confidence interval value object (DOM-02, CA-007)."""

    mean: float
    variance: float
    std_dev: float
    sample_size: int
    confidence_level: float
    t_critical: float
    half_width: float
    lower: float
    upper: float

    def __post_init__(self) -> None:
        for name in ("mean", "lower", "upper"):
            object.__setattr__(
                self, name, require_float(getattr(self, name), f"ci.{name}")
            )
        for name in ("variance", "std_dev", "t_critical", "half_width"):
            object.__setattr__(
                self,
                name,
                require_float(getattr(self, name), f"ci.{name}", minimum=0.0),
            )
        require_int(self.sample_size, "ci.sample_size", minimum=1)
        level = require_float(
            self.confidence_level,
            "ci.confidence_level",
            exclusive_minimum=0.0,
        )
        if level >= 1.0:
            raise ScenarioValidationError(
                f"ci.confidence_level must be < 1.0, got {level}"
            )
        object.__setattr__(self, "confidence_level", level)
        if not (
            self.lower <= self.mean + _CI_TOLERANCE
            and self.mean <= self.upper + _CI_TOLERANCE
        ):
            raise ScenarioValidationError(
                f"ci bounds must satisfy lower <= mean <= upper, got "
                f"[{self.lower}, {self.mean}, {self.upper}]"
            )

    def to_dict(self) -> dict[str, float | int]:
        return {
            "mean": self.mean,
            "variance": self.variance,
            "std_dev": self.std_dev,
            "sample_size": self.sample_size,
            "confidence_level": self.confidence_level,
            "t_critical": self.t_critical,
            "half_width": self.half_width,
            "lower": self.lower,
            "upper": self.upper,
        }
