"""JSON Schema Draft 2020-12 contract validator for CT-001, CT-002, and CT-003."""

import csv
import io
import json
import math
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError

from src.core.domain.entities import NodeRecord, PacketRecord
from src.core.domain.enums import PacketStatus
from src.core.domain.exceptions import ScenarioValidationError

_DEFAULT_SCHEMAS_DIR = Path(__file__).resolve().parents[3] / "configs" / "schemas"


def _load_json_schema(path: Path) -> dict[str, Any]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ScenarioValidationError(
            f"Failed to load JSON schema {path}: {exc}"
        ) from exc
    if not isinstance(raw, dict):
        raise ScenarioValidationError(f"Schema root must be an object: {path}")
    Draft202012Validator.check_schema(raw)
    return raw


class JsonSchemaContractValidator:
    """Validates CT-001 scenarios, CT-002 metadata, and CT-003 CSV payloads."""

    def __init__(self, schemas_dir: Path | None = None) -> None:
        self._schemas_dir = (schemas_dir or _DEFAULT_SCHEMAS_DIR).resolve()
        ct001_schema = _load_json_schema(
            self._schemas_dir / "ct-001-scenario.schema.json"
        )
        ct002_schema = _load_json_schema(
            self._schemas_dir / "ct-002-metadata.schema.json"
        )
        ct003_schema = _load_json_schema(
            self._schemas_dir / "ct-003-metrics.schema.json"
        )

        self._ct001_validator = Draft202012Validator(
            ct001_schema,
            format_checker=Draft202012Validator.FORMAT_CHECKER,
        )
        self._ct002_validator = Draft202012Validator(
            ct002_schema,
            format_checker=Draft202012Validator.FORMAT_CHECKER,
        )
        props = ct003_schema["properties"]
        self._packets_specs: tuple[dict[str, Any], ...] = tuple(
            props["packets_csv"]["const"]
        )
        self._nodes_specs: tuple[dict[str, Any], ...] = tuple(
            props["nodes_csv"]["const"]
        )

    @property
    def schemas_dir(self) -> Path:
        return self._schemas_dir

    def validate_ct001(self, payload: Mapping[str, Any]) -> None:
        """Validate CT-001 JSON Schema and CA-001 warmup < duration invariant."""
        data = dict(payload)
        try:
            self._ct001_validator.validate(data)
        except ValidationError as exc:
            raise ScenarioValidationError(
                f"CT-001 schema validation failed: {exc.message}"
            ) from exc

        warmup = float(data["warmup_seconds"])
        duration = float(data["duration_seconds"])
        if not (math.isfinite(warmup) and math.isfinite(duration)):
            raise ScenarioValidationError("CT-001 duration/warmup must be finite")
        if warmup >= duration:
            raise ScenarioValidationError(
                f"CA-001 violated: warmup_seconds ({warmup}) >= "
                f"duration_seconds ({duration})"
            )

    def validate_ct002(self, payload: Mapping[str, Any]) -> None:
        """Validate CT-002 execution metadata JSON Schema (including date-time)."""
        try:
            self._ct002_validator.validate(dict(payload))
        except ValidationError as exc:
            raise ScenarioValidationError(
                f"CT-002 schema validation failed: {exc.message}"
            ) from exc

    def validate_ct003_csv(
        self,
        packets_bytes: bytes,
        nodes_bytes: bytes,
    ) -> tuple[tuple[PacketRecord, ...], tuple[NodeRecord, ...]]:
        """Validate CT-003 CSV headers, types, nullability, and bounds."""
        packets_rows = self._parse_and_validate_table(
            raw_bytes=packets_bytes,
            specs=self._packets_specs,
            table_name="packets.csv",
        )
        nodes_rows = self._parse_and_validate_table(
            raw_bytes=nodes_bytes,
            specs=self._nodes_specs,
            table_name="nodes.csv",
        )

        packets = tuple(
            PacketRecord(
                timestamp_s=float(row["timestamp_s"]),
                packet_id=int(row["packet_id"]),
                node_id=int(row["node_id"]),
                gateway_id=int(row["gateway_id"]),
                distance_m=float(row["distance_m"]),
                channel_hz=float(row["channel_hz"]),
                spreading_factor=int(row["spreading_factor"]),
                tx_power_dbm=float(row["tx_power_dbm"]),
                rssi_dbm=(
                    float(row["rssi_dbm"]) if row["rssi_dbm"] is not None else None
                ),
                snr_db=(float(row["snr_db"]) if row["snr_db"] is not None else None),
                status=PacketStatus(str(row["status"])),
            )
            for row in packets_rows
        )
        nodes = tuple(
            NodeRecord(
                node_id=int(row["node_id"]),
                distance_m=float(row["distance_m"]),
                sf_initial=int(row["sf_initial"]),
                sf_final=int(row["sf_final"]),
                packets_generated=int(row["packets_generated"]),
                energy_j=float(row["energy_j"]),
            )
            for row in nodes_rows
        )
        return packets, nodes

    def _parse_and_validate_table(
        self,
        *,
        raw_bytes: bytes,
        specs: tuple[dict[str, Any], ...],
        table_name: str,
    ) -> list[dict[str, Any]]:
        try:
            text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ScenarioValidationError(
                f"CT-003 {table_name} is not valid UTF-8"
            ) from exc

        reader = csv.reader(io.StringIO(text, newline=""))
        try:
            header = next(reader)
        except StopIteration as exc:
            raise ScenarioValidationError(
                f"CT-003 {table_name} is empty (missing header)"
            ) from exc

        expected_header = [str(col["name"]) for col in specs]
        if header != expected_header:
            raise ScenarioValidationError(
                f"CT-003 {table_name} header mismatch: expected {expected_header}, "
                f"got {header}"
            )

        parsed_rows: list[dict[str, Any]] = []
        for line_num, row in enumerate(reader, start=2):
            if len(row) != len(specs):
                raise ScenarioValidationError(
                    f"CT-003 {table_name} line {line_num} has {len(row)} columns, "
                    f"expected {len(specs)}"
                )
            record: dict[str, Any] = {}
            for cell, col_spec in zip(row, specs, strict=True):
                col_name = str(col_spec["name"])
                record[col_name] = self._parse_cell(
                    cell=cell,
                    col_spec=col_spec,
                    table_name=table_name,
                    line_num=line_num,
                )
            parsed_rows.append(record)
        return parsed_rows

    @staticmethod
    def _parse_cell(
        *,
        cell: str,
        col_spec: Mapping[str, Any],
        table_name: str,
        line_num: int,
    ) -> float | int | str | None:
        col_name = str(col_spec["name"])
        nullable = bool(col_spec.get("nullable", False))
        if cell == "":
            if nullable:
                return None
            raise ScenarioValidationError(
                f"CT-003 {table_name}:{line_num} non-nullable column "
                f"{col_name!r} is empty"
            )

        col_type = str(col_spec["type"])
        constraints: Mapping[str, Any] = col_spec.get("constraints", {})

        if col_type == "integer":
            try:
                int_val = int(cell)
            except ValueError as exc:
                raise ScenarioValidationError(
                    f"CT-003 {table_name}:{line_num} {col_name!r} invalid integer: "
                    f"{cell!r}"
                ) from exc
            if "minimum" in constraints and int_val < int(constraints["minimum"]):
                raise ScenarioValidationError(
                    f"CT-003 {table_name}:{line_num} {col_name!r}={int_val} < "
                    f"{constraints['minimum']}"
                )
            if "maximum" in constraints and int_val > int(constraints["maximum"]):
                raise ScenarioValidationError(
                    f"CT-003 {table_name}:{line_num} {col_name!r}={int_val} > "
                    f"{constraints['maximum']}"
                )
            return int_val

        if col_type == "number":
            try:
                float_val = float(cell)
            except ValueError as exc:
                raise ScenarioValidationError(
                    f"CT-003 {table_name}:{line_num} {col_name!r} invalid number: "
                    f"{cell!r}"
                ) from exc
            if not math.isfinite(float_val):
                raise ScenarioValidationError(
                    f"CT-003 {table_name}:{line_num} {col_name!r} must be finite"
                )
            if "minimum" in constraints and float_val < float(constraints["minimum"]):
                raise ScenarioValidationError(
                    f"CT-003 {table_name}:{line_num} {col_name!r}={float_val} < "
                    f"{constraints['minimum']}"
                )
            if "maximum" in constraints and float_val > float(constraints["maximum"]):
                raise ScenarioValidationError(
                    f"CT-003 {table_name}:{line_num} {col_name!r}={float_val} > "
                    f"{constraints['maximum']}"
                )
            return float_val

        if col_type == "string":
            allowed = constraints.get("enum")
            if allowed is not None and cell not in allowed:
                raise ScenarioValidationError(
                    f"CT-003 {table_name}:{line_num} {col_name!r}={cell!r} "
                    f"not in {allowed}"
                )
            return cell

        raise ScenarioValidationError(
            f"Unsupported CT-003 column type {col_type!r} for {col_name!r}"
        )
