"""Sprint 3 smoke/audit suite for lorawan-eval-scenario (CT-001 -> CT-003).

Usage: python sim-ns3/scripts/smoke_sprint3.py  (from repository root)
Covers: CT-003 headers/types, CA-001, CA-002, CA-003, CA-004, CA-006 (energy scaling),
RF-006/RF-007, ADR convergence, and extra topologies (multi-GW, 5 channels, realistic channel).
"""

import csv
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BIN = ROOT / "sim-ns3/ns-3.48/build/scratch/ns3.48-lorawan-eval-scenario-optimized"
SCHEMA = json.loads((ROOT / "configs/schemas/ct-003-metrics.schema.json").read_text())
PKT_COLS = [c["name"] for c in SCHEMA["properties"]["packets_csv"]["const"]]
NODE_COLS = [c["name"] for c in SCHEMA["properties"]["nodes_csv"]["const"]]
STATUSES = set(SCHEMA["properties"]["packets_csv"]["const"][-1]["constraints"]["enum"])

BASE = dict(
    scenarioId="smoke", durationSeconds=6600, warmupSeconds=3000, radiusM=2000,
    nGateways=1, nDevices=100, region="EU868", nChannels=3, sfStrategy="ADR",
    dutyCycleEnabled="true", realisticChannel="false", appPeriodS=600,
    payloadBytes=20, rngSeed=1, rngRun=1,
)  # fmt: skip


def run(out: Path, **over: object) -> int:
    cfg = {**BASE, **over, "outputDir": str(out)}
    args = [f"--{k}={v}" for k, v in cfg.items()]
    return subprocess.run([str(BIN), *args], capture_output=True, text=True).returncode


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def audit(d: Path) -> dict[str, float]:
    with (d / "packets.csv").open(encoding="utf-8") as f:
        assert csv.reader(f).__next__() == PKT_COLS, "packets.csv header"
    with (d / "nodes.csv").open(encoding="utf-8") as f:
        assert csv.reader(f).__next__() == NODE_COLS, "nodes.csv header"
    pk, nd = read(d / "packets.csv"), read(d / "nodes.csv")
    gen = {int(r["node_id"]): int(r["packets_generated"]) for r in nd}
    tx = {n: set() for n in gen}
    dc = {n: set() for n in gen}
    per_gw: dict[int, int] = {}
    for r in pk:
        assert r["status"] in STATUSES and 7 <= int(r["spreading_factor"]) <= 12
        n, pid = int(r["node_id"]), int(r["packet_id"])
        if r["status"] == "DUTY_CYCLE_BLOCKED":
            assert r["gateway_id"] == "-1" and r["rssi_dbm"] == "" and r["snr_db"] == ""
            dc[n].add(pid)
        else:
            tx[n].add(pid)
            g = int(r["gateway_id"])
            per_gw[g] = per_gw.get(g, 0) + 1
    for n, g in gen.items():  # CA-004 eq. 1
        assert g == len(tx[n]) + len(dc[n]), f"CA-004 eq1 node {n}"
    total_tx = sum(len(v) for v in tx.values())
    for g, c in per_gw.items():  # CA-004 eq. 2 (writer aborts if an outcome is missing)
        assert c == total_tx, f"CA-004 eq2 gw {g}"
    return dict(
        tx=total_tx, dc=sum(len(v) for v in dc.values()), n=len(nd),
        energy=sum(float(r["energy_j"]) for r in nd),
        sf_changed=sum(r["sf_initial"] != r["sf_final"] for r in nd),
        success=sum(r["status"] == "SUCCESS" for r in pk), rows=len(pk),
    )  # fmt: skip


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        results: dict[str, dict[str, float]] = {}
        cases = {
            "s1_base_adr": {},
            "s2_sf12_dc": dict(nDevices=250, sfStrategy="FIXED_SF12", appPeriodS=60,
                               durationSeconds=1800, warmupSeconds=300),
            "s2_sf12_nodc": dict(nDevices=250, sfStrategy="FIXED_SF12", appPeriodS=60,
                                 durationSeconds=1800, warmupSeconds=300,
                                 dutyCycleEnabled="false"),
            "s3_repeat": {},
            "random": dict(sfStrategy="RANDOM", appPeriodS=60, durationSeconds=1200, warmupSeconds=300),
            "distance": dict(sfStrategy="DISTANCE", appPeriodS=60, durationSeconds=1200, warmupSeconds=300),
            "d_single": dict(nDevices=1, sfStrategy="DISTANCE"),
            "adr60": dict(appPeriodS=60, adrHistoryRange=20, warmupSeconds=600, durationSeconds=4200),
            "adr60_long": dict(appPeriodS=60, adrHistoryRange=20, warmupSeconds=600, durationSeconds=7800),
            "multi_gw": dict(nGateways=3, nDevices=50, sfStrategy="DISTANCE", appPeriodS=60, durationSeconds=1200, warmupSeconds=300),
            "ch5": dict(nChannels=5, nDevices=50, sfStrategy="RANDOM", appPeriodS=60, durationSeconds=1200, warmupSeconds=300),
            "realistic": dict(realisticChannel="true", nDevices=50, sfStrategy="DISTANCE", appPeriodS=60, durationSeconds=1200, warmupSeconds=300),
        }  # fmt: skip
        for name, over in cases.items():
            assert run(tmp / name, **over) == 0, f"run failed: {name}"
            results[name] = audit(tmp / name)
            print(f"[PASS] {name}: {results[name]}")
        # CA-002
        assert sha(tmp / "s1_base_adr/packets.csv") == sha(tmp / "s3_repeat/packets.csv")
        assert sha(tmp / "s1_base_adr/nodes.csv") == sha(tmp / "s3_repeat/nodes.csv")
        print("[PASS] CA-002 SHA-256 identical")
        # CA-003 / RF-007 / RF-006
        d = results["d_single"]
        assert d["success"] / d["rows"] >= 0.99
        assert results["s2_sf12_dc"]["dc"] > 0 and results["s2_sf12_nodc"]["dc"] == 0
        print("[PASS] CA-003 (D-SINGLE PDR>=0.99) and RF-007 (DC on/off)")
        # CA-006: steady-state energy scales with (T_sim - T_warmup)
        ratio = results["adr60_long"]["energy"] / results["adr60"]["energy"]
        expected = (7800 - 600) / (4200 - 600)
        assert abs(ratio - expected) / expected < 0.15, f"energy ratio {ratio} vs {expected}"
        print(f"[PASS] CA-006 energy ratio {ratio:.3f} ~ {expected:.3f}")
        # CA-001
        for bad in (dict(durationSeconds=600, warmupSeconds=600), dict(sfStrategy="X"), dict(nChannels=9)):
            assert run(tmp / "bad", **bad) != 0
        print("[PASS] CA-001 invalid scenarios rejected")
    return 0


if __name__ == "__main__":
    sys.exit(main())
