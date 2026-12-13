"""Pure factorial and complementary campaign expansion service (RF-008, RNF-007)."""

import itertools
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from src.core.domain.entities import ScenarioSpec
from src.core.domain.exceptions import ScenarioValidationError
from src.core.domain.value_objects import require_int, require_keys, require_mapping

_CAMPAIGN_ID_RE = re.compile(r"^[a-z0-9_-]+$")


@dataclass(frozen=True, slots=True)
class _FactorSpec:
    name: str
    path: str
    levels: tuple[Any, ...]


def _deep_copy_scenario_dict(source: Mapping[str, Any]) -> dict[str, Any]:
    copied: dict[str, Any] = {}
    for key, value in source.items():
        if isinstance(value, Mapping):
            copied[str(key)] = _deep_copy_scenario_dict(value)
        elif isinstance(value, list):
            copied[str(key)] = list(value)
        else:
            copied[str(key)] = value
    return copied


def _set_dot_path(target: dict[str, Any], dot_path: str, value: Any) -> None:
    parts = [part.strip() for part in dot_path.split(".") if part.strip()]
    if len(parts) < 2:
        raise ScenarioValidationError(f"Invalid parameter dot-path: {dot_path!r}")
    cursor: dict[str, Any] = target
    for segment in parts[:-1]:
        child = cursor.get(segment)
        if child is None:
            next_dict: dict[str, Any] = {}
            cursor[segment] = next_dict
            cursor = next_dict
        elif isinstance(child, dict):
            cursor = child
        else:
            raise ScenarioValidationError(
                f"Cannot traverse non-dict segment {segment!r} in {dot_path!r}"
            )
    cursor[parts[-1]] = value


def _format_number_token(value: float | int) -> str:
    numeric = float(value)
    if numeric.is_integer():
        return str(int(numeric))
    return str(numeric).replace(".", "p")


def _build_scenario_id(
    prefix: str,
    raw_scenario: Mapping[str, Any],
    base_radius_m: float,
    rng_run: int,
) -> str:
    topology = require_mapping(raw_scenario.get("topology"), "topology")
    lora = require_mapping(raw_scenario.get("lora_settings"), "lora_settings")
    traffic = require_mapping(raw_scenario.get("traffic"), "traffic")

    radius_m = float(topology["radius_m"])
    n_devices = int(topology["n_devices"])
    sf_strategy = str(lora["sf_strategy"]).lower()
    duty_cycle_enabled = bool(lora["duty_cycle_enabled"])
    app_period_s = float(traffic["app_period_s"])

    tokens: list[str] = [prefix]
    if radius_m != base_radius_m:
        tokens.append(f"rad{_format_number_token(radius_m)}")
    tokens.append(f"n{n_devices}")
    tokens.append(sf_strategy)
    tokens.append(f"p{_format_number_token(app_period_s)}")
    if not duty_cycle_enabled:
        tokens.append("nodc")
    tokens.append(f"r{rng_run:02d}")
    return "_".join(tokens)


def _parse_factors(raw_factors: object) -> tuple[_FactorSpec, ...]:
    if (
        not isinstance(raw_factors, Sequence)
        or isinstance(raw_factors, (str, bytes))
        or len(raw_factors) == 0
    ):
        raise ScenarioValidationError("factors must be a non-empty sequence")
    parsed: list[_FactorSpec] = []
    seen_names: set[str] = set()
    for idx, item in enumerate(raw_factors):
        mapping = require_mapping(item, f"factors[{idx}]")
        require_keys(
            mapping,
            frozenset({"name", "path", "levels"}),
            frozenset(),
            f"factors[{idx}]",
        )
        name = mapping["name"]
        path = mapping["path"]
        levels = mapping["levels"]
        if not isinstance(name, str) or not name.strip():
            raise ScenarioValidationError(
                f"factors[{idx}].name must be a non-empty string"
            )
        if name in seen_names:
            raise ScenarioValidationError(f"Duplicate factor name: {name!r}")
        if not isinstance(path, str) or "." not in path:
            raise ScenarioValidationError(f"factors[{idx}].path must be a dotted path")
        if (
            not isinstance(levels, Sequence)
            or isinstance(levels, (str, bytes))
            or len(levels) == 0
        ):
            raise ScenarioValidationError(
                f"factors[{idx}].levels must be a non-empty list"
            )
        seen_names.add(name)
        parsed.append(_FactorSpec(name=name, path=path, levels=tuple(levels)))
    return tuple(parsed)


