"""Unit tests for CampaignExpander against main_factorial.yaml (RF-008, CT-001)."""

from pathlib import Path
from typing import Any

import pytest
import yaml

from src.adapters.driven.schema_validator import JsonSchemaContractValidator
from src.core.domain.enums import SfStrategy
from src.core.domain.exceptions import ScenarioValidationError
from src.core.services.campaign_expander import CampaignExpander

ROOT = Path(__file__).resolve().parents[2]


def _load_main_campaign() -> dict[str, Any]:
    raw = yaml.safe_load(
        (ROOT / "configs" / "campaigns" / "main_factorial.yaml").read_text(
            encoding="utf-8"
        )
    )
    assert isinstance(raw, dict)
    return raw


def test_main_factorial_expands_1350_unique_ct001_scenarios() -> None:
    campaign = _load_main_campaign()
    expander = CampaignExpander()
    validator = JsonSchemaContractValidator()

    assert expander.extract_campaign_id(campaign) == "main_factorial"
    blocks = expander.expand_by_block(campaign, include_degenerate=False)
    assert set(blocks.keys()) == {"factors", "E-DC", "E-R"}
    assert len(blocks["factors"]) == 900
    assert len(blocks["E-DC"]) == 150
    assert len(blocks["E-R"]) == 300

    all_scenarios = expander.expand(campaign, include_degenerate=False)
    assert len(all_scenarios) == 1350
    scenario_ids = [s.scenario_id for s in all_scenarios]
    assert len(set(scenario_ids)) == 1350

    assert scenario_ids[0] == "fact_n100_random_p60_r01"
    assert blocks["E-DC"][0].scenario_id == "edc_n100_adr_p60_nodc_r01"
    assert blocks["E-DC"][0].lora_settings.duty_cycle_enabled is False
    assert blocks["E-R"][0].scenario_id == "er_rad6000_n100_distance_p600_r01"
    assert blocks["E-R"][0].topology.radius_m == 6000.0

    for spec in all_scenarios:
        validator.validate_ct001(spec.to_dict())


def test_expand_degenerate_tests_matches_adr002() -> None:
    campaign = _load_main_campaign()
    expander = CampaignExpander()
    validator = JsonSchemaContractValidator()

    degenerate = expander.expand_degenerate(campaign)
    assert len(degenerate) == 3
    ids = [s.scenario_id for s in degenerate]
    assert ids == [
        "d_sf12_n100_fixed_sf12_p600_r01",
        "d_single_n1_distance_p600_r01",
        "d_near_rad100_n5_distance_p600_r01",
    ]
    assert degenerate[0].lora_settings.sf_strategy == SfStrategy.FIXED_SF12
    assert degenerate[1].topology.n_devices == 1
    assert degenerate[2].topology.radius_m == 100.0

    for spec in degenerate:
        validator.validate_ct001(spec.to_dict())

    with_deg = expander.expand(campaign, include_degenerate=True)
    assert len(with_deg) == 1353
    assert len({s.scenario_id for s in with_deg}) == 1353


def test_campaign_expander_rejects_malformed_configs() -> None:
    expander = CampaignExpander()

    bad_version = _load_main_campaign()
    bad_version["contract_version"] = "9.9"
    with pytest.raises(ScenarioValidationError):
        expander.expand(bad_version)

    bad_id = _load_main_campaign()
    bad_id["campaign_id"] = "INVALID ID!"
    with pytest.raises(ScenarioValidationError):
        expander.extract_campaign_id(bad_id)

    bad_factor_ref = _load_main_campaign()
    bad_factor_ref["complementary"] = [{"id": "E-BAD", "vary": ["non_existent_factor"]}]
    with pytest.raises(ScenarioValidationError):
        expander.expand(bad_factor_ref)
