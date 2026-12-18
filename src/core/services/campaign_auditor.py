"""Pure campaign completeness and CT-002 provenance auditing service (RNF-007)."""

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from types import MappingProxyType
from typing import Any

from src.core.domain.entities import RunMetadata, ScenarioSpec
from src.core.domain.exceptions import CampaignAuditError
from src.core.domain.value_objects import require_bool, require_float, require_int

_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def _require_sha256(value: object, field: str) -> str:
    if not isinstance(value, str) or _SHA256_RE.match(value) is None:
        raise CampaignAuditError(f"{field} must be a 64-char lowercase hex SHA-256")
    return value


def _parse_rfc3339_timestamp(raw: str, *, field: str, scenario_id: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError as exc:
        raise CampaignAuditError(
            f"Invalid ISO-8601/RFC-3339 {field} in {scenario_id!r}: {raw!r}"
        ) from exc
    if parsed.tzinfo is None:
        raise CampaignAuditError(
            f"Timezone-naive {field} in {scenario_id!r} is not allowed: {raw!r}"
        )
    return parsed


@dataclass(frozen=True, slots=True)
class AuditedRunDigest:
    """Lightweight per-run audit digest safe for IPC in O(max_workers) RAM."""

    scenario: ScenarioSpec
    metadata: RunMetadata
    node_count: int
    disk_bytes: int
    packets_sha256: str
    nodes_sha256: str

    def __post_init__(self) -> None:
        if not isinstance(self.scenario, ScenarioSpec):
            raise CampaignAuditError("scenario must be a ScenarioSpec instance")
        if not isinstance(self.metadata, RunMetadata):
            raise CampaignAuditError("metadata must be a RunMetadata instance")
        require_int(self.node_count, "node_count", minimum=0)
        require_int(self.disk_bytes, "disk_bytes", minimum=0)
        _require_sha256(self.packets_sha256, "packets_sha256")
        _require_sha256(self.nodes_sha256, "nodes_sha256")


@dataclass(frozen=True, slots=True)
class BlockAuditStats:
    """Aggregated execution time and storage metrics for one campaign block."""

    block_id: str
    runs: int
    sum_wall_clock_s: float
    mean_wall_clock_s: float
    max_wall_clock_s: float
    disk_bytes: int

    def __post_init__(self) -> None:
        if not isinstance(self.block_id, str) or not self.block_id.strip():
            raise CampaignAuditError("block_id must be a non-empty string")
        require_int(self.runs, "runs", minimum=0)
        object.__setattr__(
            self,
            "sum_wall_clock_s",
            require_float(self.sum_wall_clock_s, "sum_wall_clock_s", minimum=0.0),
        )
        object.__setattr__(
            self,
            "mean_wall_clock_s",
            require_float(self.mean_wall_clock_s, "mean_wall_clock_s", minimum=0.0),
        )
        object.__setattr__(
            self,
            "max_wall_clock_s",
            require_float(self.max_wall_clock_s, "max_wall_clock_s", minimum=0.0),
        )
        require_int(self.disk_bytes, "disk_bytes", minimum=0)

    def to_dict(self) -> dict[str, str | int | float]:
        """Serialize block audit metrics into JSON-compatible primitives."""
        return {
            "block_id": self.block_id,
            "runs": self.runs,
            "sum_wall_clock_s": self.sum_wall_clock_s,
            "mean_wall_clock_s": self.mean_wall_clock_s,
            "max_wall_clock_s": self.max_wall_clock_s,
            "disk_bytes": self.disk_bytes,
        }


@dataclass(frozen=True, slots=True)
class CampaignAuditSummary:
    """Consolidated completeness, provenance, and timing summary for a campaign."""

    campaign_id: str
    expected_runs: int
    found_runs: int
    block_counts: Mapping[str, int]
    block_stats: Mapping[str, BlockAuditStats]
    missing_scenario_ids: tuple[str, ...]
    unexpected_scenario_ids: tuple[str, ...]
    unique_git_commits: tuple[str, ...]
    dirty_runs_count: int
    failed_exit_codes_count: int
    earliest_started_at: str
    latest_finished_at: str
    campaign_wall_clock_s: float
    sum_wall_clock_s: float
    mean_wall_clock_s: float
    max_wall_clock_s: float
    total_disk_bytes: int

    def __post_init__(self) -> None:
        if not isinstance(self.campaign_id, str) or not self.campaign_id.strip():
            raise CampaignAuditError("campaign_id must be a non-empty string")
        require_int(self.expected_runs, "expected_runs", minimum=0)
        require_int(self.found_runs, "found_runs", minimum=0)
        object.__setattr__(
            self,
            "block_counts",
            MappingProxyType(dict(self.block_counts)),
        )
        object.__setattr__(
            self,
            "block_stats",
            MappingProxyType(dict(self.block_stats)),
        )
        require_int(self.dirty_runs_count, "dirty_runs_count", minimum=0)
        require_int(self.failed_exit_codes_count, "failed_exit_codes_count", minimum=0)
        if (
            not isinstance(self.earliest_started_at, str)
            or not self.earliest_started_at
        ):
            raise CampaignAuditError("earliest_started_at must be a non-empty string")
        if not isinstance(self.latest_finished_at, str) or not self.latest_finished_at:
            raise CampaignAuditError("latest_finished_at must be a non-empty string")
        object.__setattr__(
            self,
            "campaign_wall_clock_s",
            require_float(
                self.campaign_wall_clock_s,
                "campaign_wall_clock_s",
                minimum=0.0,
            ),
        )
        object.__setattr__(
            self,
            "sum_wall_clock_s",
            require_float(self.sum_wall_clock_s, "sum_wall_clock_s", minimum=0.0),
        )
        object.__setattr__(
            self,
            "mean_wall_clock_s",
            require_float(self.mean_wall_clock_s, "mean_wall_clock_s", minimum=0.0),
        )
        object.__setattr__(
            self,
            "max_wall_clock_s",
            require_float(self.max_wall_clock_s, "max_wall_clock_s", minimum=0.0),
        )
        require_int(self.total_disk_bytes, "total_disk_bytes", minimum=0)

    def to_dict(self) -> dict[str, Any]:
        """Serialize campaign audit summary into JSON-compatible primitives."""
        return {
            "campaign_id": self.campaign_id,
            "expected_runs": self.expected_runs,
            "found_runs": self.found_runs,
            "block_counts": dict(self.block_counts),
            "block_stats": {
                block_id: stats.to_dict()
                for block_id, stats in self.block_stats.items()
            },
            "missing_scenario_ids": list(self.missing_scenario_ids),
            "unexpected_scenario_ids": list(self.unexpected_scenario_ids),
            "unique_git_commits": list(self.unique_git_commits),
            "dirty_runs_count": self.dirty_runs_count,
            "failed_exit_codes_count": self.failed_exit_codes_count,
            "earliest_started_at": self.earliest_started_at,
            "latest_finished_at": self.latest_finished_at,
            "campaign_wall_clock_s": self.campaign_wall_clock_s,
            "sum_wall_clock_s": self.sum_wall_clock_s,
            "mean_wall_clock_s": self.mean_wall_clock_s,
            "max_wall_clock_s": self.max_wall_clock_s,
            "total_disk_bytes": self.total_disk_bytes,
        }


class CampaignCompletenessChecker:
    """Pure service verifying factorial completeness and provenance (RNF-007)."""

    def verify(
        self,
        campaign_id: str,
        expected_by_block: Mapping[str, Sequence[ScenarioSpec]],
        digests: Sequence[AuditedRunDigest],
        *,
        allow_dirty: bool = False,
    ) -> CampaignAuditSummary:
        """Audit completeness, ScenarioSpec parity, and CT-002 provenance."""
        if not isinstance(campaign_id, str) or not campaign_id.strip():
            raise CampaignAuditError("campaign_id must be a non-empty string")
        require_bool(allow_dirty, "allow_dirty")
        if not expected_by_block:
            raise CampaignAuditError("expected_by_block must not be empty")

        expected_map: dict[str, tuple[str, ScenarioSpec]] = {}
        expected_ids_by_block: dict[str, tuple[str, ...]] = {}
        for block_id, specs in expected_by_block.items():
            if not isinstance(block_id, str) or not block_id.strip():
                raise CampaignAuditError("Block identifier must be a non-empty string")
            if len(specs) == 0:
                raise CampaignAuditError(
                    f"Block {block_id!r} must contain at least one ScenarioSpec"
                )
            block_sids: list[str] = []
            for spec in specs:
                if spec.scenario_id in expected_map:
                    raise CampaignAuditError(
                        f"Duplicate expected scenario_id across blocks: "
                        f"{spec.scenario_id!r}"
                    )
                expected_map[spec.scenario_id] = (block_id, spec)
                block_sids.append(spec.scenario_id)
            expected_ids_by_block[block_id] = tuple(block_sids)

        found_by_id: dict[str, AuditedRunDigest] = {}
        for digest in digests:
            if digest.scenario.scenario_id != digest.metadata.scenario_id:
                raise CampaignAuditError(
                    f"Digest scenario/metadata scenario_id mismatch: "
                    f"{digest.scenario.scenario_id!r} vs "
                    f"{digest.metadata.scenario_id!r}"
                )
            sid = digest.scenario.scenario_id
            if sid in found_by_id:
                raise CampaignAuditError(
                    f"Duplicate audited run digest for scenario_id: {sid!r}"
                )
            found_by_id[sid] = digest

        expected_ids = set(expected_map)
        found_ids = set(found_by_id)
        missing = tuple(sorted(expected_ids - found_ids))
        unexpected = tuple(sorted(found_ids - expected_ids))
        if missing or unexpected:
            raise CampaignAuditError(
                f"Campaign completeness check failed for {campaign_id!r}: "
                f"expected={len(expected_ids)}, found={len(found_ids)}, "
                f"missing={len(missing)} ({list(missing[:5])}), "
                f"unexpected={len(unexpected)} ({list(unexpected[:5])})"
            )

        git_commits: set[str] = set()
        dirty_runs_count = 0
        failed_exit_codes_count = 0
        started_pairs: list[tuple[datetime, str]] = []
        finished_pairs: list[tuple[datetime, str]] = []

        for sid, (_, expected_spec) in expected_map.items():
            digest = found_by_id[sid]
            meta = digest.metadata
            if digest.scenario != expected_spec:
                raise CampaignAuditError(
                    f"Persisted scenario.json in {sid!r} diverges from expected "
                    f"campaign ScenarioSpec"
                )
            if digest.node_count != expected_spec.topology.n_devices:
                raise CampaignAuditError(
                    f"Node count mismatch in {sid!r}: expected "
                    f"n_devices={expected_spec.topology.n_devices}, "
                    f"got {digest.node_count}"
                )
            if meta.campaign_id != campaign_id:
                raise CampaignAuditError(
                    f"Metadata campaign_id mismatch in {sid!r}: expected "
                    f"{campaign_id!r}, got {meta.campaign_id!r}"
                )
            if meta.ns3_version != "3.48" or meta.lorawan_version != "0.3.7":
                raise CampaignAuditError(
                    f"Version provenance mismatch in {sid!r}: "
                    f"ns3={meta.ns3_version!r}, lorawan={meta.lorawan_version!r}"
                )
            if (
                meta.rng_seed != expected_spec.stochastic.rng_seed
                or meta.rng_run != expected_spec.stochastic.rng_run
            ):
                raise CampaignAuditError(
                    f"Metadata stochastic mismatch in {sid!r}: expected "
                    f"seed={expected_spec.stochastic.rng_seed}/"
                    f"run={expected_spec.stochastic.rng_run}, "
                    f"got seed={meta.rng_seed}/run={meta.rng_run}"
                )
            if meta.exit_code != 0:
                failed_exit_codes_count += 1
            git_commits.add(meta.git_commit)
            if meta.git_dirty:
                dirty_runs_count += 1

            started_dt = _parse_rfc3339_timestamp(
                meta.started_at,
                field="started_at",
                scenario_id=sid,
            )
            finished_dt = _parse_rfc3339_timestamp(
                meta.finished_at,
                field="finished_at",
                scenario_id=sid,
            )
            if finished_dt < started_dt:
                raise CampaignAuditError(
                    f"Inverted execution timestamps in {sid!r}: "
                    f"finished_at ({meta.finished_at}) < started_at ({meta.started_at})"
                )
            started_pairs.append((started_dt, meta.started_at))
            finished_pairs.append((finished_dt, meta.finished_at))

        if failed_exit_codes_count > 0:
            raise CampaignAuditError(
                f"Campaign {campaign_id!r} contains {failed_exit_codes_count} "
                f"run(s) with non-zero exit_code"
            )

        unique_git_commits = tuple(sorted(git_commits))
        if len(unique_git_commits) > 1:
            raise CampaignAuditError(
                f"Heterogeneous git_commit provenance across campaign "
                f"{campaign_id!r}: {unique_git_commits}"
            )
        if dirty_runs_count > 0 and not allow_dirty:
            raise CampaignAuditError(
                f"Campaign {campaign_id!r} contains {dirty_runs_count} run(s) "
                f"with git_dirty=True"
            )

        earliest_dt, earliest_started_at = min(started_pairs, key=lambda pair: pair[0])
        latest_dt, latest_finished_at = max(finished_pairs, key=lambda pair: pair[0])
        campaign_wall_clock_s = max(0.0, (latest_dt - earliest_dt).total_seconds())

        block_counts: dict[str, int] = {}
        block_stats: dict[str, BlockAuditStats] = {}
        total_wall_s = 0.0
        global_max_wall_s = 0.0
        total_disk_bytes = 0

        for block_id, sids_tuple in expected_ids_by_block.items():
            block_digests = [found_by_id[sid] for sid in sids_tuple]
            block_runs = len(block_digests)
            block_sum_wall = sum(d.metadata.wall_clock_s for d in block_digests)
            block_max_wall = max(d.metadata.wall_clock_s for d in block_digests)
            block_mean_wall = block_sum_wall / block_runs
            block_disk = sum(d.disk_bytes for d in block_digests)

            block_counts[block_id] = block_runs
            block_stats[block_id] = BlockAuditStats(
                block_id=block_id,
                runs=block_runs,
                sum_wall_clock_s=block_sum_wall,
                mean_wall_clock_s=block_mean_wall,
                max_wall_clock_s=block_max_wall,
                disk_bytes=block_disk,
            )
            total_wall_s += block_sum_wall
            if block_max_wall > global_max_wall_s:
                global_max_wall_s = block_max_wall
            total_disk_bytes += block_disk

        total_runs = len(expected_map)
        return CampaignAuditSummary(
            campaign_id=campaign_id,
            expected_runs=total_runs,
            found_runs=len(found_by_id),
            block_counts=block_counts,
            block_stats=block_stats,
            missing_scenario_ids=missing,
            unexpected_scenario_ids=unexpected,
            unique_git_commits=unique_git_commits,
            dirty_runs_count=dirty_runs_count,
            failed_exit_codes_count=failed_exit_codes_count,
            earliest_started_at=earliest_started_at,
            latest_finished_at=latest_finished_at,
            campaign_wall_clock_s=campaign_wall_clock_s,
            sum_wall_clock_s=total_wall_s,
            mean_wall_clock_s=total_wall_s / total_runs,
            max_wall_clock_s=global_max_wall_s,
            total_disk_bytes=total_disk_bytes,
        )
