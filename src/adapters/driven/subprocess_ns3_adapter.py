"""Subprocess adapter invoking ns3.48-lorawan-eval-scenario-optimized directly."""

import hashlib
import json
import os
import platform
import subprocess
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

from src.adapters.driven.schema_validator import JsonSchemaContractValidator
from src.core.domain.entities import RunMetadata, ScenarioSpec
from src.core.domain.exceptions import (
    ScenarioValidationError,
    SimulationExecutionError,
)
from src.core.domain.value_objects import HostInfo
from src.ports.driven.simulation_runner import SimulationExecutionOutput

_REPO_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_NS3_BINARY = (
    _REPO_ROOT
    / "sim-ns3"
    / "ns-3.48"
    / "build"
    / "scratch"
    / "ns3.48-lorawan-eval-scenario-optimized"
)


def compute_scenario_sha256(scenario: ScenarioSpec) -> str:
    """Compute canonical SHA-256 digest of a CT-001 ScenarioSpec."""
    canonical = json.dumps(
        scenario.to_dict(),
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def resolve_git_provenance(repo_root: Path | None = None) -> tuple[str, bool]:
    """Query git HEAD commit hash (40 hex) and working tree dirty flag."""
    cwd = repo_root or _REPO_ROOT
    try:
        head_proc = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
        )
        status_proc = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        raise SimulationExecutionError(
            f"Failed to invoke git for provenance metadata: {exc}"
        ) from exc

    if head_proc.returncode != 0 or status_proc.returncode != 0:
        raise SimulationExecutionError(
            f"Git provenance query failed: {head_proc.stderr.strip()}"
        )
    commit = head_proc.stdout.strip()
    dirty = bool(status_proc.stdout.strip())
    return commit, dirty


def resolve_host_info() -> HostInfo:
    """Collect host operating system and logical CPU count for CT-002."""
    return HostInfo(
        os=platform.platform(),
        cpu_count=os.cpu_count() or 1,
    )


def detect_physical_cpu_count(sysfs_cpu_root: Path | None = None) -> int:
    """Count online physical CPU cores via Linux sysfs topology (P-cores + E-cores).

    On hybrid x86_64 CPUs (e.g., Intel Core i7-1355U with 2 SMT P-cores + 8 E-cores =
    10 physical cores and 12 logical threads), counting unique
    (physical_package_id, core_id) pairs avoids mistaking SMT siblings for distinct
    execution cores. Falls back to os.cpu_count() when sysfs topology is unavailable.
    """
    root = sysfs_cpu_root or Path("/sys/devices/system/cpu")
    core_pairs: set[tuple[int, int]] = set()
    if root.is_dir():
        for entry in sorted(root.iterdir()):
            suffix = entry.name.removeprefix("cpu")
            if entry.name == suffix or not suffix.isdigit():
                continue
            online_file = entry / "online"
            try:
                if online_file.is_file() and online_file.read_text().strip() == "0":
                    continue
                core_id = int((entry / "topology" / "core_id").read_text().strip())
                pkg_file = entry / "topology" / "physical_package_id"
                pkg_id = int(pkg_file.read_text().strip()) if pkg_file.is_file() else 0
            except OSError, ValueError:
                continue
            core_pairs.add((pkg_id, core_id))
    if core_pairs:
        return len(core_pairs)
    return max(1, os.cpu_count() or 1)


def recommend_parallel_workers(
    *,
    logical_cpus: int | None = None,
    physical_cores: int | None = None,
) -> int:
    """Recommend CPU-bound ns-3 worker count avoiding SMT contention (RNF-002).

    Caps parallel workers at the physical core count while keeping at least one
    logical thread free for OS scheduling and Python orchestration:
    max(1, min(physical_cores, logical_cpus - 1)).
    """
    logical = max(
        1,
        logical_cpus if logical_cpus is not None else (os.cpu_count() or 1),
    )
    physical = max(
        1,
        physical_cores if physical_cores is not None else detect_physical_cpu_count(),
    )
    return max(1, min(physical, logical - 1))


def _utc_rfc3339_now() -> str:
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


