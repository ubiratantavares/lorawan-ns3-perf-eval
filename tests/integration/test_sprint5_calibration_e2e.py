"""End-to-end Sprint 5 calibration tests with ns-3.48 (CA-003..004, CA-006)."""

from dataclasses import replace
from pathlib import Path

import pytest

from src.adapters.driven import (
    FileSystemResultsAdapter,
    JsonSchemaContractValidator,
    SubprocessNs3Adapter,
    YamlConfigLoader,
)
from src.adapters.driving import ExperimentOrchestrator
from src.adapters.driving import main as cli_main
from src.core.domain import (
    LoraSettings,
    PacketStatus,
    Region,
    SfStrategy,
    TopologyConfig,
    TrafficConfig,
)
from src.core.services import CalibrationAuditor, CampaignExpander, WarmupFilter

ROOT = Path(__file__).resolve().parents[2]
NS3_BIN = (
    ROOT
    / "sim-ns3"
    / "ns-3.48"
    / "build"
    / "scratch"
    / "ns3.48-lorawan-eval-scenario-optimized"
)

pytestmark = pytest.mark.skipif(
    not NS3_BIN.is_file(),
    reason="Compiled ns-3.48 optimized scenario binary not present in workspace",
)


def test_sprint5_degenerate_d_single_ca003_and_d_near_sf7(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = cli_main(
        [
            "run-campaign",
            "--campaign",
            str(ROOT / "configs" / "campaigns" / "main_factorial.yaml"),
            "--campaign-id",
            "e2e_deg",
            "--only-degenerate",
            "--workers",
            "3",
            "--output-root",
            str(tmp_path),
        ]
    )
    assert rc == 0

    rc_audit = cli_main(
        ["audit-calibration", "--campaign-dir", str(tmp_path / "e2e_deg")]
    )
    assert rc_audit == 0
    assert "[SUMMARY] runs=3" in capsys.readouterr().out

    repo = FileSystemResultsAdapter(output_root=tmp_path)
    auditor = CalibrationAuditor()

    d_single = repo.load_run("e2e_deg", "d_single_n1_distance_p600_r01")
    rep_single = auditor.assert_d_single_ca003(d_single)
    assert rep_single.pdr_end_to_end >= 0.99

    d_near = repo.load_run("e2e_deg", "d_near_rad100_n5_distance_p600_r01")
    assert all(0.0 <= n.distance_m <= 100.0 + 1e-6 for n in d_near.nodes)
    assert all(n.sf_initial == 7 and n.sf_final == 7 for n in d_near.nodes)
    assert not any(p.status == PacketStatus.UNDER_SENSITIVITY for p in d_near.packets)

    d_sf12 = repo.load_run("e2e_deg", "d_sf12_n100_fixed_sf12_p600_r01")
    assert all(n.sf_initial == 12 and n.sf_final == 12 for n in d_sf12.nodes)
    assert any(p.status == PacketStatus.COLLISION for p in d_sf12.packets)


def test_sprint5_non_tautological_cpp_toa_bracketing_sf12_pl29(
    tmp_path: Path,
) -> None:
    val = JsonSchemaContractValidator()
    base = YamlConfigLoader(val).load_scenario(
        ROOT / "configs" / "default_scenario.yaml"
    )
    orch = ExperimentOrchestrator(
        runner=SubprocessNs3Adapter(validator=val),
        repository=FileSystemResultsAdapter(output_root=tmp_path, validator=val),
    )
    wf = WarmupFilter()

    s_p80 = replace(
        base,
        scenario_id="e2e_toa_sf12_1ch_p80",
        duration_seconds=600.0,
        warmup_seconds=60.0,
        topology=TopologyConfig(radius_m=500.0, n_gateways=1, n_devices=1),
        lora_settings=LoraSettings(Region.EU868, 1, SfStrategy.FIXED_SF12, True, False),
        traffic=TrafficConfig(app_period_s=80.0, payload_bytes=20),
    )
    s_p165 = replace(
        s_p80,
        scenario_id="e2e_toa_sf12_1ch_p165",
        traffic=TrafficConfig(app_period_s=165.0, payload_bytes=20),
    )

    assert wf.apply(orch.run_single(s_p80, "toa_e2e")).steady_dc_blocked_count > 0
    assert wf.apply(orch.run_single(s_p165, "toa_e2e")).steady_dc_blocked_count == 0


def test_sprint5_adr_convergence_and_ca006_steady_energy_linearity(
    tmp_path: Path,
) -> None:
    val = JsonSchemaContractValidator()
    loader = YamlConfigLoader(val)
    camp = loader.load_campaign_dict(
        ROOT / "configs" / "campaigns" / "main_factorial.yaml"
    )
    specs = {s.scenario_id: s for s in CampaignExpander().expand(camp)}
    orch = ExperimentOrchestrator(
        runner=SubprocessNs3Adapter(validator=val),
        repository=FileSystemResultsAdapter(output_root=tmp_path, validator=val),
    )
    aud = CalibrationAuditor()
    wf = WarmupFilter()

    # ADR convergence >= 80% for N=100 across T_app in {60, 600}s (ADR-003 §1)
    for scen_id in ("fact_n100_adr_p600_r01", "fact_n100_adr_p60_r01"):
        rep = aud.evaluate_run(orch.run_single(specs[scen_id], "adr_e2e"))
        assert rep.nodes_sf_changed_fraction >= 0.80

    # CA-006 steady-state energy invariance to T_warmup and linear scaling in T_eff
    base = loader.load_scenario(ROOT / "configs" / "default_scenario.yaml")
    lora_dist = LoraSettings(Region.EU868, 3, SfStrategy.DISTANCE, True, False)
    traffic_60 = TrafficConfig(app_period_s=60.0, payload_bytes=20)
    s1 = replace(
        base,
        scenario_id="e2e_e_w600_eff1800",
        warmup_seconds=600.0,
        duration_seconds=2400.0,
        lora_settings=lora_dist,
        traffic=traffic_60,
    )
    s2 = replace(
        base,
        scenario_id="e2e_e_w1800_eff1800",
        warmup_seconds=1800.0,
        duration_seconds=3600.0,
        lora_settings=lora_dist,
        traffic=traffic_60,
    )
    s3 = replace(
        base,
        scenario_id="e2e_e_w600_eff3600",
        warmup_seconds=600.0,
        duration_seconds=4200.0,
        lora_settings=lora_dist,
        traffic=traffic_60,
    )
    e1 = wf.apply(orch.run_single(s1, "energy_e2e")).total_steady_energy_j
    e2 = wf.apply(orch.run_single(s2, "energy_e2e")).total_steady_energy_j
    e3 = wf.apply(orch.run_single(s3, "energy_e2e")).total_steady_energy_j

    assert abs(e2 - e1) / e1 < 0.05
    assert 1.90 <= (e3 / e1) <= 2.10
