"""End-to-end integration tests with compiled ns3.48-lorawan-eval-scenario-optimized."""

import hashlib
import json
from pathlib import Path

import pytest

from src.adapters.driven import (
    FileSystemResultsAdapter,
    JsonSchemaContractValidator,
    SubprocessNs3Adapter,
)
from src.adapters.driving import ExperimentOrchestrator
from src.adapters.driving import main as cli_main
from src.core.domain import (
    LoraSettings,
    PacketStatus,
    Region,
    ResultAlreadyExistsError,
    ScenarioSpec,
    ScenarioValidationError,
    SfStrategy,
    StochasticConfig,
    TopologyConfig,
    TrafficConfig,
)

ROOT = Path(__file__).resolve().parents[2]
NS3_BINARY = (
    ROOT
    / "sim-ns3"
    / "ns-3.48"
    / "build"
    / "scratch"
    / "ns3.48-lorawan-eval-scenario-optimized"
)

pytestmark = pytest.mark.skipif(
    not NS3_BINARY.is_file(),
    reason="Compiled ns3.48-lorawan-eval-scenario-optimized binary not present",
)


def _short_sf12_dc_scenario(
    scenario_id: str = "e2e_sf12_dc_r01",
    rng_run: int = 1,
) -> ScenarioSpec:
    return ScenarioSpec(
        contract_version="1.0",
        scenario_id=scenario_id,
        duration_seconds=360.0,
        warmup_seconds=60.0,
        topology=TopologyConfig(radius_m=2000.0, n_gateways=1, n_devices=20),
        lora_settings=LoraSettings(
            region=Region.EU868,
            n_channels=3,
            sf_strategy=SfStrategy.FIXED_SF12,
            duty_cycle_enabled=True,
            realistic_channel=False,
        ),
        traffic=TrafficConfig(app_period_s=60.0, payload_bytes=20),
        stochastic=StochasticConfig(rng_seed=1, rng_run=rng_run),
    )


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_e2e_ct002_ct003_ca004_ca005_and_ca002_reproducibility(
    tmp_path: Path,
) -> None:
    validator = JsonSchemaContractValidator()
    runner = SubprocessNs3Adapter(binary_path=NS3_BINARY, validator=validator)
    repo = FileSystemResultsAdapter(output_root=tmp_path, validator=validator)
    orch = ExperimentOrchestrator(runner=runner, repository=repo)

    scenario = _short_sf12_dc_scenario()
    run1 = orch.run_single(scenario, campaign_id="e2e_run_a")

    out_a = tmp_path / "e2e_run_a" / scenario.scenario_id
    metadata_raw = json.loads((out_a / "metadata.json").read_text(encoding="utf-8"))
    validator.validate_ct002(metadata_raw)

    # Confirm DUTY_CYCLE_BLOCKED occurred under FIXED_SF12 + 60s period
    blocked = [p for p in run1.packets if p.status == PacketStatus.DUTY_CYCLE_BLOCKED]
    assert len(blocked) > 0
    assert all(
        p.gateway_id == -1 and p.rssi_dbm is None and p.snr_db is None for p in blocked
    )

    # CA-005: re-running on the same campaign_id is rejected
    with pytest.raises(ResultAlreadyExistsError):
        orch.run_single(scenario, campaign_id="e2e_run_a")

    # CA-002: identical CT-001 produces byte-identical packets.csv & nodes.csv
    orch.run_single(scenario, campaign_id="e2e_run_b")
    out_b = tmp_path / "e2e_run_b" / scenario.scenario_id
    assert _sha256_file(out_a / "packets.csv") == _sha256_file(out_b / "packets.csv")
    assert _sha256_file(out_a / "nodes.csv") == _sha256_file(out_b / "nodes.csv")

    # Reload via repository
    reloaded = repo.load_run("e2e_run_a", scenario.scenario_id)
    assert reloaded.scenario == scenario
    assert len(reloaded.packets) == len(run1.packets)


def test_e2e_cli_parallel_degenerate_and_run_scenario(tmp_path: Path) -> None:
    # Parallel execution with ProcessPoolExecutor (workers=2) on 3 degenerate tests
    rc_camp = cli_main(
        [
            "run-campaign",
            "--campaign",
            str(ROOT / "configs" / "campaigns" / "main_factorial.yaml"),
            "--campaign-id",
            "e2e_deg_parallel",
            "--only-degenerate",
            "--workers",
            "2",
            "--output-root",
            str(tmp_path),
            "--ns3-binary",
            str(NS3_BINARY),
        ]
    )
    assert rc_camp == 0

    for scen_id in (
        "d_sf12_n100_fixed_sf12_p600_r01",
        "d_single_n1_distance_p600_r01",
        "d_near_rad100_n5_distance_p600_r01",
    ):
        run_dir = tmp_path / "e2e_deg_parallel" / scen_id
        assert (run_dir / "metadata.json").is_file()
        assert (run_dir / "packets.csv").is_file()
        assert (run_dir / "nodes.csv").is_file()

    # Duplicate run-campaign blocked by CA-005 -> exit code 1
    rc_dup = cli_main(
        [
            "run-campaign",
            "--campaign",
            str(ROOT / "configs" / "campaigns" / "main_factorial.yaml"),
            "--campaign-id",
            "e2e_deg_parallel",
            "--only-degenerate",
            "--workers",
            "2",
            "--output-root",
            str(tmp_path),
            "--ns3-binary",
            str(NS3_BINARY),
        ]
    )
    assert rc_dup == 1

    # CA-001 rejection via CLI on invalid scenario YAML (warmup == duration)
    bad_yaml = tmp_path / "bad_ca001.yaml"
    bad_yaml.write_text(
        (ROOT / "configs" / "default_scenario.yaml")
        .read_text(encoding="utf-8")
        .replace("warmup_seconds: 3000", "warmup_seconds: 6600"),
        encoding="utf-8",
    )
    with pytest.raises(ScenarioValidationError):
        ScenarioSpec.from_dict({"contract_version": "1.0"})
    rc_bad = cli_main(
        [
            "run-scenario",
            "--scenario",
            str(bad_yaml),
            "--campaign-id",
            "e2e_bad",
            "--output-root",
            str(tmp_path),
        ]
    )
    assert rc_bad == 1

    # Single scenario execution via CLI using default_scenario.yaml
    rc_single = cli_main(
        [
            "run-scenario",
            "--scenario",
            str(ROOT / "configs" / "default_scenario.yaml"),
            "--campaign-id",
            "e2e_single_cli",
            "--output-root",
            str(tmp_path),
            "--ns3-binary",
            str(NS3_BINARY),
        ]
    )
    assert rc_single == 0
    assert (
        tmp_path / "e2e_single_cli" / "base_n100_adr_p600_r01" / "metadata.json"
    ).is_file()

    # Sequential run-campaign (--workers 1 --limit 1)
    rc_seq = cli_main(
        [
            "run-campaign",
            "--campaign",
            str(ROOT / "configs" / "campaigns" / "main_factorial.yaml"),
            "--campaign-id",
            "e2e_seq_limit1",
            "--only-degenerate",
            "--limit",
            "1",
            "--workers",
            "1",
            "--output-root",
            str(tmp_path),
            "--ns3-binary",
            str(NS3_BINARY),
        ]
    )
    assert rc_seq == 0