class SubprocessNs3Adapter:
    """Executes the compiled ns-3.48 optimized scenario binary without ./ns3 locks."""

    def __init__(
        self,
        binary_path: Path | None = None,
        validator: JsonSchemaContractValidator | None = None,
        *,
        git_commit: str | None = None,
        git_dirty: bool | None = None,
        host: HostInfo | None = None,
    ) -> None:
        self._binary_path = (binary_path or _DEFAULT_NS3_BINARY).resolve()
        self._validator = validator or JsonSchemaContractValidator()
        self._cached_git_commit = git_commit
        self._cached_git_dirty = git_dirty
        self._cached_host = host

    @property
    def binary_path(self) -> Path:
        return self._binary_path

    def build_cli_args(
        self,
        scenario: ScenarioSpec,
        output_dir: Path,
    ) -> list[str]:
        """Translate CT-001 ScenarioSpec to exact ns-3 CommandLine flags."""
        dc_flag = "true" if scenario.lora_settings.duty_cycle_enabled else "false"
        rc_flag = "true" if scenario.lora_settings.realistic_channel else "false"
        return [
            str(self._binary_path),
            f"--scenarioId={scenario.scenario_id}",
            f"--durationSeconds={scenario.duration_seconds}",
            f"--warmupSeconds={scenario.warmup_seconds}",
            f"--radiusM={scenario.topology.radius_m}",
            f"--nGateways={scenario.topology.n_gateways}",
            f"--nDevices={scenario.topology.n_devices}",
            f"--region={scenario.lora_settings.region.value}",
            f"--nChannels={scenario.lora_settings.n_channels}",
            f"--sfStrategy={scenario.lora_settings.sf_strategy.value}",
            f"--dutyCycleEnabled={dc_flag}",
            f"--realisticChannel={rc_flag}",
            f"--appPeriodS={scenario.traffic.app_period_s}",
            f"--payloadBytes={scenario.traffic.payload_bytes}",
            f"--rngSeed={scenario.stochastic.rng_seed}",
            f"--rngRun={scenario.stochastic.rng_run}",
            f"--outputDir={output_dir}",
        ]

    def run_scenario(
        self,
        scenario: ScenarioSpec,
        campaign_id: str,
    ) -> SimulationExecutionOutput:
        """Execute scenario in a temporary directory and return validated CT-002/003."""
        if not campaign_id or not campaign_id.strip():
            raise ScenarioValidationError("campaign_id must be a non-empty string")

        self._validator.validate_ct001(scenario.to_dict())

        if not self._binary_path.is_file() or not os.access(self._binary_path, os.X_OK):
            raise SimulationExecutionError(
                f"ns-3 optimized binary not found or not executable: "
                f"{self._binary_path}"
            )

        git_commit, git_dirty = self._get_git_provenance()
        host = self._get_host_info()
        scenario_sha256 = compute_scenario_sha256(scenario)

        with tempfile.TemporaryDirectory(
            prefix=f"ns3_{scenario.scenario_id}_"
        ) as tmp_str:
            staging_dir = Path(tmp_str)
            cmd = self.build_cli_args(scenario, staging_dir)

            started_at = _utc_rfc3339_now()
            t0 = time.perf_counter()
            try:
                completed = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    check=False,
                )
            except OSError as exc:
                raise SimulationExecutionError(
                    f"Failed to execute ns-3 binary {self._binary_path}: {exc}"
                ) from exc
            wall_clock_s = max(0.0, time.perf_counter() - t0)
            finished_at = _utc_rfc3339_now()

            if completed.returncode != 0:
                stderr = completed.stderr.strip() or completed.stdout.strip()
                raise SimulationExecutionError(
                    f"ns-3 simulation {scenario.scenario_id!r} failed with "
                    f"exit_code={completed.returncode}: {stderr}"
                )

            packets_path = staging_dir / "packets.csv"
            nodes_path = staging_dir / "nodes.csv"
            if not packets_path.is_file() or not nodes_path.is_file():
                raise SimulationExecutionError(
                    f"ns-3 simulation {scenario.scenario_id!r} did not emit "
                    f"packets.csv and nodes.csv"
                )

            raw_packets_csv = packets_path.read_bytes()
            raw_nodes_csv = nodes_path.read_bytes()

        packets, nodes = self._validator.validate_ct003_csv(
            raw_packets_csv,
            raw_nodes_csv,
        )

        metadata = RunMetadata(
            contract_version="1.0",
            scenario_id=scenario.scenario_id,
            campaign_id=campaign_id,
            rng_seed=scenario.stochastic.rng_seed,
            rng_run=scenario.stochastic.rng_run,
            ns3_version="3.48",
            lorawan_version="0.3.7",
            git_commit=git_commit,
            git_dirty=git_dirty,
            scenario_sha256=scenario_sha256,
            started_at=started_at,
            finished_at=finished_at,
            wall_clock_s=wall_clock_s,
            exit_code=0,
            host=host,
        )
        self._validator.validate_ct002(metadata.to_dict())

        return SimulationExecutionOutput(
            metadata=metadata,
            packets=packets,
            nodes=nodes,
            raw_packets_csv=raw_packets_csv,
            raw_nodes_csv=raw_nodes_csv,
        )

    def _get_git_provenance(self) -> tuple[str, bool]:
        if self._cached_git_commit is None or self._cached_git_dirty is None:
            commit, dirty = resolve_git_provenance(_REPO_ROOT)
            self._cached_git_commit = commit
            self._cached_git_dirty = dirty
        return self._cached_git_commit, self._cached_git_dirty

    def _get_host_info(self) -> HostInfo:
        if self._cached_host is None:
            self._cached_host = resolve_host_info()
        return self._cached_host
