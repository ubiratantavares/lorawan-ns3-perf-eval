"""Atomic, immutable filesystem persistence adapter for runs (RF-005, CA-005)."""

import json
import os
import re
import shutil
import uuid
from pathlib import Path

from src.adapters.driven.schema_validator import JsonSchemaContractValidator
from src.adapters.driven.subprocess_ns3_adapter import compute_scenario_sha256
from src.core.domain.entities import RunMetadata, ScenarioSpec, SimulationRun
from src.core.domain.exceptions import (
    ResultAlreadyExistsError,
    ScenarioValidationError,
)
from src.ports.driven.simulation_runner import SimulationExecutionOutput

_REPO_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_OUTPUT_ROOT = _REPO_ROOT / "data" / "raw"
_SAFE_SEGMENT_RE = re.compile(r"^[a-zA-Z0-9_-]+$")


def _validate_path_segment(value: str, label: str) -> str:
    if not value or _SAFE_SEGMENT_RE.match(value) is None:
        raise ScenarioValidationError(f"Invalid {label} path segment: {value!r}")
    return value


class FileSystemResultsAdapter:
    """Persists CT-001, CT-002, and CT-003 atomically without overwriting (CA-005)."""

    def __init__(
        self,
        output_root: Path | None = None,
        validator: JsonSchemaContractValidator | None = None,
    ) -> None:
        self._output_root = (output_root or _DEFAULT_OUTPUT_ROOT).resolve()
        self._validator = validator or JsonSchemaContractValidator()

    @property
    def output_root(self) -> Path:
        return self._output_root

    def exists(self, campaign_id: str, scenario_id: str) -> bool:
        """Check whether output directory already exists for campaign/scenario."""
        return self._resolve_target_dir(campaign_id, scenario_id).exists()

    def save_execution(
        self,
        campaign_id: str,
        scenario: ScenarioSpec,
        output: SimulationExecutionOutput,
    ) -> str:
        """Atomically persist scenario, metadata, packets.csv, and nodes.csv."""
        safe_campaign = _validate_path_segment(campaign_id, "campaign_id")
        safe_scenario = _validate_path_segment(scenario.scenario_id, "scenario_id")

        if output.metadata.scenario_id != safe_scenario:
            raise ScenarioValidationError(
                f"Metadata scenario_id {output.metadata.scenario_id!r} does not "
                f"match ScenarioSpec {safe_scenario!r}"
            )
        if output.metadata.campaign_id != safe_campaign:
            raise ScenarioValidationError(
                f"Metadata campaign_id {output.metadata.campaign_id!r} does not "
                f"match requested {safe_campaign!r}"
            )

        scenario_dict = scenario.to_dict()
        metadata_dict = output.metadata.to_dict()
        self._validator.validate_ct001(scenario_dict)
        self._validator.validate_ct002(metadata_dict)

        target_dir = self._output_root / safe_campaign / safe_scenario
        if target_dir.exists():
            raise ResultAlreadyExistsError(
                f"CA-005: output directory already exists and cannot be "
                f"overwritten: {target_dir}"
            )

        campaign_dir = target_dir.parent
        campaign_dir.mkdir(parents=True, exist_ok=True)
        staging_dir = (
            campaign_dir / f".tmp_{safe_scenario}_{os.getpid()}_{uuid.uuid4().hex}"
        )
        staging_dir.mkdir(parents=False, exist_ok=False)

        try:
            (staging_dir / "scenario.json").write_text(
                json.dumps(scenario_dict, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            (staging_dir / "metadata.json").write_text(
                json.dumps(metadata_dict, indent=2) + "\n",
                encoding="utf-8",
            )
            (staging_dir / "packets.csv").write_bytes(output.raw_packets_csv)
            (staging_dir / "nodes.csv").write_bytes(output.raw_nodes_csv)

            if target_dir.exists():
                raise ResultAlreadyExistsError(
                    f"CA-005: output directory already exists and cannot be "
                    f"overwritten: {target_dir}"
                )
            try:
                staging_dir.rename(target_dir)
            except OSError as exc:
                if target_dir.exists():
                    raise ResultAlreadyExistsError(
                        f"CA-005: concurrent write detected for existing "
                        f"output directory: {target_dir}"
                    ) from exc
                raise
        finally:
            if staging_dir.exists():
                shutil.rmtree(staging_dir, ignore_errors=True)

        return str(target_dir)

    def load_metadata(
        self,
        campaign_id: str,
        scenario_id: str,
        *,
        expected_scenario: ScenarioSpec | None = None,
    ) -> RunMetadata:
        """Validate persisted CT-001/CT-002, SHA-256 parity, and non-empty CSVs."""
        target_dir = self._resolve_target_dir(campaign_id, scenario_id)
        if not target_dir.is_dir():
            raise FileNotFoundError(
                f"Persisted simulation run directory not found: {target_dir}"
            )

        scenario, metadata = self._load_and_validate_scenario_and_metadata(
            target_dir=target_dir,
            campaign_id=campaign_id,
            scenario_id=scenario_id,
        )
        if metadata.exit_code != 0:
            raise ScenarioValidationError(
                f"Persisted run in {target_dir} has non-zero "
                f"exit_code={metadata.exit_code}"
            )

        if expected_scenario is not None:
            expected_sha = compute_scenario_sha256(expected_scenario)
            if (
                metadata.scenario_sha256 != expected_sha
                or scenario != expected_scenario
            ):
                raise ScenarioValidationError(
                    f"Persisted scenario in {target_dir} diverges from expected "
                    f"ScenarioSpec: persisted_sha={metadata.scenario_sha256}, "
                    f"expected_sha={expected_sha}"
                )

        for csv_name in ("packets.csv", "nodes.csv"):
            csv_path = target_dir / csv_name
            if not csv_path.is_file() or csv_path.stat().st_size <= 0:
                raise ScenarioValidationError(
                    f"Missing or empty CT-003 artifact {csv_path} in {target_dir}"
                )

        return metadata

    def load_run(self, campaign_id: str, scenario_id: str) -> SimulationRun:
        """Load and validate a persisted SimulationRun (CT-001 + CT-002 + CT-003)."""
        target_dir = self._resolve_target_dir(campaign_id, scenario_id)
        if not target_dir.is_dir():
            raise FileNotFoundError(
                f"Persisted simulation run directory not found: {target_dir}"
            )

        scenario, metadata = self._load_and_validate_scenario_and_metadata(
            target_dir=target_dir,
            campaign_id=campaign_id,
            scenario_id=scenario_id,
        )

        packets_path = target_dir / "packets.csv"
        nodes_path = target_dir / "nodes.csv"
        try:
            packets_bytes = packets_path.read_bytes()
            nodes_bytes = nodes_path.read_bytes()
        except OSError as exc:
            raise ScenarioValidationError(
                f"Failed to read CT-003 CSV artifacts in {target_dir}: {exc}"
            ) from exc

        packets, nodes = self._validator.validate_ct003_csv(
            packets_bytes,
            nodes_bytes,
        )

        return SimulationRun(
            scenario=scenario,
            metadata=metadata,
            packets=packets,
            nodes=nodes,
        )

    def _load_and_validate_scenario_and_metadata(
        self,
        *,
        target_dir: Path,
        campaign_id: str,
        scenario_id: str,
    ) -> tuple[ScenarioSpec, RunMetadata]:
        scenario_raw = self._read_json_object(target_dir / "scenario.json")
        metadata_raw = self._read_json_object(target_dir / "metadata.json")
        self._validator.validate_ct001(scenario_raw)
        self._validator.validate_ct002(metadata_raw)

        scenario = ScenarioSpec.from_dict(scenario_raw)
        metadata = RunMetadata.from_dict(metadata_raw)

        if scenario.scenario_id != scenario_id:
            raise ScenarioValidationError(
                f"Persisted scenario.json scenario_id {scenario.scenario_id!r} "
                f"does not match directory {scenario_id!r}"
            )
        if metadata.scenario_id != scenario_id:
            raise ScenarioValidationError(
                f"Persisted metadata.json scenario_id {metadata.scenario_id!r} "
                f"does not match directory {scenario_id!r}"
            )
        if metadata.campaign_id != campaign_id:
            raise ScenarioValidationError(
                f"Persisted metadata.json campaign_id {metadata.campaign_id!r} "
                f"does not match requested {campaign_id!r}"
            )

        persisted_sha = compute_scenario_sha256(scenario)
        if metadata.scenario_sha256 != persisted_sha:
            raise ScenarioValidationError(
                f"Persisted scenario_sha256 mismatch in {target_dir}: "
                f"metadata={metadata.scenario_sha256}, scenario={persisted_sha}"
            )

        return scenario, metadata

    def _resolve_target_dir(self, campaign_id: str, scenario_id: str) -> Path:
        safe_campaign = _validate_path_segment(campaign_id, "campaign_id")
        safe_scenario = _validate_path_segment(scenario_id, "scenario_id")
        return self._output_root / safe_campaign / safe_scenario

    @staticmethod
    def _read_json_object(path: Path) -> dict[str, object]:
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ScenarioValidationError(
                f"Failed to read JSON file {path}: {exc}"
            ) from exc
        if not isinstance(loaded, dict):
            raise ScenarioValidationError(f"JSON root in {path} must be an object")
        return loaded
