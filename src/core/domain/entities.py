"""Domain entities corresponding to contracts CT-001, CT-002, and CT-003 (DOM-01)."""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Self

from src.core.domain.enums import PacketStatus
from src.core.domain.exceptions import ScenarioValidationError
from src.core.domain.value_objects import (
    HostInfo,
    LoraSettings,
    StochasticConfig,
    TopologyConfig,
    TrafficConfig,
    require_bool,
    require_float,
    require_int,
    require_keys,
    require_mapping,
)

_SCENARIO_ID_RE = re.compile(r"^[a-z0-9_-]+$")
_GIT_COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_RFC3339_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$"
)


def _require_str(
    value: object,
    field: str,
    *,
    pattern: re.Pattern[str] | None = None,
) -> str:
    if not isinstance(value, str) or not value:
        raise ScenarioValidationError(f"{field} must be a non-empty string")
    if pattern is not None and pattern.match(value) is None:
        raise ScenarioValidationError(f"{field} failed pattern check: {value!r}")
    return value


@dataclass(frozen=True, slots=True)
class ScenarioSpec:
    """Validated CT-001 simulation scenario specification (CA-001)."""

    contract_version: str
    scenario_id: str
    duration_seconds: float
    warmup_seconds: float
    topology: TopologyConfig
    lora_settings: LoraSettings
    traffic: TrafficConfig
    stochastic: StochasticConfig

    def __post_init__(self) -> None:
        if self.contract_version != "1.0":
            raise ScenarioValidationError(
                f"Unsupported contract_version: {self.contract_version!r}"
            )
        _require_str(self.scenario_id, "scenario_id", pattern=_SCENARIO_ID_RE)
        duration = require_float(
            self.duration_seconds,
            "duration_seconds",
            exclusive_minimum=0.0,
        )
        warmup = require_float(
            self.warmup_seconds,
            "warmup_seconds",
            minimum=0.0,
        )
        if warmup >= duration:
            raise ScenarioValidationError(
                f"CA-001 violated: warmup_seconds ({warmup}) must be < "
                f"duration_seconds ({duration})"
            )
        object.__setattr__(self, "duration_seconds", duration)
        object.__setattr__(self, "warmup_seconds", warmup)
        if not isinstance(self.topology, TopologyConfig):
            raise ScenarioValidationError("topology must be TopologyConfig")
        if not isinstance(self.lora_settings, LoraSettings):
            raise ScenarioValidationError("lora_settings must be LoraSettings")
        if not isinstance(self.traffic, TrafficConfig):
            raise ScenarioValidationError("traffic must be TrafficConfig")
        if not isinstance(self.stochastic, StochasticConfig):
            raise ScenarioValidationError("stochastic must be StochasticConfig")

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Self:
        mapping = require_mapping(data, "scenario")
        require_keys(
            mapping,
            frozenset(
                {
                    "contract_version",
                    "scenario_id",
                    "duration_seconds",
                    "warmup_seconds",
                    "topology",
                    "lora_settings",
                    "traffic",
                    "stochastic",
                }
            ),
            frozenset(),
            "scenario",
        )
        return cls(
            contract_version=_require_str(
                mapping["contract_version"],
                "contract_version",
            ),
            scenario_id=_require_str(
                mapping["scenario_id"],
                "scenario_id",
                pattern=_SCENARIO_ID_RE,
            ),
            duration_seconds=require_float(
                mapping["duration_seconds"],
                "duration_seconds",
                exclusive_minimum=0.0,
            ),
            warmup_seconds=require_float(
                mapping["warmup_seconds"],
                "warmup_seconds",
                minimum=0.0,
            ),
            topology=TopologyConfig.from_dict(mapping["topology"]),
            lora_settings=LoraSettings.from_dict(mapping["lora_settings"]),
            traffic=TrafficConfig.from_dict(mapping["traffic"]),
            stochastic=StochasticConfig.from_dict(mapping["stochastic"]),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "contract_version": self.contract_version,
            "scenario_id": self.scenario_id,
            "duration_seconds": self.duration_seconds,
            "warmup_seconds": self.warmup_seconds,
            "topology": self.topology.to_dict(),
            "lora_settings": self.lora_settings.to_dict(),
            "traffic": self.traffic.to_dict(),
            "stochastic": self.stochastic.to_dict(),
        }