def _parse_stochastic_range(raw_stochastic: object) -> tuple[int, int, int]:
    stoch = require_mapping(raw_stochastic, "stochastic")
    require_keys(
        stoch,
        frozenset({"rng_seed", "rng_runs"}),
        frozenset(),
        "stochastic",
    )
    rng_seed = require_int(stoch["rng_seed"], "stochastic.rng_seed", minimum=1)
    runs = require_mapping(stoch["rng_runs"], "stochastic.rng_runs")
    require_keys(
        runs,
        frozenset({"first", "last"}),
        frozenset(),
        "stochastic.rng_runs",
    )
    first_run = require_int(runs["first"], "stochastic.rng_runs.first", minimum=1)
    last_run = require_int(runs["last"], "stochastic.rng_runs.last", minimum=first_run)
    return rng_seed, first_run, last_run


class CampaignExpander:
    """Pure service that expands YAML campaign matrices into CT-001 ScenarioSpecs."""

    def extract_campaign_id(self, campaign: Mapping[str, Any]) -> str:
        """Extract and validate campaign_id from a raw campaign mapping."""
        mapping = require_mapping(campaign, "campaign")
        raw_id = mapping.get("campaign_id")
        if not isinstance(raw_id, str) or _CAMPAIGN_ID_RE.match(raw_id) is None:
            raise ScenarioValidationError(f"Invalid or missing campaign_id: {raw_id!r}")
        return raw_id

    def expand_by_block(
        self,
        campaign: Mapping[str, Any],
        *,
        include_degenerate: bool = False,
    ) -> dict[str, tuple[ScenarioSpec, ...]]:
        """Expand campaign grouped by experimental block name."""
        mapping = require_mapping(campaign, "campaign")
        require_keys(
            mapping,
            frozenset(
                {
                    "campaign_id",
                    "contract_version",
                    "base_scenario",
                    "stochastic",
                    "factors",
                }
            ),
            frozenset({"complementary", "degenerate_tests"}),
            "campaign",
        )
        self.extract_campaign_id(mapping)
        contract_version = mapping["contract_version"]
        if contract_version != "1.0":
            raise ScenarioValidationError(
                f"Unsupported campaign contract_version: {contract_version!r}"
            )

        base_scenario = require_mapping(mapping["base_scenario"], "base_scenario")
        base_topology = require_mapping(
            base_scenario.get("topology"),
            "base_scenario.topology",
        )
        if "radius_m" not in base_topology:
            raise ScenarioValidationError("base_scenario.topology.radius_m is required")
        base_radius_m = float(base_topology["radius_m"])

        rng_seed, first_run, last_run = _parse_stochastic_range(mapping["stochastic"])
        factors = _parse_factors(mapping["factors"])
        factors_by_name = {factor.name: factor for factor in factors}

        blocks: dict[str, tuple[ScenarioSpec, ...]] = {}
        seen_ids: set[str] = set()

        blocks["factors"] = self._expand_full_factorial(
            base_scenario=base_scenario,
            base_radius_m=base_radius_m,
            factors=factors,
            rng_seed=rng_seed,
            first_run=first_run,
            last_run=last_run,
            seen_ids=seen_ids,
        )

        raw_comp = mapping.get("complementary", ())
        if not isinstance(raw_comp, Sequence) or isinstance(raw_comp, (str, bytes)):
            raise ScenarioValidationError("complementary must be a sequence")
        for idx, block in enumerate(raw_comp):
            block_id, block_scenarios = self._expand_complementary_block(
                block=require_mapping(block, f"complementary[{idx}]"),
                index=idx,
                base_scenario=base_scenario,
                base_radius_m=base_radius_m,
                factors_by_name=factors_by_name,
                rng_seed=rng_seed,
                first_run=first_run,
                last_run=last_run,
                seen_ids=seen_ids,
            )
            if block_id in blocks:
                raise ScenarioValidationError(
                    f"Duplicate campaign block id: {block_id!r}"
                )
            blocks[block_id] = block_scenarios

        if include_degenerate:
            blocks["degenerate_tests"] = self._expand_degenerate_block(
                raw_degenerate=mapping.get("degenerate_tests", ()),
                base_scenario=base_scenario,
                base_radius_m=base_radius_m,
                rng_seed=rng_seed,
                rng_run=first_run,
                seen_ids=seen_ids,
            )

        return blocks

    def expand(
        self,
        campaign: Mapping[str, Any],
        *,
        include_degenerate: bool = False,
    ) -> tuple[ScenarioSpec, ...]:
        """Expand campaign into a flat tuple of unique ScenarioSpecs."""
        blocks = self.expand_by_block(campaign, include_degenerate=include_degenerate)
        flattened: list[ScenarioSpec] = []
        for scenarios in blocks.values():
            flattened.extend(scenarios)
        return tuple(flattened)

    def expand_degenerate(
        self,
        campaign: Mapping[str, Any],
    ) -> tuple[ScenarioSpec, ...]:
        """Expand only the degenerate validation tests (D-SF12, D-SINGLE, D-NEAR)."""
        mapping = require_mapping(campaign, "campaign")
        self.extract_campaign_id(mapping)
        if mapping.get("contract_version") != "1.0":
            ver = mapping.get("contract_version")
            raise ScenarioValidationError(
                f"Unsupported campaign contract_version: {ver!r}"
            )
        base_scenario = require_mapping(mapping.get("base_scenario"), "base_scenario")
        base_topology = require_mapping(
            base_scenario.get("topology"),
            "base_scenario.topology",
        )
        if "radius_m" not in base_topology:
            raise ScenarioValidationError("base_scenario.topology.radius_m is required")
        base_radius_m = float(base_topology["radius_m"])
        rng_seed, first_run, _ = _parse_stochastic_range(mapping.get("stochastic"))
        seen_ids: set[str] = set()
        return self._expand_degenerate_block(
            raw_degenerate=mapping.get("degenerate_tests", ()),
            base_scenario=base_scenario,
            base_radius_m=base_radius_m,
            rng_seed=rng_seed,
            rng_run=first_run,
            seen_ids=seen_ids,
        )

    def _expand_full_factorial(
        self,
        *,
        base_scenario: Mapping[str, Any],
        base_radius_m: float,
        factors: tuple[_FactorSpec, ...],
        rng_seed: int,
        first_run: int,
        last_run: int,
        seen_ids: set[str],
    ) -> tuple[ScenarioSpec, ...]:
        results: list[ScenarioSpec] = []
        level_lists = [factor.levels for factor in factors]
        for combination in itertools.product(*level_lists):
            for rng_run in range(first_run, last_run + 1):
                raw = _deep_copy_scenario_dict(base_scenario)
                for factor, value in zip(factors, combination, strict=True):
                    _set_dot_path(raw, factor.path, value)
                raw["contract_version"] = "1.0"
                raw["stochastic"] = {"rng_seed": rng_seed, "rng_run": rng_run}
                raw["scenario_id"] = _build_scenario_id(
                    "fact",
                    raw,
                    base_radius_m,
                    rng_run,
                )
                spec = ScenarioSpec.from_dict(raw)
                self._register_unique_id(spec.scenario_id, seen_ids)
                results.append(spec)
        return tuple(results)

    def _expand_complementary_block(
        self,
        *,
        block: Mapping[str, Any],
        index: int,
        base_scenario: Mapping[str, Any],
        base_radius_m: float,
        factors_by_name: Mapping[str, _FactorSpec],
        rng_seed: int,
        first_run: int,
        last_run: int,
        seen_ids: set[str],
    ) -> tuple[str, tuple[ScenarioSpec, ...]]:
        context = f"complementary[{index}]"
        require_keys(
            block,
            frozenset({"id"}),
            frozenset({"overrides", "vary", "levels"}),
            context,
        )
        block_id = block["id"]
        if not isinstance(block_id, str) or not block_id.strip():
            raise ScenarioValidationError(f"{context}.id must be a non-empty string")
        prefix = re.sub(r"[^a-z0-9]+", "", block_id.lower())
        if not prefix:
            raise ScenarioValidationError(
                f"{context}.id produces empty slug: {block_id!r}"
            )

        overrides = require_mapping(block.get("overrides", {}), f"{context}.overrides")
        raw_vary = block.get("vary", ())
        if not isinstance(raw_vary, Sequence) or isinstance(raw_vary, (str, bytes)):
            raise ScenarioValidationError(f"{context}.vary must be a sequence of names")
        raw_levels = require_mapping(block.get("levels", {}), f"{context}.levels")

        varied_names: list[str] = []
        for factor_name in raw_vary:
            if not isinstance(factor_name, str) or factor_name not in factors_by_name:
                raise ScenarioValidationError(
                    f"{context}.vary references unknown factor {factor_name!r}"
                )
            if factor_name not in varied_names:
                varied_names.append(factor_name)

        for factor_name in raw_levels:
            if factor_name not in factors_by_name:
                raise ScenarioValidationError(
                    f"{context}.levels references unknown factor {factor_name!r}"
                )
            if factor_name not in varied_names:
                varied_names.append(factor_name)

        varied_specs: list[tuple[str, tuple[Any, ...]]] = []
        for factor_name in varied_names:
            factor = factors_by_name[factor_name]
            if factor_name in raw_levels:
                custom = raw_levels[factor_name]
                if (
                    not isinstance(custom, Sequence)
                    or isinstance(custom, (str, bytes))
                    or len(custom) == 0
                ):
                    raise ScenarioValidationError(
                        f"{context}.levels[{factor_name!r}] must be non-empty"
                    )
                varied_specs.append((factor.path, tuple(custom)))
            else:
                varied_specs.append((factor.path, factor.levels))

        results: list[ScenarioSpec] = []
        paths = [item[0] for item in varied_specs]
        level_tuples = [item[1] for item in varied_specs]
        for combination in itertools.product(*level_tuples):
            for rng_run in range(first_run, last_run + 1):
                raw = _deep_copy_scenario_dict(base_scenario)
                for dot_path, value in overrides.items():
                    _set_dot_path(raw, dot_path, value)
                for dot_path, value in zip(paths, combination, strict=True):
                    _set_dot_path(raw, dot_path, value)
                raw["contract_version"] = "1.0"
                raw["stochastic"] = {"rng_seed": rng_seed, "rng_run": rng_run}
                raw["scenario_id"] = _build_scenario_id(
                    prefix,
                    raw,
                    base_radius_m,
                    rng_run,
                )
                spec = ScenarioSpec.from_dict(raw)
                self._register_unique_id(spec.scenario_id, seen_ids)
                results.append(spec)
        return block_id, tuple(results)

    def _expand_degenerate_block(
        self,
        *,
        raw_degenerate: object,
        base_scenario: Mapping[str, Any],
        base_radius_m: float,
        rng_seed: int,
        rng_run: int,
        seen_ids: set[str],
    ) -> tuple[ScenarioSpec, ...]:
        if (
            not isinstance(raw_degenerate, Sequence)
            or isinstance(raw_degenerate, (str, bytes))
            or len(raw_degenerate) == 0
        ):
            raise ScenarioValidationError(
                "degenerate_tests must be a non-empty sequence"
            )
        results: list[ScenarioSpec] = []
        for idx, item in enumerate(raw_degenerate):
            context = f"degenerate_tests[{idx}]"
            entry = require_mapping(item, context)
            require_keys(
                entry,
                frozenset({"id", "overrides"}),
                frozenset(),
                context,
            )
            test_id = entry["id"]
            if not isinstance(test_id, str) or not test_id.strip():
                raise ScenarioValidationError(
                    f"{context}.id must be a non-empty string"
                )
            prefix = re.sub(r"[^a-z0-9]+", "_", test_id.lower()).strip("_")
            if not prefix:
                raise ScenarioValidationError(
                    f"{context}.id produces empty slug: {test_id!r}"
                )
            overrides = require_mapping(entry["overrides"], f"{context}.overrides")
            raw = _deep_copy_scenario_dict(base_scenario)
            for dot_path, value in overrides.items():
                _set_dot_path(raw, dot_path, value)
            raw["contract_version"] = "1.0"
            raw["stochastic"] = {"rng_seed": rng_seed, "rng_run": rng_run}
            raw["scenario_id"] = _build_scenario_id(
                prefix,
                raw,
                base_radius_m,
                rng_run,
            )
            spec = ScenarioSpec.from_dict(raw)
            self._register_unique_id(spec.scenario_id, seen_ids)
            results.append(spec)
        return tuple(results)

    @staticmethod
    def _register_unique_id(scenario_id: str, seen_ids: set[str]) -> None:
        if scenario_id in seen_ids:
            raise ScenarioValidationError(
                f"Duplicate scenario_id generated in campaign: {scenario_id!r}"
            )
        seen_ids.add(scenario_id)
