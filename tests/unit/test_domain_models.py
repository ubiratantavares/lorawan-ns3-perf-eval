"""Unit tests for pure domain entities and invariants (DOM-01..03, CA-001)."""

from pathlib import Path
from typing import Any

import pytest
import yaml

from src.core.domain import (
    HostInfo,
    LoraSettings,
    NodeRecord,
    PacketRecord,
    PacketStatus,
    Region,
    RunMetadata,
    ScenarioSpec,
    ScenarioValidationError,
    SfStrategy,
    SimulationRun,
    StochasticConfig,
    TopologyConfig,
    TrafficConfig,
)

ROOT = Path(__file__).resolve().parents[2]


def _default_dict() -> dict[str, Any]:
    raw = yaml.safe_load(
        (ROOT / "configs" / "default_scenario.yaml").read_text(encoding="utf-8")
    )
    assert isinstance(raw, dict)
    return raw


def _valid_metadata_dict() -> dict[str, Any]:
    return {
        "contract_version": "1.0",
        "scenario_id": "base_n100_adr_p600_r01",
        "campaign_id": "main_factorial",
        "rng_seed": 1,
        "rng_run": 1,
        "ns3_version": "3.48",
        "lorawan_version": "0.3.7",
        "git_commit": "a" * 40,
        "git_dirty": False,
        "scenario_sha256": "b" * 64,
        "started_at": "2026-12-13T17:00:00Z",
        "finished_at": "2026-12-13T17:00:02Z",
        "wall_clock_s": 2.0,
        "exit_code": 0,
        "host": {"os": "Linux-x86_64", "cpu_count": 8},
    }


def test_scenario_spec_round_trip_default_yaml() -> None:
    raw = _default_dict()
    spec = ScenarioSpec.from_dict(raw)
    assert spec.scenario_id == "base_n100_adr_p600_r01"
    assert spec.lora_settings.region == Region.EU868
    assert spec.lora_settings.sf_strategy == SfStrategy.ADR
    reloaded = ScenarioSpec.from_dict(spec.to_dict())
    assert reloaded == spec


@pytest.mark.parametrize(
    ("warmup", "duration"),
    [
        (600.0, 600.0),
        (700.0, 600.0),
        (-1.0, 600.0),
        (0.0, 0.0),
    ],
)
def test_ca001_rejects_warmup_greater_or_equal_duration(
    warmup: float,
    duration: float,
) -> None:
    raw = _default_dict()
    raw["warmup_seconds"] = warmup
    raw["duration_seconds"] = duration
    with pytest.raises(ScenarioValidationError):
        ScenarioSpec.from_dict(raw)


@pytest.mark.parametrize(
    ("section", "field", "bad_value"),
    [
        ("topology", "radius_m", 99.9),
        ("topology", "radius_m", 10000.1),
        ("topology", "radius_m", float("nan")),
        ("topology", "n_gateways", 0),
        ("topology", "n_devices", True),
        ("lora_settings", "n_channels", 0),
        ("lora_settings", "n_channels", 9),
        ("lora_settings", "region", "US915"),
        ("lora_settings", "sf_strategy", "UNKNOWN"),
        ("lora_settings", "duty_cycle_enabled", "true"),
        ("traffic", "app_period_s", 0),
        ("traffic", "payload_bytes", 0),
        ("traffic", "payload_bytes", 223),
        ("stochastic", "rng_seed", 0),
        ("stochastic", "rng_run", False),
    ],
)
def test_scenario_spec_rejects_out_of_range_and_wrong_types(
    section: str,
    field: str,
    bad_value: Any,
) -> None:
    raw = _default_dict()
    raw[section][field] = bad_value
    with pytest.raises(ScenarioValidationError):
        ScenarioSpec.from_dict(raw)


def test_scenario_spec_rejects_extra_fields_and_bad_id() -> None:
    raw = _default_dict()
    raw["extra_key"] = 1
    with pytest.raises(ScenarioValidationError):
        ScenarioSpec.from_dict(raw)

    raw2 = _default_dict()
    raw2["scenario_id"] = "Invalid Uppercase!"
    with pytest.raises(ScenarioValidationError):
        ScenarioSpec.from_dict(raw2)

    raw3 = _default_dict()
    raw3["contract_version"] = "2.0"
    with pytest.raises(ScenarioValidationError):
        ScenarioSpec.from_dict(raw3)


def test_run_metadata_round_trip_and_validation() -> None:
    meta = RunMetadata.from_dict(_valid_metadata_dict())
    assert meta.host == HostInfo(os="Linux-x86_64", cpu_count=8)
    assert RunMetadata.from_dict(meta.to_dict()) == meta

    no_host_raw = _valid_metadata_dict()
    del no_host_raw["host"]
    meta_no_host = RunMetadata.from_dict(no_host_raw)
    assert meta_no_host.host is None
    assert "host" not in meta_no_host.to_dict()

    for key, bad in [
        ("ns3_version", "3.47"),
        ("lorawan_version", "0.3.6"),
        ("git_commit", "xyz"),
        ("scenario_sha256", "1234"),
        ("started_at", "not-a-timestamp"),
        ("wall_clock_s", -0.5),
    ]:
        broken = _valid_metadata_dict()
        broken[key] = bad
        with pytest.raises(ScenarioValidationError):
            RunMetadata.from_dict(broken)


def test_packet_node_and_simulation_run_entities() -> None:
    spec = ScenarioSpec.from_dict(_default_dict())
    meta = RunMetadata.from_dict(_valid_metadata_dict())
    pkt = PacketRecord(
        timestamp_s=610.0,
        packet_id=0,
        node_id=0,
        gateway_id=0,
        distance_m=120.5,
        channel_hz=868100000.0,
        spreading_factor=7,
        tx_power_dbm=14.0,
        rssi_dbm=-95.0,
        snr_db=8.5,
        status=PacketStatus.SUCCESS,
    )
    node = NodeRecord(
        node_id=0,
        distance_m=120.5,
        sf_initial=7,
        sf_final=7,
        packets_generated=1,
        energy_j=0.05,
    )
    run = SimulationRun(scenario=spec, metadata=meta, packets=(pkt,), nodes=(node,))
    assert len(run.packets) == 1 and len(run.nodes) == 1

    with pytest.raises(ScenarioValidationError):
        PacketRecord(
            timestamp_s=1.0,
            packet_id=0,
            node_id=0,
            gateway_id=-2,
            distance_m=10.0,
            channel_hz=868100000.0,
            spreading_factor=7,
            tx_power_dbm=14.0,
            rssi_dbm=None,
            snr_db=None,
            status=PacketStatus.DUTY_CYCLE_BLOCKED,
        )

    with pytest.raises(ScenarioValidationError):
        NodeRecord(
            node_id=0,
            distance_m=10.0,
            sf_initial=6,
            sf_final=7,
            packets_generated=1,
            energy_j=0.1,
        )

    with pytest.raises(ScenarioValidationError):
        HostInfo(os="", cpu_count=1)

    assert TopologyConfig(radius_m=500, n_gateways=1, n_devices=10).radius_m == 500.0
    assert (
        LoraSettings.from_dict(
            {
                "region": "EU868",
                "n_channels": 3,
                "sf_strategy": "RANDOM",
                "duty_cycle_enabled": False,
            }
        ).realistic_channel
        is False
    )
    assert TrafficConfig(app_period_s=60, payload_bytes=20).app_period_s == 60.0
    assert StochasticConfig(rng_seed=1, rng_run=2).rng_run == 2