@dataclass(frozen=True, slots=True)
class RunMetadata:
    """Validated CT-002 execution provenance metadata."""

    contract_version: str
    scenario_id: str
    campaign_id: str
    rng_seed: int
    rng_run: int
    ns3_version: str
    lorawan_version: str
    git_commit: str
    git_dirty: bool
    scenario_sha256: str
    started_at: str
    finished_at: str
    wall_clock_s: float
    exit_code: int
    host: HostInfo | None = None

    def __post_init__(self) -> None:
        if self.contract_version != "1.0":
            raise ScenarioValidationError(
                f"Unsupported metadata contract_version: {self.contract_version!r}"
            )
        _require_str(self.scenario_id, "scenario_id")
        _require_str(self.campaign_id, "campaign_id")
        require_int(self.rng_seed, "rng_seed", minimum=1)
        require_int(self.rng_run, "rng_run", minimum=1)
        if self.ns3_version != "3.48":
            raise ScenarioValidationError(
                f"Unsupported ns3_version: {self.ns3_version!r}"
            )
        if self.lorawan_version != "0.3.7":
            raise ScenarioValidationError(
                f"Unsupported lorawan_version: {self.lorawan_version!r}"
            )
        _require_str(self.git_commit, "git_commit", pattern=_GIT_COMMIT_RE)
        require_bool(self.git_dirty, "git_dirty")
        _require_str(self.scenario_sha256, "scenario_sha256", pattern=_SHA256_RE)
        _require_str(self.started_at, "started_at", pattern=_RFC3339_RE)
        _require_str(self.finished_at, "finished_at", pattern=_RFC3339_RE)
        wall = require_float(self.wall_clock_s, "wall_clock_s", minimum=0.0)
        object.__setattr__(self, "wall_clock_s", wall)
        require_int(self.exit_code, "exit_code")
        if self.host is not None and not isinstance(self.host, HostInfo):
            raise ScenarioValidationError("host must be HostInfo or None")

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Self:
        mapping = require_mapping(data, "metadata")
        require_keys(
            mapping,
            frozenset(
                {
                    "contract_version",
                    "scenario_id",
                    "campaign_id",
                    "rng_seed",
                    "rng_run",
                    "ns3_version",
                    "lorawan_version",
                    "git_commit",
                    "git_dirty",
                    "scenario_sha256",
                    "started_at",
                    "finished_at",
                    "wall_clock_s",
                    "exit_code",
                }
            ),
            frozenset({"host"}),
            "metadata",
        )
        host = (
            HostInfo.from_dict(mapping["host"])
            if "host" in mapping and mapping["host"] is not None
            else None
        )
        return cls(
            contract_version=_require_str(
                mapping["contract_version"],
                "contract_version",
            ),
            scenario_id=_require_str(mapping["scenario_id"], "scenario_id"),
            campaign_id=_require_str(mapping["campaign_id"], "campaign_id"),
            rng_seed=require_int(mapping["rng_seed"], "rng_seed", minimum=1),
            rng_run=require_int(mapping["rng_run"], "rng_run", minimum=1),
            ns3_version=_require_str(mapping["ns3_version"], "ns3_version"),
            lorawan_version=_require_str(mapping["lorawan_version"], "lorawan_version"),
            git_commit=_require_str(
                mapping["git_commit"],
                "git_commit",
                pattern=_GIT_COMMIT_RE,
            ),
            git_dirty=require_bool(mapping["git_dirty"], "git_dirty"),
            scenario_sha256=_require_str(
                mapping["scenario_sha256"],
                "scenario_sha256",
                pattern=_SHA256_RE,
            ),
            started_at=_require_str(
                mapping["started_at"],
                "started_at",
                pattern=_RFC3339_RE,
            ),
            finished_at=_require_str(
                mapping["finished_at"],
                "finished_at",
                pattern=_RFC3339_RE,
            ),
            wall_clock_s=require_float(
                mapping["wall_clock_s"],
                "wall_clock_s",
                minimum=0.0,
            ),
            exit_code=require_int(mapping["exit_code"], "exit_code"),
            host=host,
        )

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "contract_version": self.contract_version,
            "scenario_id": self.scenario_id,
            "campaign_id": self.campaign_id,
            "rng_seed": self.rng_seed,
            "rng_run": self.rng_run,
            "ns3_version": self.ns3_version,
            "lorawan_version": self.lorawan_version,
            "git_commit": self.git_commit,
            "git_dirty": self.git_dirty,
            "scenario_sha256": self.scenario_sha256,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "wall_clock_s": self.wall_clock_s,
            "exit_code": self.exit_code,
        }
        if self.host is not None:
            payload["host"] = self.host.to_dict()
        return payload


