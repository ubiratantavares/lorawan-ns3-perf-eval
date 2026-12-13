"""Unit tests for FileSystemResultsAdapter and CT-003 validator (RF-005, CA-005)."""

from pathlib import Path

import pytest

from src.adapters.driven import (
    FileSystemResultsAdapter,
    JsonSchemaContractValidator,
    YamlConfigLoader,
    compute_scenario_sha256,
)
from src.core.domain import (
    HostInfo,
    ResultAlreadyExistsError,
    RunMetadata,
    ScenarioSpec,
    ScenarioValidationError,
)
from src.ports.driven import SimulationExecutionOutput

ROOT = Path(__file__).resolve().parents[2]

SAMPLE_PACKETS_CSV = (
    b"timestamp_s,packet_id,node_id,gateway_id,distance_m,channel_hz,"
    b"spreading_factor,tx_power_dbm,rssi_dbm,snr_db,status\n"
    b"612.400000,0,0,0,845.200000,868100000,7,14.000000,-98.300000,6.100000,SUCCESS\n"
    b"633.100000,1,0,-1,845.200000,868100000,12,14.000000,,,DUTY_CYCLE_BLOCKED\n"
)
SAMPLE_NODES_CSV = (
    b"node_id,distance_m,sf_initial,sf_final,packets_generated,energy_j\n"
    b"0,845.200000,7,7,2,0.125000\n"
)


def _sample_scenario_and_output(
    campaign_id: str = "unit_camp",
) -> tuple[ScenarioSpec, SimulationExecutionOutput]:
    validator = JsonSchemaContractValidator()
    loader = YamlConfigLoader(validator=validator)
    scenario = loader.load_scenario(ROOT / "configs" / "default_scenario.yaml")
    packets, nodes = validator.validate_ct003_csv(
        SAMPLE_PACKETS_CSV,
        SAMPLE_NODES_CSV,
    )
    metadata = RunMetadata(
        contract_version="1.0",
        scenario_id=scenario.scenario_id,
        campaign_id=campaign_id,
        rng_seed=scenario.stochastic.rng_seed,
        rng_run=scenario.stochastic.rng_run,
        ns3_version="3.48",
        lorawan_version="0.3.7",
        git_commit="0123456789abcdef0123456789abcdef01234567",
        git_dirty=False,
        scenario_sha256=compute_scenario_sha256(scenario),
        started_at="2026-12-13T18:00:00Z",
        finished_at="2026-12-13T18:00:01Z",
        wall_clock_s=1.0,
        exit_code=0,
        host=HostInfo(os="Linux", cpu_count=4),
    )
    output = SimulationExecutionOutput(
        metadata=metadata,
        packets=packets,
        nodes=nodes,
        raw_packets_csv=SAMPLE_PACKETS_CSV,
        raw_nodes_csv=SAMPLE_NODES_CSV,
    )
    return scenario, output


def test_atomic_save_load_round_trip_and_ca005_no_overwrite(tmp_path: Path) -> None:
    repo = FileSystemResultsAdapter(output_root=tmp_path)
    scenario, output = _sample_scenario_and_output("camp_a")

    assert not repo.exists("camp_a", scenario.scenario_id)
    saved_dir = Path(repo.save_execution("camp_a", scenario, output))
    assert repo.exists("camp_a", scenario.scenario_id)
    assert saved_dir == tmp_path / "camp_a" / scenario.scenario_id

    # Exact byte preservation for CA-002
    assert (saved_dir / "packets.csv").read_bytes() == SAMPLE_PACKETS_CSV
    assert (saved_dir / "nodes.csv").read_bytes() == SAMPLE_NODES_CSV

    loaded = repo.load_run("camp_a", scenario.scenario_id)
    assert loaded.scenario == scenario
    assert loaded.metadata == output.metadata
    assert loaded.packets == output.packets
    assert loaded.nodes == output.nodes

    # CA-005: second write fails without mutating existing bytes
    sentinel = b"sentinel-check"
    with pytest.raises(ResultAlreadyExistsError):
        repo.save_execution(
            "camp_a",
            scenario,
            SimulationExecutionOutput(
                metadata=output.metadata,
                packets=output.packets,
                nodes=output.nodes,
                raw_packets_csv=sentinel,
                raw_nodes_csv=sentinel,
            ),
        )
    assert (saved_dir / "packets.csv").read_bytes() == SAMPLE_PACKETS_CSV
    # Ensure no leftover staging directories remain
    leftover_tmp = [p for p in saved_dir.parent.iterdir() if p.name.startswith(".tmp_")]
    assert leftover_tmp == []


def test_repository_rejects_traversal_and_missing_run(tmp_path: Path) -> None:
    repo = FileSystemResultsAdapter(output_root=tmp_path)
    with pytest.raises(ScenarioValidationError):
        repo.exists("../escape", "s1")

    with pytest.raises(FileNotFoundError):
        repo.load_run("missing_camp", "missing_scen")


def test_ct003_validator_rejects_corrupted_csvs() -> None:
    validator = JsonSchemaContractValidator()

    # Wrong header
    with pytest.raises(ScenarioValidationError):
        validator.validate_ct003_csv(b"wrong,header\n1,2\n", SAMPLE_NODES_CSV)

    # Empty non-nullable column
    bad_null = (
        b"timestamp_s,packet_id,node_id,gateway_id,distance_m,channel_hz,"
        b"spreading_factor,tx_power_dbm,rssi_dbm,snr_db,status\n"
        b"612.4,,0,0,845.2,868100000,7,14,-98.3,6.1,SUCCESS\n"
    )
    with pytest.raises(ScenarioValidationError):
        validator.validate_ct003_csv(bad_null, SAMPLE_NODES_CSV)

    # Out-of-range spreading_factor=15
    bad_sf = (
        b"timestamp_s,packet_id,node_id,gateway_id,distance_m,channel_hz,"
        b"spreading_factor,tx_power_dbm,rssi_dbm,snr_db,status\n"
        b"612.4,0,0,0,845.2,868100000,15,14,-98.3,6.1,SUCCESS\n"
    )
    with pytest.raises(ScenarioValidationError):
        validator.validate_ct003_csv(bad_sf, SAMPLE_NODES_CSV)

    # Invalid status enum
    bad_status = (
        b"timestamp_s,packet_id,node_id,gateway_id,distance_m,channel_hz,"
        b"spreading_factor,tx_power_dbm,rssi_dbm,snr_db,status\n"
        b"612.4,0,0,0,845.2,868100000,7,14,-98.3,6.1,DROPPED_MAGIC\n"
    )
    with pytest.raises(ScenarioValidationError):
        validator.validate_ct003_csv(bad_status, SAMPLE_NODES_CSV)
