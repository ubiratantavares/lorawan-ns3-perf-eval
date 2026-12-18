"""Unit tests for ExperimentOrchestrator, SubprocessNs3Adapter flags, and CLI."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

import pytest

from src.adapters.driven import (
    SubprocessNs3Adapter,
    YamlConfigLoader,
    compute_scenario_sha256,
)
from src.adapters.driving import ExperimentOrchestrator
from src.adapters.driving import main as cli_main
from src.core.domain import (
    HostInfo,
    NodeRecord,
    PacketConservationError,
    PacketRecord,
    PacketStatus,
    ResultAlreadyExistsError,
    RunMetadata,
    ScenarioSpec,
    ScenarioValidationError,
    SimulationExecutionError,
    SimulationRun,
)
from src.ports.driven import (
    INs3SimulationRunner,
    IResultsRepository,
    SimulationExecutionOutput,
)
from src.ports.driving import IExperimentOrchestrator

ROOT = Path(__file__).resolve().parents[2]


class _InMemoryRunner:
    def __init__(self, *, break_conservation: bool = False) -> None:
        self.calls: list[str] = []
        self._break_conservation = break_conservation

    def run_scenario(
        self,
        scenario: ScenarioSpec,
        campaign_id: str,
    ) -> SimulationExecutionOutput:
        self.calls.append(scenario.scenario_id)
        pkt = PacketRecord(
            timestamp_s=610.0,
            packet_id=0,
            node_id=0,
            gateway_id=0,
            distance_m=200.0,
            channel_hz=868100000.0,
            spreading_factor=7,
            tx_power_dbm=14.0,
            rssi_dbm=-90.0,
            snr_db=9.0,
            status=PacketStatus.SUCCESS,
        )
        node = NodeRecord(
            node_id=0,
            distance_m=200.0,
            sf_initial=7,
            sf_final=7,
            packets_generated=99 if self._break_conservation else 1,
            energy_j=0.01,
        )
        meta = RunMetadata(
            contract_version="1.0",
            scenario_id=scenario.scenario_id,
            campaign_id=campaign_id,
            rng_seed=scenario.stochastic.rng_seed,
            rng_run=scenario.stochastic.rng_run,
            ns3_version="3.48",
            lorawan_version="0.3.7",
            git_commit="a" * 40,
            git_dirty=False,
            scenario_sha256=compute_scenario_sha256(scenario),
            started_at="2026-12-13T18:00:00Z",
            finished_at="2026-12-13T18:00:01Z",
            wall_clock_s=0.1,
            exit_code=0,
            host=HostInfo(os="Linux", cpu_count=4),
        )
        return SimulationExecutionOutput(
            metadata=meta,
            packets=(pkt,),
            nodes=(node,),
            raw_packets_csv=b"pkt",
            raw_nodes_csv=b"node",
        )


class _InMemoryRepo:
    def __init__(self) -> None:
        self.saved: dict[tuple[str, str], SimulationRun] = {}

    def exists(self, campaign_id: str, scenario_id: str) -> bool:
        return (campaign_id, scenario_id) in self.saved

    def save_execution(
        self,
        campaign_id: str,
        scenario: ScenarioSpec,
        output: SimulationExecutionOutput,
    ) -> str:
        key = (campaign_id, scenario.scenario_id)
        if key in self.saved:
            raise ResultAlreadyExistsError(f"Duplicate: {key}")
        self.saved[key] = SimulationRun(
            scenario=scenario,
            metadata=output.metadata,
            packets=output.packets,
            nodes=output.nodes,
        )
        return f"mem://{campaign_id}/{scenario.scenario_id}"

    def load_metadata(
        self,
        campaign_id: str,
        scenario_id: str,
        *,
        expected_scenario: ScenarioSpec | None = None,
    ) -> RunMetadata:
        run = self.saved[(campaign_id, scenario_id)]
        if expected_scenario is not None and run.scenario != expected_scenario:
            raise ScenarioValidationError("Scenario mismatch in _InMemoryRepo")
        return run.metadata

    def load_run(self, campaign_id: str, scenario_id: str) -> SimulationRun:
        return self.saved[(campaign_id, scenario_id)]


def _base_scenario() -> ScenarioSpec:
    return YamlConfigLoader().load_scenario(ROOT / "configs" / "default_scenario.yaml")


def test_orchestrator_protocol_conformance_and_fail_fast_ca005() -> None:
    runner = _InMemoryRunner()
    repo = _InMemoryRepo()
    orch = ExperimentOrchestrator(runner=runner, repository=repo)

    assert isinstance(runner, INs3SimulationRunner)
    assert isinstance(repo, IResultsRepository)
    assert isinstance(orch, IExperimentOrchestrator)

    base = _base_scenario()
    run = orch.run_single(base, "camp1")
    assert run.metadata.scenario_id == base.scenario_id
    assert runner.calls == [base.scenario_id]

    # Second run fails BEFORE calling runner again (fail-fast CA-005)
    with pytest.raises(ResultAlreadyExistsError):
        orch.run_single(base, "camp1")
    assert runner.calls == [base.scenario_id]


def test_orchestrator_aborts_persistence_when_ca004_fails() -> None:
    runner = _InMemoryRunner(break_conservation=True)
    repo = _InMemoryRepo()
    orch = ExperimentOrchestrator(runner=runner, repository=repo)

    with pytest.raises(PacketConservationError):
        orch.run_single(_base_scenario(), "camp_broken")
    assert len(repo.saved) == 0


def test_orchestrator_parallel_sliding_window_preserves_order() -> None:
    runner = _InMemoryRunner()
    repo = _InMemoryRepo()
    orch = ExperimentOrchestrator(
        runner=runner,
        repository=repo,
        executor_factory=lambda workers: ThreadPoolExecutor(max_workers=workers),
    )

    base = _base_scenario()
    batch = [replace(base, scenario_id=f"scen_{idx:02d}") for idx in range(5)]
    metas = orch.run_campaign(batch, "camp_parallel", max_workers=2)
    assert [m.scenario_id for m in metas] == [s.scenario_id for s in batch]
    assert len(repo.saved) == 5
    assert orch.run_campaign((), "camp_parallel", max_workers=2) == ()


def test_subprocess_ns3_adapter_cli_flag_mapping_and_missing_binary(
    tmp_path: Path,
) -> None:
    missing_bin = tmp_path / "nonexistent-ns3-bin"
    adapter = SubprocessNs3Adapter(
        binary_path=missing_bin,
        git_commit="f" * 40,
        git_dirty=False,
        host=HostInfo(os="Linux", cpu_count=2),
    )
    spec = _base_scenario()
    flags = adapter.build_cli_args(spec, tmp_path / "out")
    assert f"--scenarioId={spec.scenario_id}" in flags
    assert "--dutyCycleEnabled=true" in flags
    assert "--realisticChannel=false" in flags
    assert "--nChannels=3" in flags
    assert "--rngSeed=1" in flags
    assert "--rngRun=1" in flags

    with pytest.raises(SimulationExecutionError, match="not found"):
        adapter.run_scenario(spec, "camp_err")


def test_cli_validate_campaign_and_error_exit_code(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    rc = cli_main(
        [
            "validate-campaign",
            "--campaign",
            str(ROOT / "configs" / "campaigns" / "main_factorial.yaml"),
            "--include-degenerate",
        ]
    )
    assert rc == 0
    captured = capsys.readouterr()
    assert "factors=900" in captured.out
    assert "E-DC=150" in captured.out
    assert "E-R=300" in captured.out
    assert "degenerate_tests=3" in captured.out
    assert "total=1353" in captured.out

    # Missing file returns exit code 1 with [ERROR] in stderr
    rc_err = cli_main(
        [
            "validate-campaign",
            "--campaign",
            str(tmp_path / "missing.yaml"),
        ]
    )
    assert rc_err == 1
    assert "[ERROR]" in capsys.readouterr().err