@dataclass(frozen=True, slots=True)
class PacketRecord:
    """Single row of CT-003 packets.csv."""

    timestamp_s: float
    packet_id: int
    node_id: int
    gateway_id: int
    distance_m: float
    channel_hz: float
    spreading_factor: int
    tx_power_dbm: float
    rssi_dbm: float | None
    snr_db: float | None
    status: PacketStatus

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "timestamp_s",
            require_float(self.timestamp_s, "timestamp_s", minimum=0.0),
        )
        require_int(self.packet_id, "packet_id", minimum=0)
        require_int(self.node_id, "node_id", minimum=0)
        require_int(self.gateway_id, "gateway_id", minimum=-1)
        object.__setattr__(
            self,
            "distance_m",
            require_float(self.distance_m, "distance_m", minimum=0.0),
        )
        object.__setattr__(
            self,
            "channel_hz",
            require_float(self.channel_hz, "channel_hz"),
        )
        require_int(
            self.spreading_factor,
            "spreading_factor",
            minimum=7,
            maximum=12,
        )
        object.__setattr__(
            self,
            "tx_power_dbm",
            require_float(self.tx_power_dbm, "tx_power_dbm"),
        )
        if self.rssi_dbm is not None:
            object.__setattr__(
                self,
                "rssi_dbm",
                require_float(self.rssi_dbm, "rssi_dbm"),
            )
        if self.snr_db is not None:
            object.__setattr__(
                self,
                "snr_db",
                require_float(self.snr_db, "snr_db"),
            )
        if not isinstance(self.status, PacketStatus):
            raise ScenarioValidationError(f"Invalid PacketStatus: {self.status!r}")


@dataclass(frozen=True, slots=True)
class NodeRecord:
    """Single row of CT-003 nodes.csv."""

    node_id: int
    distance_m: float
    sf_initial: int
    sf_final: int
    packets_generated: int
    energy_j: float

    def __post_init__(self) -> None:
        require_int(self.node_id, "node_id", minimum=0)
        object.__setattr__(
            self,
            "distance_m",
            require_float(self.distance_m, "distance_m", minimum=0.0),
        )
        require_int(self.sf_initial, "sf_initial", minimum=7, maximum=12)
        require_int(self.sf_final, "sf_final", minimum=7, maximum=12)
        require_int(self.packets_generated, "packets_generated", minimum=0)
        object.__setattr__(
            self,
            "energy_j",
            require_float(self.energy_j, "energy_j", minimum=0.0),
        )


@dataclass(frozen=True, slots=True)
class SimulationRun:
    """Complete simulation run aggregate (CT-001 + CT-002 + CT-003, DOM-01)."""

    scenario: ScenarioSpec
    metadata: RunMetadata
    packets: tuple[PacketRecord, ...]
    nodes: tuple[NodeRecord, ...]
