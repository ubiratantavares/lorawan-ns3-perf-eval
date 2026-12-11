# sim-ns3 — motor de simulação C++ (Sprint 3)

Código autoral versionado (o diretório `ns-3.48/` é ignorado pelo Git — ver [ADR-004](../docs/adr/004-ambiente-build-cmake-e-ponte-scratch.md)).

```text
model/      Estratégias de SF (RF-006), DutyCycleEnforcer (RF-007), LoraMacProtocolDecorator
helper/     MetricsTracker (packets.csv / nodes.csv — CT-003)
scenarios/  lorawan-eval-scenario.cc (CLI = CT-001)
cmake/      Ponte de build copiada para ns-3.48/scratch/lorawan-eval/
scripts/    provision.sh (ambiente) e smoke_sprint3.py (auditoria CT-003/CA-001..006)
```

## Uso

```bash
sim-ns3/scripts/provision.sh
cd sim-ns3/ns-3.48
./ns3 configure --build-profile=optimized --enable-modules=lorawan --enable-tests --enable-examples \
  -- -DNS3_CCACHE=OFF -DNS3_WARNINGS=ON -DNS3_WARNINGS_AS_ERRORS=ON
./ns3 build lorawan-eval-scenario -j 4
cd ../.. && .venv/bin/python sim-ns3/scripts/smoke_sprint3.py
```

Formatação: `clang-format --style=file:sim-ns3/ns-3.48/.clang-format -i model/* helper/* scenarios/*`.
