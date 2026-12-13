"""YAML configuration loader for CT-001 scenarios and experimental campaigns."""

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml

from src.adapters.driven.schema_validator import JsonSchemaContractValidator
from src.core.domain.entities import ScenarioSpec
from src.core.domain.exceptions import ScenarioValidationError


class YamlConfigLoader:
    """Loads and validates YAML scenarios and campaign definitions."""

    def __init__(
        self,
        validator: JsonSchemaContractValidator | None = None,
    ) -> None:
        self._validator = validator or JsonSchemaContractValidator()

    def load_scenario(self, path: Path) -> ScenarioSpec:
        """Load a single CT-001 YAML scenario file and validate it (CA-001)."""
        mapping = self._read_yaml_mapping(path)
        self._validator.validate_ct001(mapping)
        return ScenarioSpec.from_dict(mapping)

    def load_campaign_dict(self, path: Path) -> dict[str, Any]:
        """Load a campaign YAML definition into a dictionary for CampaignExpander."""
        return self._read_yaml_mapping(path)

    @staticmethod
    def _read_yaml_mapping(path: Path) -> dict[str, Any]:
        try:
            content = path.read_text(encoding="utf-8")
        except OSError as exc:
            raise ScenarioValidationError(
                f"Cannot read YAML file {path}: {exc}"
            ) from exc

        try:
            loaded = yaml.safe_load(content)
        except yaml.YAMLError as exc:
            raise ScenarioValidationError(f"Malformed YAML in {path}: {exc}") from exc

        if not isinstance(loaded, Mapping):
            raise ScenarioValidationError(f"YAML root in {path} must be a mapping")
        result: dict[str, Any] = {}
        for key, value in loaded.items():
            if not isinstance(key, str):
                raise ScenarioValidationError(
                    f"YAML mapping keys in {path} must be strings"
                )
            result[key] = value
        return result
