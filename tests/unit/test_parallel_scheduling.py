"""Unit tests for physical-core sizing and LPT parallel scheduling (RNF-002)."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

import pytest

from src.adapters.driven import (
    YamlConfigLoader,
    compute_scenario_sha256,
    detect_physical_cpu_count,
    recommend_parallel_workers,
)
from src.adapters.driving import ExperimentOrchestrator
from src.adapters.driving import main as cli_main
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
    TopologyConfig,
    TrafficConfig,
)
from src.core.services import (
    CampaignExpander,
    build_lpt_dispatch_indices,
    estimate_scenario_cost,
)
from src.ports.driven import SimulationExecutionOutput

ROOT = Path(__file__).resolve().parents[2]


class _RecordingRunner:
    def __init__(self) -> None:
        self.dispatched_ids: list[str] = []

    def run_scenario(
        self,
        scenario: ScenarioSpec,
        campaign_id: str,
    ) -> SimulationExecutionOutput:
        self.dispatched_ids.append(scenario.scenario_id)
        pkt = PacketRecord(
            timestamp_s=610.0,
            packet_id=0,
            node_id=0,
            gateway_id=0,
            distance_m=150.0,
            channel_hz=868100000.0,
            spreading_factor=7,
            tx_power_dbm=14.0,
            rssi_dbm=-90.0,
            snr_db=9.0,
            status=PacketStatus.SUCCESS,
        )
        node = NodeRecord(
            node_id=0,
            distance_m=150.0,
            sf_initial=7,
            sf_final=7,
            packets_generated=1,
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
            git_commit="b" * 40,
            git_dirty=False,
            scenario_sha256=compute_scenario_sha256(scenario),
            started_at="2026-12-15T12:00:00Z",
            finished_at="2026-12-15T12:00:01Z",
            wall_clock_s=0.05,
            exit_code=0,
            host=HostInfo(os="Linux", cpu_count=12),
        )
        return SimulationExecutionOutput(
            metadata=meta,
            packets=(pkt,),
            nodes=(node,),
            raw_packets_csv=b"pkt",
            raw_nodes_csv=b"node",
        )


class _SimpleRepo:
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
        self.saved[(campaign_id, scenario.scenario_id)] = SimulationRun(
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
            raise ScenarioValidationError("Scenario mismatch in _SimpleRepo")
        return run.metadata

    def load_run(self, campaign_id: str, scenario_id: str) -> SimulationRun:
        return self.saved[(campaign_id, scenario_id)]


def _write_sysfs_cpu(
    root: Path,
    cpu_index: int,
    *,
    core_id: int,
    pkg_id: int = 0,
    online: int | None = None,
) -> None:
    cpu_dir = root / f"cpu{cpu_index}"
    topo_dir = cpu_dir / "topology"
    topo_dir.mkdir(parents=True)
    (topo_dir / "core_id").write_text(f"{core_id}\n", encoding="utf-8")
    (topo_dir / "physical_package_id").write_text(f"{pkg_id}\n", encoding="utf-8")
    if online is not None:
        (cpu_dir / "online").write_text(f"{online}\n", encoding="utf-8")


def test_detect_physical_cpu_count_hybrid_2p_8e_and_offline_handling(
    tmp_path: Path,
) -> None:
    sysfs = tmp_path / "sys_cpu"
    # Replicate Intel Core i7-1355U: 2 P-cores with SMT (cpu0..3) + 8 E-cores (cpu4..11)
    _write_sysfs_cpu(sysfs, 0, core_id=0, online=None)  # cpu0 without online file
    _write_sysfs_cpu(sysfs, 1, core_id=0, online=1)
    _write_sysfs_cpu(sysfs, 2, core_id=4, online=1)
    _write_sysfs_cpu(sysfs, 3, core_id=4, online=1)
    for idx, core_id in enumerate(range(8, 16), start=4):
        _write_sysfs_cpu(sysfs, idx, core_id=core_id, online=1)
    # Add an offline core entry and a non-cpu directory to ensure filtering works
    _write_sysfs_cpu(sysfs, 12, core_id=99, online=0)
    (sysfs / "cpufreq").mkdir()

    assert detect_physical_cpu_count(sysfs) == 10
    assert detect_physical_cpu_count(tmp_path / "missing_sysfs") >= 1


def test_recommend_parallel_workers_hybrid_smt_and_non_smt() -> None:
    # Hybrid i7-1355U: 10 physical cores (2P+8E), 12 logical threads -> 10 workers
    assert recommend_parallel_workers(logical_cpus=12, physical_cores=10) == 10
    # Symmetric 8C/16T SMT -> 8 workers (1 per physical core)
    assert recommend_parallel_workers(logical_cpus=16, physical_cores=8) == 8
    # Non-SMT 8C/8T -> 7 workers (leaves 1 core for OS / orchestrator)
    assert recommend_parallel_workers(logical_cpus=8, physical_cores=8) == 7
    # Single-CPU environment -> 1 worker
    assert recommend_parallel_workers(logical_cpus=1, physical_cores=1) == 1


def test_lpt_workload_ordering_prioritizes_heavy_n2000_p60_scenarios() -> None:
    loader = YamlConfigLoader()
    camp = loader.load_campaign_dict(
        ROOT / "configs" / "campaigns" / "main_factorial.yaml"
    )
    scenarios = CampaignExpander().expand(camp, include_degenerate=True)
    order = build_lpt_dispatch_indices(scenarios)
    assert len(order) == 1353

    first_dispatched = scenarios[order[0]]
    last_dispatched = scenarios[order[-1]]
    assert first_dispatched.topology.n_devices == 2000
    assert first_dispatched.traffic.app_period_s == 60.0
    assert last_dispatched.topology.n_devices == 1
    assert estimate_scenario_cost(first_dispatched) > estimate_scenario_cost(
        last_dispatched
    )


def test_orchestrator_lpt_dispatches_heaviest_first_and_returns_input_order() -> None:
    base = YamlConfigLoader().load_scenario(ROOT / "configs" / "default_scenario.yaml")
    light = replace(
        base,
        scenario_id="a_light_n10_p600",
        topology=TopologyConfig(radius_m=2000.0, n_gateways=1, n_devices=10),
        lora_settings=LoraSettings(Region.EU868, 3, SfStrategy.DISTANCE, True, False),
        traffic=TrafficConfig(app_period_s=600.0, payload_bytes=20),
    )
    medium = replace(
        base,
        scenario_id="b_medium_n250_p600",
        topology=TopologyConfig(radius_m=2000.0, n_gateways=1, n_devices=250),
        lora_settings=LoraSettings(Region.EU868, 3, SfStrategy.RANDOM, True, False),
        traffic=TrafficConfig(app_period_s=600.0, payload_bytes=20),
    )
    heavy = replace(
        base,
        scenario_id="c_heavy_n2000_p60",
        topology=TopologyConfig(radius_m=6000.0, n_gateways=1, n_devices=2000),
        lora_settings=LoraSettings(Region.EU868, 3, SfStrategy.ADR, False, True),
        traffic=TrafficConfig(app_period_s=60.0, payload_bytes=20),
    )
    batch = (light, medium, heavy)

    # Single-thread pool makes submission order deterministically observable
    runner_lpt = _RecordingRunner()
    orch_lpt = ExperimentOrchestrator(
        runner=runner_lpt,
        repository=_SimpleRepo(),
        executor_factory=lambda _: ThreadPoolExecutor(max_workers=1),
        lpt_scheduling=True,
    )
    metas = orch_lpt.run_campaign(batch, "camp_lpt", max_workers=2)

    # Heavy scenario runs first, light last, yet returned tuple keeps input order
    assert runner_lpt.dispatched_ids == [
        "c_heavy_n2000_p60",
        "b_medium_n250_p600",
        "a_light_n10_p600",
    ]
    assert [m.scenario_id for m in metas] == [s.scenario_id for s in batch]

    # Opting out of LPT preserves FIFO submission order
    runner_fifo = _RecordingRunner()
    orch_fifo = ExperimentOrchestrator(
        runner=runner_fifo,
        repository=_SimpleRepo(),
        executor_factory=lambda _: ThreadPoolExecutor(max_workers=1),
        lpt_scheduling=False,
    )
    orch_fifo.run_campaign(batch, "camp_fifo", max_workers=2)
    assert runner_fifo.dispatched_ids == [s.scenario_id for s in batch]


def test_cli_rejects_negative_workers(capsys: pytest.CaptureFixture[str]) -> None:
    rc = cli_main(
        [
            "run-campaign",
            "--campaign",
            str(ROOT / "configs" / "campaigns" / "main_factorial.yaml"),
            "--workers",
            "-1",
            "--limit",
            "1",
        ]
    )
    assert rc == 1
    assert "--workers must be >= 0" in capsys.readouterr().err
