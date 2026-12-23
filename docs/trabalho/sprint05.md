# Sprint 5 (22/12/2026 a 28/12/2026) — Calibração Experimental, Testes Degenerados, Descarte de Warm-up e Aferição Computacional com Suporte da Antigravity CLI

- **Período:** 22/12/2026 a 28/12/2026

- **Épico:** `EP-05` (Campanhas de Simulação e Controle Estocástico)

- **Status:** Concluída

- **Fontes Normativas:** [plan.md](plan.md), [backlog.md](backlog.md), [sdd-lorawan.md](sdd-lorawan.md), [estrutura_pasta.md](estrutura_pasta.md), [termos-tecnicos-lorawan.md](termos-tecnicos-lorawan.md), [nota.md](nota.md), [ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md), [ADR-002](../adr/002-desenho-experimental.md), [ADR-003](../adr/003-mitigacao-riscos-simulacao-lorawan.md), [ADR-004](../adr/004-ambiente-build-cmake-e-ponte-scratch.md)

- **Insumos Consolidados:** [sprint01.md](sprint01.md) (`ns-3.48` + `lorawan` 0.3.7), [sprint02.md](sprint02.md) (SDD v1.0, contratos JSON Schema e tag `v0.2-proposta-parcial`), [sprint03.md](sprint03.md) (binário C++ `ns3.48-lorawan-eval-scenario-optimized`) e [sprint04.md](sprint04.md) (orquestrador Python hexagonal homologado com 57 testes e 89,8% de cobertura)

A Sprint 5 inicia o épico **EP-05**, conectando a plataforma construída nas Sprints 3–4 à execução das **1350 simulações** planejadas para a Sprint 6. Fundamentada nos Capítulos 24 (eliminação do viés transitório de *cold-start* por descarte de *warm-up*) e 25 (validação por casos degenerados e leis de conservação) de Raj Jain, esta sprint entrega quatro resultados:

1. Serviços puros em `src/core/services/` (**RNF-007**): filtro estacionário `WarmupFilter` (**CA-006**), modelo analítico CSS `LoraToaCalculator` e diagnóstico `CalibrationAuditor`.

2. Validação física da topologia celular Classe A em estrela-de-estrelas (`RF-001`, `RF-002`) e dos testes degenerados `D-SINGLE` (**CA-003**), `D-NEAR` e `D-SF12` ([ADR-002](../adr/002-desenho-experimental.md)).

3. Calibração empírica dos quatro riscos do [ADR-003](../adr/003-mitigacao-riscos-simulacao-lorawan.md): convergência do *Adaptive Data Rate* (`ADR`), separação entre adiamento MAC (`PostponeTransmission`) e descarte `DUTY_CYCLE_BLOCKED` (**CA-004**, `RF-007`), validação cruzada C++/Python do *Time-on-Air* e isolamento energético pós-*warm-up* (**CA-006**).

4. Aferição empírica de tempo de CPU, *speedup* paralelo e volume em disco (**RNF-002**), mantendo `data/raw/` limpo para a campanha oficial da Sprint 6.

## 1. Visão Geral, Rastreabilidade e Pré-Verificação

### 1.1 Matriz de Tarefas e Rastreabilidade SDD

| Tarefa | Escopo Técnico | Requisitos e Domínio | Contratos e Critérios |
| :--- | :--- | :--- | :--- |
| **[EP-05] - Tarefa 5.1** | Planejamento `/plan` na `agy` e implementação pura em `src/core/services/` de `WarmupFilter`, `LoraToaCalculator` e `CalibrationAuditor` | `RF-009` (parcial), `RNF-003`, `RNF-007`, `DOM-02`, `DOM-04` | `CT-001`, `CT-003`, `CA-003`, `CA-006` |
| **[EP-05] - Tarefa 5.2** | Validação geométrica e espectral da topologia ($R \in \{2000, 6000\}\text{ m}$, EU868, 3 canais, 20 B) e execução de `D-SINGLE`, `D-NEAR` e `D-SF12` | `RF-001`, `RF-002`, `RF-006`, `ADR-002` | `CT-001..003`, `CA-003`, `CA-004` |
| **[EP-05] - Tarefa 5.3** | Calibração empírica do `ADR` (`adrHistoryRange` e janela temporal), verificação de `DUTY_CYCLE_BLOCKED` (`E-DC`) e estacionariedade energética | `RF-004`, `RF-006`, `RF-007`, `RNF-004`, `ADR-003` | `CT-001`, `CT-003`, `CA-004`, `CA-006` |
| **[EP-05] - Tarefa 5.4** | Subcomando CLI `audit-calibration` (`src/adapters/driving/cli.py`) e benchmark estratificado de CPU, paralelismo e disco | `RF-008`, `RNF-002`, `RNF-005` | `CT-002` (`wall_clock_s`), projeção de 1350 runs |
| **[EP-05] - Tarefa 5.5** | Suíte `pytest` da Sprint 5 (unitários + E2E real), `./scripts/qa.sh`, auditoria *headless* `agy -p`, limpeza de `/tmp` e commit Git | `RNF-001`, `RNF-003`, `RNF-006`, `RNF-007` | `CA-001..006`, cobertura >= 85%, `data/raw/` limpo |

### 1.2 Fluxo de Calibração e Filtragem Estacionária

```mermaid
flowchart LR
    YAML["Cenários de Calibração &<br/>Testes Degenerados (CT-001)"] --> ORCH["ExperimentOrchestrator (LPT)<br/>(ProcessPoolExecutor O(max_workers))"]
    ORCH --> NS3["Binário Otimizado C++<br/>ns3.48-lorawan-eval-scenario-optimized"]
    NS3 --> TMP["Staging em /tmp/s5_*<br/>scenario.json + metadata.json + CSVs"]
    TMP --> REPO["FileSystemResultsAdapter.load_run()<br/>SimulationRun (CT-001 + CT-002 + CT-003)"]
    REPO --> WF["WarmupFilter (src/core/services/)<br/>Exclui timestamp_s &lt; warmup_seconds (CA-006)"]
    WF --> TOA["LoraToaCalculator (CSS / SX1272)<br/>ToA analítico SF7..SF12 + propagação"]
    WF --> AUD["CalibrationAuditor (ADR-003)<br/>CA-003, Convergência ADR, Energia e RNF-002"]
```

### 1.3 Pré-Verificação no Terminal Linux Ubuntu (*Pre-flight Check*)

Com o ambiente virtual `.venv` (Python >= 3.14 via `uv`) ativado na raiz do repositório, todos os comandos `python`, `pytest`, `ruff` e `mypy` utilizam diretamente os binários isolados de `.venv/bin/`:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate
python --version
uv sync

# 1. Verifica o binário C++ otimizado (reconstrói apenas se ausente na árvore local)
if [[ ! -x sim-ns3/ns-3.48/build/scratch/ns3.48-lorawan-eval-scenario-optimized ]]; then
  ./sim-ns3/scripts/provision.sh
  (cd sim-ns3/ns-3.48 && \
    ./ns3 configure --build-profile=optimized --enable-modules=lorawan --enable-tests --enable-examples \
      -- -DNS3_CCACHE=OFF -DNS3_WARNINGS=ON -DNS3_WARNINGS_AS_ERRORS=ON && \
    ./ns3 build lorawan-eval-scenario -j "$(nproc)")
fi

# 2. Confirma integridade da base herdada da Sprint 4
./scripts/qa.sh
python -m src.adapters.driving.cli validate-campaign \
  --campaign configs/campaigns/main_factorial.yaml --include-degenerate

# 3. Confirma que data/raw/ contém exclusivamente .gitkeep
ls -la data/raw/
```

## 2. [EP-05] - Tarefa 5.1: Planejamento `/plan` na `agy`, Filtro de *Warm-up* (`CA-006`) e *Time-on-Air* Analítico (`src/core/services/`)

Pelo requisito **RNF-007**, nenhum módulo de `src/core/` pode importar bibliotecas de sistema operacional, subprocessos ou E/S (`os`, `sys`, `subprocess`, `pathlib`, `csv`, `json`, `yaml`).

> **Delimitação de escopo frente à Sprint 7:** na Sprint 5 implementam-se `WarmupFilter` (**CA-006**), `LoraToaCalculator` e `CalibrationAuditor` (**CA-003**, **ADR-003**). Os serviços `MetricsCalculator` (JFI estratificado por distância, *goodput* agregado, energia por pacote entregue) e `StatisticalEngine` (IC 95% *t*-Student **CA-007** e testes *t* pareados de $H_2$ e $H_3$) permanecem alocados à Sprint 7 ([backlog.md](backlog.md)).

### Passo 1: Sessão Interativa `agy` e Plano Arquitetural (`/plan`)

Inicie a **Antigravity CLI** na raiz do repositório:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
agy
```

Envie o prompt `/plan` para ancorar o plano nas especificações e nos fontes C++ reais do módulo `lorawan` 0.3.7:

> `/plan Leia docs/md/sdd-lorawan.md, docs/md/backlog.md, docs/md/termos-tecnicos-lorawan.md, docs/adr/002-desenho-experimental.md, docs/adr/003-mitigacao-riscos-simulacao-lorawan.md, configs/default_scenario.yaml, configs/campaigns/main_factorial.yaml, sim-ns3/scenarios/lorawan-eval-scenario.cc, sim-ns3/model/sf-allocation-strategy.cc, sim-ns3/helper/metrics-tracker.cc, sim-ns3/ns-3.48/src/lorawan/model/lora-phy.cc, sim-ns3/ns-3.48/src/lorawan/model/end-device-lorawan-mac.cc e sim-ns3/ns-3.48/src/lorawan/model/adr-component.cc. Gere um plano em /artifact com classes e assinaturas estritas (Python 3.14, mypy --strict, RNF-007) cobrindo: (1) WarmupFilter e SteadyStateRun em src/core/services/warmup_filter.py (CA-006); (2) LoraToaCalculator em src/core/services/lora_toa.py reproduzindo LoraPhy::GetTimeOnAir; (3) CalibrationAuditor e CalibrationReport em src/core/services/calibration_auditor.py (CA-003, ADR-003); e (4) o subcomando audit-calibration em src/adapters/driving/cli.py.`

Revise o artefato via `/artifact` confirmando: (1) zero dependências de E/S em `src/core/`; (2) retenção exata da fronteira `timestamp_s >= warmup_seconds` (**CA-006**); e (3) fidelidade da equação de `LoraToaCalculator` a `LoraPhy::GetTimeOnAir`.

### Passo 2: Filtro de Descarte de Transiente (`src/core/services/warmup_filter.py`)

Para eliminar o viés de *cold-start* ([termos-tecnicos-lorawan.md §4](termos-tecnicos-lorawan.md#4-avaliação-de-desempenho-e-protocolo-estatístico-de-raj-jain), **CA-006**), `WarmupFilter` projeta um `SimulationRun` na janela estacionária $[T_{\text{warmup}}, T_{\text{sim}}]$ de duração efetiva $T_{\text{eff}} = \text{duration\_seconds} - \text{warmup\_seconds} > 0$:

- **Filtragem temporal:** descarta todo `PacketRecord` com `timestamp_s < warmup_seconds` e retém `timestamp_s >= warmup_seconds`.
- **Contagem desduplicada por `packet_id` (suporte a 1..*M* gateways e [ADR-003 §3](../adr/003-mitigacao-riscos-simulacao-lorawan.md)):**
  - `transient_discarded_count`: cardinalidade de `packet_id` distintos com `timestamp_s < warmup_seconds`.
  - `steady_transmitted_count` ($P_{\text{tx}}$): `packet_id` distintos emitidos na PHY (`status != DUTY_CYCLE_BLOCKED`) na janela estacionária.
  - `steady_dc_blocked_count` ($P_{\text{dc}}$): `packet_id` distintos com `status == DUTY_CYCLE_BLOCKED` na janela estacionária.
  - `steady_generated_count` ($P_{\text{gen}}$): $P_{\text{tx}} + P_{\text{dc}}$.
  - `steady_delivered_count` ($P_{\text{succ}}$): `packet_id` distintos em $P_{\text{tx}}$ com `status == SUCCESS` em ao menos um gateway.
  - Denominadores normativos de PDR ([ADR-003 §3](../adr/003-mitigacao-riscos-simulacao-lorawan.md)): $\mathrm{PDR}_{\text{e2e}} = P_{\text{succ}} / P_{\text{gen}}$ e $\mathrm{PDR}_{\text{phy}} = P_{\text{succ}} / P_{\text{tx}}$ (`0.0` quando o denominador for nulo).
- **Energia estacionária:** valida `node.energy_j >= 0.0` (já isolado no C++ por $\mathcal{E}_i = E_i(T_{\text{warmup}}) - E_i(T_{\text{sim}})$, [metrics-tracker.cc](../../sim-ns3/helper/metrics-tracker.cc)) e totaliza `total_steady_energy_j`.

```python
from dataclasses import dataclass

from src.core.domain.entities import (
    NodeRecord,
    PacketRecord,
    ScenarioSpec,
    SimulationRun,
)


@dataclass(frozen=True, slots=True)
class SteadyStateRun:
    scenario: ScenarioSpec
    effective_duration_s: float
    steady_packets: tuple[PacketRecord, ...]
    nodes: tuple[NodeRecord, ...]
    transient_discarded_count: int
    steady_generated_count: int
    steady_transmitted_count: int
    steady_delivered_count: int
    steady_dc_blocked_count: int
    total_steady_energy_j: float

    @property
    def pdr_end_to_end(self) -> float: ...

    @property
    def pdr_phy(self) -> float: ...


class WarmupFilter:
    """Pure service discarding transient cold-start records (CA-006, Jain ch. 24)."""

    def apply(self, run: SimulationRun) -> SteadyStateRun: ...
```

### Passo 3: Calculador Analítico de *Time-on-Air* (`src/core/services/lora_toa.py`)

Conforme `LoraPhy::GetTimeOnAir` (`sim-ns3/ns-3.48/src/lorawan/model/lora-phy.cc`, linhas 110–154), para $\mathrm{SF} \in \{7, \dots, 12\}$, $\mathrm{BW} = 125\,000\text{ Hz}$, $\mathrm{CR} = 1$ ($4/5$), $n_{\text{pre}} = 8$, cabeçalho explícito ($H = 0$), $\mathrm{CRC} = 1$ e otimização de baixa taxa $\mathrm{DE} = \mathbb{I}(\mathrm{SF} \ge 11 \land \mathrm{BW} = 125\,000)$:

$$T_{\text{sym}} = \frac{2^{\mathrm{SF}}}{\mathrm{BW}}, \qquad T_{\text{preamble}} = (n_{\text{pre}} + 4{,}25)\,T_{\text{sym}}$$

$$N_{\text{payload}} = 8 + \max\!\left(\left\lceil \frac{8\,\mathrm{PL} - 4\,\mathrm{SF} + 28 + 16\,\mathrm{CRC} - 20\,H}{4\,(\mathrm{SF} - 2\,\mathrm{DE})} \right\rceil (\mathrm{CR} + 4),\; 0\right), \qquad \mathrm{ToA} = T_{\text{preamble}} + N_{\text{payload}}\,T_{\text{sym}}$$

> **Fidelidade ao `lorawan` 0.3.7 vs. LoRaWAN 1.0.4:** em `end-device-lorawan-mac.cc` (linhas 594–605), o módulo serializa `LorawanMacHeader` (`1 B`) + `LoraFrameHeader` (`8 B` com `FPort`, total `9 B` sem `FOpts`) e omite os `4 B` de `MIC` (`/// TODO: Add MIC`). Assim, para `payload_bytes = 20`, o simulador calcula o `ToA` e o *duty cycle* sobre $\mathrm{PL} = 29\text{ B}$ (`mac_overhead_bytes = 9`, padrão do calculador), enquanto o quadro LoRaWAN 1.0.4 completo possui $\mathrm{PL} = 33\text{ B}$ (`mac_overhead_bytes = 13`).

| SF | $T_{\text{sym}}$ (ms) | `DE` | $\mathrm{ToA}$ `lorawan` 0.3.7 ($\mathrm{PL}=29\text{ B}$) | Ciclo 1% DC ($100 \times \mathrm{ToA}$) | $\mathrm{ToA}$ LoRaWAN 1.0.4 ($\mathrm{PL}=33\text{ B}$) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **SF7** | 1,024 | 0 | **66,816 ms** | 6,68 s | 71,936 ms |
| **SF8** | 2,048 | 0 | **123,392 ms** | 12,34 s | 133,632 ms |
| **SF9** | 4,096 | 0 | **226,304 ms** | 22,63 s | 246,784 ms |
| **SF10** | 8,192 | 0 | **411,648 ms** | 41,16 s | 452,608 ms |
| **SF11** | 16,384 | 1 | **905,216 ms** | 90,52 s | 987,136 ms |
| **SF12** | 32,768 | 1 | **1646,592 ms** | 164,66 s | 1810,432 ms |

```python
SPEED_OF_LIGHT_M_S: float = 299_792_458.0


class LoraToaCalculator:
    """Analytical LoRa CSS Time-on-Air and propagation delay model (RNF-007)."""

    @staticmethod
    def time_on_air_s(
        spreading_factor: int,
        app_payload_bytes: int,
        *,
        mac_overhead_bytes: int = 9,
        bandwidth_hz: int = 125_000,
        coding_rate: int = 1,
        preamble_symbols: int = 8,
        explicit_header: bool = True,
        crc_enabled: bool = True,
    ) -> float: ...

    @classmethod
    def expected_uplink_delay_s(
        cls,
        spreading_factor: int,
        app_payload_bytes: int,
        distance_m: float,
        *,
        mac_overhead_bytes: int = 9,
        bandwidth_hz: int = 125_000,
    ) -> float: ...

    @classmethod
    def duty_cycle_cycle_window_s(
        cls,
        spreading_factor: int,
        app_payload_bytes: int,
        *,
        duty_cycle_fraction: float = 0.01,
        mac_overhead_bytes: int = 9,
    ) -> float: ...
```

### Passo 4: Auditor de Calibração (`src/core/services/calibration_auditor.py`)

Como o esquema [ct-003-metrics.schema.json](../../configs/schemas/ct-003-metrics.schema.json) fixa 11 colunas em `packets.csv` com `timestamp_s` registrando o instante de geração/enfileiramento $t_{\text{gen}}$ ([ADR-003 §3](../adr/003-mitigacao-riscos-simulacao-lorawan.md), sem coluna `rx_timestamp_s`), a validação de atraso em `D-SINGLE` (**CA-003**) não deve comparar duas fórmulas Python entre si, mas verificar empiricamente nos dados emitidos pelo C++ que **não houve atraso de adiamento MAC** ($|(t_{k+1} - t_k) - T_{\text{app}}| < 1\text{ ms}$ entre transmissões consecutivas e $P_{\text{dc}} = 0$), condição sob a qual o atraso físico no `SimpleGatewayLoraPhy` reduz-se a $\bar{D} = \mathrm{ToA}(\mathrm{SF}) + d / c$ (diferindo de $\mathrm{ToA}(\mathrm{SF})$ por $d / c \le 6{,}7\,\mu\text{s} \ll 1\text{ ms}$).

`CalibrationAuditor` produz `CalibrationReport` (`@dataclass(frozen=True, slots=True)`):

- `scenario_id: str`, `sf_strategy: SfStrategy`, `n_devices: int`, `warmup_seconds: float`, `effective_duration_s: float`;

- `pdr_end_to_end: float`, `pdr_phy: float`, `mean_analytic_delay_s: float` e `max_inter_tx_jitter_s: float` (máximo $|(t_{k+1} - t_k) - T_{\text{app}}|$ para cenários de nó único);

- `nodes_sf_changed_count: int`, `nodes_sf_changed_fraction: float` (fração de nós em `nodes.csv` com `sf_final != sf_initial`, [ADR-003 §1](../adr/003-mitigacao-riscos-simulacao-lorawan.md)), 

`mean_sf_final: float` e `steady_sf_drift: float` ($|\overline{\mathrm{SF}}_{\text{2ª metade}} - \overline{\mathrm{SF}}_{\text{1ª metade}}|$ em $[T_{\text{warmup}}, T_{\text{sim}}]$, 

indicador diagnóstico de fila residual de *downlink* do gateway);

- `evaluate_run(self, run: SimulationRun) -> CalibrationReport`;

- `assert_d_single_ca003(self, run: SimulationRun, *, tolerance_s: float = 0.001) -> CalibrationReport` (exige `n_devices == 1`, `pdr_end_to_end >= 0.99`, `steady_dc_blocked_count == 0`, ausência de `COLLISION`, `max_inter_tx_jitter_s < tolerance_s` e $|(\mathrm{ToA} + d/c) - \mathrm{ToA}| < \text{tolerance\_s}$).

Prompt na `agy` e validação estática imediata:

> `Implemente warmup_filter.py (SteadyStateRun, WarmupFilter), lora_toa.py (LoraToaCalculator) e calibration_auditor.py (CalibrationReport, CalibrationAuditor) em src/core/services/, exportando-os em src/core/services/__init__.py e src/core/__init__.py. Cumpra RNF-007 (zero E/S), mypy --strict (Python 3.14) e ruff.`

```bash
ruff check src/core
ruff format --check src/core
mypy --strict src/core
pytest tests/unit/test_rnf007_core_isolation.py
```

## 3. [EP-05] - Tarefa 5.2: Validação da Topologia Base e Execução dos Testes Degenerados (Jain, Cap. 25 — `CA-003`)

### Passo 1: Critérios de Aceitação dos Ensaios Degenerados e Topológicos

| Ensaio | Configuração (`CT-001`) | Invariantes Físicas e Estatísticas | Rastreabilidade |
| :--- | :--- | :--- | :--- |
| **`D-SINGLE`** | `n_devices=1`, `DISTANCE`, `app_period_s=600`, `radius_m=2000`, `duty_cycle=true` | `COLLISION == 0`, `DUTY_CYCLE_BLOCKED == 0`, **`pdr_end_to_end >= 0.99` (`1.00`)**, `max_inter_tx_jitter_s < 1 ms` e atraso coincidente com `ToA(SF)` ($\pm 1\text{ ms}$) | `RF-001`, `RF-006`, **`CA-003`**, `ADR-003` |
| **`D-NEAR`** | `n_devices=5`, `DISTANCE`, `app_period_s=600`, `radius_m=100`, `duty_cycle=true` | `0 <= distance_m <= 100.0` em todos os nós, **`sf_initial == sf_final == 7`**, `UNDER_SENSITIVITY == 0` | `RF-001`, `RF-002`, `RF-006` |
| **`D-SF12`** | `n_devices=100`, `FIXED_SF12`, `app_period_s=600`, `radius_m=2000`, `duty_cycle=true` | **`sf_initial == sf_final == 12`** nos 100 nós, `ToA = 1646,592 ms` ($\approx 24{,}6\times \text{SF7}$) e ocorrência de `COLLISION > 0` por vulnerabilidade ALOHA | `RF-004`, `RF-006`, `CA-004` |
| **Topologia Base & `E-R`** | `n_gateways=1`, `radius_m=2000` / `6000`, `n_channels=3`, `payload_bytes=20` | `distance_m <= radius_m` em 100% dos nós; `channel_hz` restrito a `{868100000, 868300000, 868500000}` Hz | `RF-001`, `RF-002`, `ADR-002`, `ADR-004` |

### Passo 2: Execução e Auditoria dos Testes Degenerados no Terminal Ubuntu

```bash
rm -rf /tmp/s5_degenerate

python -m src.adapters.driving.cli run-campaign \
  --campaign configs/campaigns/main_factorial.yaml \
  --campaign-id s5_deg \
  --only-degenerate \
  --workers 3 \
  --output-root /tmp/s5_degenerate

python - <<'PY'
from pathlib import Path
from src.adapters.driven import FileSystemResultsAdapter
from src.core.services import CalibrationAuditor, WarmupFilter

repo = FileSystemResultsAdapter(output_root=Path("/tmp/s5_degenerate"))
wf = WarmupFilter()
auditor = CalibrationAuditor()
eu868_hz = {868_100_000.0, 868_300_000.0, 868_500_000.0}

for scen_id in (
    "d_single_n1_distance_p600_r01",
    "d_near_rad100_n5_distance_p600_r01",
    "d_sf12_n100_fixed_sf12_p600_r01",
):
    run = repo.load_run("s5_deg", scen_id)
    steady = wf.apply(run)
    rep = auditor.evaluate_run(run)
    assert all(p.timestamp_s >= run.scenario.warmup_seconds for p in steady.steady_packets)
    assert all(n.distance_m <= run.scenario.topology.radius_m + 1e-6 for n in run.nodes)
    assert {p.channel_hz for p in run.packets}.issubset(eu868_hz)
    print(
        f"[{scen_id}] discarded={steady.transient_discarded_count} "
        f"steady_tx={steady.steady_transmitted_count} PDR_e2e={steady.pdr_end_to_end:.4f} "
        f"delay_ms={rep.mean_analytic_delay_s * 1000:.3f} energy_j={steady.total_steady_energy_j:.4f}"
    )

auditor.assert_d_single_ca003(repo.load_run("s5_deg", "d_single_n1_distance_p600_r01"))
assert all(n.sf_initial == 7 and n.sf_final == 7 for n in repo.load_run("s5_deg", "d_near_rad100_n5_distance_p600_r01").nodes)
assert all(n.sf_initial == 12 and n.sf_final == 12 for n in repo.load_run("s5_deg", "d_sf12_n100_fixed_sf12_p600_r01").nodes)
print("[PASS] CA-003 (D-SINGLE), D-NEAR (SF7), D-SF12 (SF12) e frequências EU868 validados.")
PY
```

## 4. [EP-05] - Tarefa 5.3: Calibração Científica do `ADR`, *Duty Cycle* (`E-DC`) e Energia Estacionária ([ADR-003](../adr/003-mitigacao-riscos-simulacao-lorawan.md))

Em [sf-allocation-strategy.cc](../../sim-ns3/model/sf-allocation-strategy.cc), `AdrSfStrategy::Configure` inicializa os dispositivos em `DR0` (`SF12`, `14 dBm`) com bit `ADR` ativo, cabendo ao `ns3::AdrComponent` no *Network Server* enviar comandos `LinkADRReq` nas janelas `RX1`/`RX2`.

### Passo 1: Calibração de Convergência do `ADR` (`adrHistoryRange` e Janela Temporal)

A dinâmica de convergência do `ADR` no módulo `lorawan` 0.3.7 resulta da composição de dois mecanismos:

1. **Gatilho de histórico no servidor (`adr-component.cc`, linha 101):** com `HistoryRange = 20` (padrão upstream), o servidor ignora pedidos de ajuste enquanto não acumular 20 pacotes por nó. Em $T_{\text{app}} = 600\text{ s}$ e $T_{\text{sim}} = 4200\text{ s}$ (7 pacotes/nó), **0% dos nós convergem** (`sf_final = 12` em todos os dispositivos). Estender $T_{\text{sim}}$ para $> 21\,000\text{ s}$ mantendo `HistoryRange = 20` eleva o tempo de CPU em $N = 2000$ para $> 70\text{ s}$ por execução, penalizando **RNF-002**.
2. **Serialização por *duty cycle* de *downlink* do gateway:** como `AdrComponent` utiliza `CombiningMethod = MAXIMUM`, configurar **`adrHistoryRange = 4`** permite estimar a margem de enlace após 4 recepções ($t \le 240\text{ s}$ em $T_{\text{app}} = 60\text{ s}$ e $t \le 2400\text{ s}$ em $T_{\text{app}} = 600\text{ s}$). Uma vez atingido o 4º pacote, o envio dos comandos `LinkADRReq` em `SF12` é regulado pelo *duty cycle* do gateway (`1%` na sub-banda `g1` em `RX1` e `10%` em `g3` em `RX2`):
   - Sob **`warmup_seconds: 3000`** e **`duration_seconds: 6600`** (preservando **exatamente $T_{\text{eff}} = 3600\text{ s}$** de medição em todos os 45 pontos experimentais, sem alterar `CT-001`), em $N = 100$ mais de **90% dos dispositivos** convergem de `SF12` para `SF7–SF9` ($\overline{\mathrm{SF}}_{\text{final}} \approx 7{,}15\text{–}7{,}30$), reduzindo a energia estacionária em mais de $3\times$.
   - Sob alta densidade ($N \in \{500, 1000, 2000\}$), a fila de *downlink* limitada pelo *duty cycle* restringe fisicamente a fração de nós adaptados — fenômeno real do LoRaWAN Classe A avaliado nas hipóteses $H_2$ e $H_3$ (`E-DC`). Por essa razão, `steady_sf_drift` deve ser tratado como **indicador diagnóstico observável**, e não como bloqueio artificial em cenários saturados.

> **Alinhamento obrigatório com `smoke_sprint3.py`:** em [smoke_sprint3.py](../../sim-ns3/scripts/smoke_sprint3.py) (linhas 94–95), os casos `adr60` e `adr60_long` testavam linearidade energética com `warmupSeconds = 600`. Ao alterar o padrão de `adrHistoryRange` em [lorawan-eval-scenario.cc](../../sim-ns3/scenarios/lorawan-eval-scenario.cc) de `20` para `4`, a janela `[600, 4200]` passa a capturar a migração ativa `SF12 -> SF7`, divergindo da janela já convergida `[4200, 7800]`. Atualize conjuntamente `adr60` e `adr60_long` em `smoke_sprint3.py` para `warmupSeconds = 3000` (`durationSeconds = 6600` e `10200`, mantendo razão $7200 / 3600 = 2{,}0$) ou fixe `adrHistoryRange = 20` naquele teste legado de regressão.

Solicite à `agy` o plano e a aplicação controlada da calibração:

> `/plan Calibre os parâmetros de convergência do ADR conforme ADR-003 §1 sem alterar os esquemas JSON Schema CT-001..003: (1) compare empiricamente adrHistoryRange=20 (warmup=600, duration=4200) vs adrHistoryRange=4 (warmup=3000, duration=6600) em T_app=60s e 600s (N=100, N=500 e E-R com radius_m=6000); (2) ajuste o valor padrão adrHistoryRange=4 em sim-ns3/scenarios/lorawan-eval-scenario.cc mantendo a flag --adrHistoryRange e alinhe warmupSeconds dos casos adr60/adr60_long em sim-ns3/scripts/smoke_sprint3.py; (3) atualize warmup_seconds: 3000 e duration_seconds: 6600 em configs/default_scenario.yaml e configs/campaigns/main_factorial.yaml (mantendo T_eff = 3600 s); e (4) documente os valores calibrados em docs/adr/003-mitigacao-riscos-simulacao-lorawan.md e docs/md/sdd-lorawan.md (Regra 3 de estrutura_pasta.md).`

Após aprovar o plano via `/artifact`, recompile o binário C++ sem *warnings* (**RNF-004**) e valide a regressão da Sprint 3:

```bash
clang-format -i sim-ns3/scenarios/lorawan-eval-scenario.cc
(cd sim-ns3/ns-3.48 && ./ns3 build lorawan-eval-scenario -j "$(nproc)")
python sim-ns3/scripts/smoke_sprint3.py
```

### Passo 2: Validação Cruzada C++/Python do `ToA`, *Duty Cycle* (`CA-004`, `RF-007`) e Bloco `E-DC`

Execute três verificações complementares em `/tmp/s5_dc_check`:
1. **Enquadramento não tautológico do `ToA` C++ (`PL = 29 B` $\implies 100 \times \mathrm{ToA}_{\text{SF12}} = 164{,}6592\text{ s}$):** com 1 nó em `FIXED_SF12` e 1 canal (`n_channels = 1`), `app_period_s = 80 s` força sobrescrita de fila (`DUTY_CYCLE_BLOCKED > 0`), enquanto `app_period_s = 165 s` ($> 164{,}66\text{ s}$, mas $< 181{,}04\text{ s}$ de `PL = 33 B`) produz **`DUTY_CYCLE_BLOCKED == 0`**, comprovando experimentalmente a equivalência exata entre `LoraToaCalculator` (`mac_overhead_bytes = 9`) e `LoraPhy::GetTimeOnAir`.
2. **Chaveamento regulatório (`RF-007`):** em `FIXED_SF12` ($N = 100$, $T_{\text{app}} = 60\text{ s}$), `duty_cycle_enabled = false` elimina 100% dos bloqueios presentes em `duty_cycle_enabled = true`.
3. **Sensibilidade do bloco `E-DC` ($N = 500$, `ADR`, $T_{\text{app}} = 60\text{ s}$):** quantifica o aumento de nós convergidos e entregas quando a restrição de 1% é removida, contraposto ao aumento de transmissões e energia dissipada:

```bash
rm -rf /tmp/s5_dc_check

python - <<'PY'
from dataclasses import replace
from pathlib import Path
from src.adapters.driven import (
    FileSystemResultsAdapter,
    JsonSchemaContractValidator,
    SubprocessNs3Adapter,
    YamlConfigLoader,
)
from src.adapters.driving import ExperimentOrchestrator
from src.core.domain import LoraSettings, Region, SfStrategy, TopologyConfig, TrafficConfig
from src.core.services import CalibrationAuditor, WarmupFilter

out_root = Path("/tmp/s5_dc_check")
val = JsonSchemaContractValidator()
base = YamlConfigLoader(val).load_scenario(Path("configs/default_scenario.yaml"))
orch = ExperimentOrchestrator(
    runner=SubprocessNs3Adapter(validator=val),
    repository=FileSystemResultsAdapter(output_root=out_root, validator=val),
)
wf = WarmupFilter()
aud = CalibrationAuditor()

# 1. Enquadramento C++ <-> Python do ToA em SF12 (1 canal: 164,66s)
s_p80 = replace(
    base,
    scenario_id="toa_sf12_1ch_p80",
    duration_seconds=600.0,
    warmup_seconds=60.0,
    topology=TopologyConfig(radius_m=500.0, n_gateways=1, n_devices=1),
    lora_settings=LoraSettings(Region.EU868, 1, SfStrategy.FIXED_SF12, True, False),
    traffic=TrafficConfig(app_period_s=80.0, payload_bytes=20),
)
s_p165 = replace(
    s_p80,
    scenario_id="toa_sf12_1ch_p165",
    traffic=TrafficConfig(app_period_s=165.0, payload_bytes=20),
)
run_p80 = orch.run_single(s_p80, "toa_bracket")
run_p165 = orch.run_single(s_p165, "toa_bracket")
assert wf.apply(run_p80).steady_dc_blocked_count > 0
assert wf.apply(run_p165).steady_dc_blocked_count == 0
print("[PASS] Enquadramento ToA C++ (SF12, PL=29B -> 164.66s): p=80s bloqueia, p=165s sem bloqueio.")

# 2. Chaveamento RF-007 em SF12 (N=100, p=60s)
sf12_on = replace(
    base,
    scenario_id="cal_sf12_p60_dc_on",
    duration_seconds=1800.0,
    warmup_seconds=300.0,
    lora_settings=LoraSettings(Region.EU868, 3, SfStrategy.FIXED_SF12, True, False),
    traffic=TrafficConfig(app_period_s=60.0, payload_bytes=20),
)
sf12_off = replace(
    sf12_on,
    scenario_id="cal_sf12_p60_dc_off",
    lora_settings=LoraSettings(Region.EU868, 3, SfStrategy.FIXED_SF12, False, False),
)
assert wf.apply(orch.run_single(sf12_on, "dc_pair")).steady_dc_blocked_count > 0
assert wf.apply(orch.run_single(sf12_off, "dc_pair")).steady_dc_blocked_count == 0
print("[PASS] RF-007 chaveamento de duty cycle (1% vs 100%) confirmado.")

# 3. Sensibilidade E-DC (N=500, ADR, p=60s)
adr_on = replace(
    base,
    scenario_id="cal_n500_adr_p60_dc_on",
    topology=TopologyConfig(radius_m=2000.0, n_gateways=1, n_devices=500),
    lora_settings=LoraSettings(Region.EU868, 3, SfStrategy.ADR, True, False),
    traffic=TrafficConfig(app_period_s=60.0, payload_bytes=20),
)
adr_off = replace(
    adr_on,
    scenario_id="cal_n500_adr_p60_dc_off",
    lora_settings=LoraSettings(Region.EU868, 3, SfStrategy.ADR, False, False),
)
rep_on = aud.evaluate_run(orch.run_single(adr_on, "edc_pair"))
rep_off = aud.evaluate_run(orch.run_single(adr_off, "edc_pair"))
print(
    f"[E-DC N=500] DC ON: sf_changed={rep_on.nodes_sf_changed_fraction:.1%}, "
    f"PDR_e2e={rep_on.pdr_end_to_end:.4f} | "
    f"DC OFF: sf_changed={rep_off.nodes_sf_changed_fraction:.1%}, "
    f"PDR_e2e={rep_off.pdr_end_to_end:.4f}"
)
PY
```

### Passo 3: Verificação de Invariância ao *Warm-up* e Linearidade de `energy_j` (`CA-006`)

Confirme em regime estacionário (`DISTANCE`, $N = 100$, $T_{\text{app}} = 60\text{ s}$) que `energy_j` independe de $T_{\text{warmup}}$ para $T_{\text{eff}} = 1800\text{ s}$ fixo (desvio $< 5\%$) e dobra quando $T_{\text{eff}}$ passa de $1800\text{ s}$ para $3600\text{ s}$ (razão $\in [1{,}90;\, 2{,}10]$):

```bash
rm -rf /tmp/s5_energy_ca006

python - <<'PY'
from dataclasses import replace
from pathlib import Path
from src.adapters.driven import (
    FileSystemResultsAdapter,
    JsonSchemaContractValidator,
    SubprocessNs3Adapter,
    YamlConfigLoader,
)
from src.adapters.driving import ExperimentOrchestrator
from src.core.domain import LoraSettings, Region, SfStrategy, TrafficConfig
from src.core.services import WarmupFilter

out_root = Path("/tmp/s5_energy_ca006")
val = JsonSchemaContractValidator()
base = YamlConfigLoader(val).load_scenario(Path("configs/default_scenario.yaml"))
orch = ExperimentOrchestrator(
    runner=SubprocessNs3Adapter(validator=val),
    repository=FileSystemResultsAdapter(output_root=out_root, validator=val),
)
wf = WarmupFilter()

common = dict(
    lora_settings=LoraSettings(Region.EU868, 3, SfStrategy.DISTANCE, True, False),
    traffic=TrafficConfig(app_period_s=60.0, payload_bytes=20),
)
s1 = replace(base, scenario_id="e_w600_eff1800", warmup_seconds=600.0, duration_seconds=2400.0, **common)
s2 = replace(base, scenario_id="e_w1800_eff1800", warmup_seconds=1800.0, duration_seconds=3600.0, **common)
s3 = replace(base, scenario_id="e_w600_eff3600", warmup_seconds=600.0, duration_seconds=4200.0, **common)

e1 = wf.apply(orch.run_single(s1, "energy")).total_steady_energy_j
e2 = wf.apply(orch.run_single(s2, "energy")).total_steady_energy_j
e3 = wf.apply(orch.run_single(s3, "energy")).total_steady_energy_j

warmup_diff = abs(e2 - e1) / e1
scale_ratio = e3 / e1
assert warmup_diff < 0.05, f"Contaminação de warm-up: diff={warmup_diff:.4f}"
assert 1.90 <= scale_ratio <= 2.10, f"Escalonamento fora da faixa: ratio={scale_ratio:.4f}"
print(
    f"[PASS] CA-006 Energia -> E1={e1:.3f}J, E2={e2:.3f}J (diff={warmup_diff:.2%}), "
    f"E3={e3:.3f}J (ratio={scale_ratio:.4f})"
)
PY
```

## 5. [EP-05] - Tarefa 5.4: Subcomando CLI `audit-calibration` e Aferição Computacional (`RNF-002`)

### Passo 1: Subcomando `audit-calibration` (`src/adapters/driving/cli.py`)

Estenda [cli.py](../../src/adapters/driving/cli.py) com `audit-calibration --campaign-dir <path>`:
1. Percorre subdiretórios `<scenario_id>/` ordenados, carregando cada `SimulationRun` via `FileSystemResultsAdapter.load_run`;
2. Executa `PacketConservationChecker.verify` (**CA-004**), `WarmupFilter.apply` (**CA-006**) e `CalibrationAuditor.evaluate_run` (acionando `assert_d_single_ca003` se `scenario_id` iniciar por `d_single_`);
3. Imprime linha por cenário (`scenario_id`, `n_devices`, `sf_strategy`, `PDR_e2e`, `sf_changed%`, `mean_sf_final`, `steady_sf_drift`, `energy_j`, `wall_clock_s`) e rodapé agregado (`runs`, `mean/max/sum wall_clock_s` e tamanho total em `MB`), retornando `exit code 0` (ou `1` em violação de contrato/critério).

Prompt na `agy`:

> `Implemente o subcomando audit-calibration --campaign-dir <path> em src/adapters/driving/cli.py integrando FileSystemResultsAdapter, PacketConservationChecker, WarmupFilter e CalibrationAuditor, mantendo conformidade com mypy --strict e ruff.`

### Passo 2: Benchmark Estratificado em CPU Híbrida (2P+8E) e Projeção das 1350 Execuções (`RNF-002`)

Conforme caracterizado em [nota.md](nota.md), o host experimental (**Intel Core i7-1355U**) possui **10 núcleos físicos (`2 P-cores` SMT a até 5,0 GHz + `8 E-cores` a até 3,7 GHz = 12 CPUs lógicas)** sob envelope térmico móvel (série `U`, 12 MiB de L3). Para eliminar duas distorções clássicas em CPUs híbridas — (i) contenção SMT/L3 ao usar `11–12` *threads* e (ii) viés de cauda (*straggler effect*) de um lote único de 10 corridas frente ao regime estacionário de **1350 execuções** ($270$ por nível de $N \in \{100, 250, 500, 1000, 2000\}$, sendo $120$ em $T_{\text{app}} = 60\text{ s}$ e $150$ em $T_{\text{app}} = 600\text{ s}$) — o benchmark abaixo:
1. Aferi a linha de base sequencial real (`1` *worker* em P-core) sobre os 10 estratos (`r01`), medindo tempo de referência sem contenção e volume em disco por estrato;
2. Compara empiricamente os *pools* candidatos **`workers ∈ {9, 10, 11}`** (incluindo `recommend_parallel_workers() == 10` núcleos físicos vs. `11` *threads* lógicas) sobre 2 ondas estratificadas (`20` execuções `r01..r02`, despachadas em ordem **LPT** pelo `ExperimentOrchestrator`);
3. Projeta o tempo de parede da Sprint 6 pela **vazão paralela efetiva observada** (*speedup* real sob o envelope térmico do pacote híbrido), e não por divisão linear ideal por `workers`:

```bash
rm -rf /tmp/s5_benchmark

python - <<'PY'
from dataclasses import replace
from pathlib import Path
import time
from src.adapters.driven import (
    FileSystemResultsAdapter,
    JsonSchemaContractValidator,
    SubprocessNs3Adapter,
    YamlConfigLoader,
    detect_physical_cpu_count,
    recommend_parallel_workers,
    resolve_git_provenance,
    resolve_host_info,
)
from src.adapters.driving import ExperimentOrchestrator, ProcessWorkerConfig
from src.core.services import CampaignExpander


def main() -> None:
    out_root = Path("/tmp/s5_benchmark")
    val = JsonSchemaContractValidator()
    camp = YamlConfigLoader(val).load_campaign_dict(
        Path("configs/campaigns/main_factorial.yaml")
    )
    all_specs = {s.scenario_id: s for s in CampaignExpander().expand(camp)}

    git_commit, git_dirty = resolve_git_provenance()
    host = resolve_host_info()
    phys_cores = detect_physical_cpu_count()
    auto_workers = recommend_parallel_workers(
        logical_cpus=host.cpu_count,
        physical_cores=phys_cores,
    )
    runner = SubprocessNs3Adapter(
        validator=val, git_commit=git_commit, git_dirty=git_dirty, host=host
    )
    repo = FileSystemResultsAdapter(output_root=out_root, validator=val)
    wcfg = ProcessWorkerConfig(
        ns3_binary_path=runner.binary_path,
        output_root=repo.output_root,
        schemas_dir=val.schemas_dir,
        git_commit=git_commit,
        git_dirty=git_dirty,
        host=host,
    )
    orch = ExperimentOrchestrator(runner=runner, repository=repo, worker_config=wcfg)

    # 1. Varredura multi-onda (22 cenarios em N in {250, 500}) para w in {1, 9, 10, 11}
    sweep_batch = [
        all_specs[f"fact_n{n}_{strat}_p{p}_r{r:02d}"]
        for n in (250, 500)
        for strat in ("random", "distance", "adr")
        for p in (60, 600)
        for r in (1, 2)
    ][:22]
    t0 = time.perf_counter()
    orch.run_campaign(sweep_batch, campaign_id="sweep_seq", max_workers=1)
    seq_sweep_s = time.perf_counter() - t0

    candidates = sorted(
        {max(1, auto_workers - 1), auto_workers, max(1, host.cpu_count - 1)}
    )
    sweep_results: dict[int, tuple[float, float]] = {}
    for w in candidates:
        tw0 = time.perf_counter()
        orch.run_campaign(sweep_batch, campaign_id=f"sweep_w{w}", max_workers=w)
        wall_s = time.perf_counter() - tw0
        sweep_results[w] = (wall_s, seq_sweep_s / wall_s)
        print(f"[w={w:2d}] 22-run LPT={wall_s:.2f}s | speedup={seq_sweep_s / wall_s:.2f}x")

    best_w = max(sweep_results, key=lambda w: sweep_results[w][1])
    best_speedup = sweep_results[best_w][1]

    # 2. Projecao estratificada nas 5 densidades (N in {100, 250, 500, 1000, 2000})
    strata_full = [
        all_specs[f"fact_n{n}_adr_p{p}_r01"]
        for n in (100, 250, 500, 1000)
        for p in (60, 600)
    ] + [
        all_specs[f"fact_n2000_{strat}_p600_r01"]
        for strat in ("distance", "random", "adr")
    ]
    strata_scaled_n2000_p60 = [
        replace(
            all_specs[f"fact_n2000_{strat}_p60_r01"],
            scenario_id=f"probe_n2000_{strat}_p60_r01",
            warmup_seconds=300.0,
            duration_seconds=660.0,
        )
        for strat in ("distance", "random", "adr")
    ]
    strata_metas = {
        m.scenario_id: m
        for m in orch.run_campaign(
            strata_full + strata_scaled_n2000_p60,
            campaign_id="bench_rnf002",
            max_workers=best_w,
        )
    }

    def dir_bytes(scen_id: str) -> int:
        return sum(
            f.stat().st_size for f in (out_root / "bench_rnf002" / scen_id).iterdir()
        )

    est_contended_cpu_s = 0.0
    est_total_bytes = 0
    for n in (100, 250, 500, 1000):
        id60, id600 = f"fact_n{n}_adr_p60_r01", f"fact_n{n}_adr_p600_r01"
        est_contended_cpu_s += (
            120 * strata_metas[id60].wall_clock_s
            + 150 * strata_metas[id600].wall_clock_s
        )
        est_total_bytes += 120 * dir_bytes(id60) + 150 * dir_bytes(id600)

    est_contended_cpu_s += (
        30 * 10.0 * strata_metas["probe_n2000_distance_p60_r01"].wall_clock_s
        + 30 * 10.0 * strata_metas["probe_n2000_random_p60_r01"].wall_clock_s
        + 60 * 10.0 * strata_metas["probe_n2000_adr_p60_r01"].wall_clock_s
        + 60 * strata_metas["fact_n2000_distance_p600_r01"].wall_clock_s
        + 30 * strata_metas["fact_n2000_random_p600_r01"].wall_clock_s
        + 60 * strata_metas["fact_n2000_adr_p600_r01"].wall_clock_s
    )
    est_total_bytes += (
        30 * 10 * dir_bytes("probe_n2000_distance_p60_r01")
        + 30 * 10 * dir_bytes("probe_n2000_random_p60_r01")
        + 60 * 10 * dir_bytes("probe_n2000_adr_p60_r01")
        + 60 * dir_bytes("fact_n2000_distance_p600_r01")
        + 30 * dir_bytes("fact_n2000_random_p600_r01")
        + 60 * dir_bytes("fact_n2000_adr_p600_r01")
    )
    est_wall_min = (est_contended_cpu_s / best_w) / 60.0
    print(
        f"Host logical={host.cpu_count} physical={phys_cores} auto={auto_workers} "
        f"| best_workers={best_w} (speedup={best_speedup:.2f}x)"
    )
    print(
        f"Projecao Sprint 6 (1350 runs, LPT, workers={best_w}): "
        f"~{est_wall_min:.1f} min ({est_wall_min / 60.0:.2f} h) | "
        f"~{est_total_bytes / (1024**2):.1f} MB"
    )


if __name__ == "__main__":
    main()
PY

python -m src.adapters.driving.cli audit-calibration \
  --campaign-dir /tmp/s5_benchmark/bench_rnf002
```

**Resultados Empíricos Homologados (`i7-1355U`, 10 núcleos físicos `2P+8E` / 12 *threads*):**

- **Varredura de paralelismo (22 corridas LPT):** `w = 1` = `102,93 s`; **`w = 9` = `40,26 s` (*speedup* `2,56x`, ótimo)**; `w = 10` = `42,64 s` (`2,41x`); `w = 11` = `49,85 s` (`2,07x`, `23,8%` mais lento que `w = 9` por contenção SMT nos P-cores e pressão no cache L3 de `12 MiB`).
- **Convergência calibrada do `ADR` (`adrHistoryRange = 4`, `warmup_seconds = 3000`, `duration_seconds = 6600`, $T_{\text{eff}} = 3600\text{ s}$):** em $N = 100$, `sf_changed = 97,0%` ($\overline{\mathrm{SF}}_{\text{final}} = 7{,}15$, `energy_j = 33,47 J` vs. `113,89 J` em `HR = 20`) para $T_{\text{app}} = 600\text{ s}$ e `sf_changed = 94,0%` ($\overline{\mathrm{SF}}_{\text{final}} = 7{,}30$, `PDR_e2e = 0,7353` vs. `0,1563`) para $T_{\text{app}} = 60\text{ s}$; em `E-R` ($R = 6000\text{ m}$), `sf_changed = 83,0%` ($\overline{\mathrm{SF}}_{\text{final}} = 9{,}78$).
- **Projeção ponderada da Sprint 6 (1350 corridas sob LPT e `--workers 9`):** **~522,3 min (~8,70 h)** de tempo de parede (dominado pela complexidade $O(N^2)$ de `LoraChannel::Send` e `LoraInterferenceHelper::CleanOldEvents` em $N = 2000$) e **~4825,2 MB (~4,71 GiB)** em disco.

## 6. [EP-05] - Tarefa 5.5: Suíte `pytest` da Sprint 5, Pipeline `./scripts/qa.sh`, Auditoria `agy -p` e Versionamento Git

### Passo 1: Matriz de Testes Automatizados (`tests/`)

Adicione os quatro módulos abaixo preservando integralmente os 57 testes das Sprints 1–4:

| Arquivo | Escopo e Asserções Principais | Rastreabilidade |
| :--- | :--- | :--- |
| `tests/unit/test_warmup_filter_ca006.py` | Exclusão estrita de `timestamp_s < warmup_seconds`, retenção da fronteira `timestamp_s == warmup_seconds`, desduplicação multi-gateway de `packet_id`, `pdr_end_to_end` vs. `pdr_phy` com `DUTY_CYCLE_BLOCKED` e soma `total_steady_energy_j`. | `RF-009`, `CA-006`, `ADR-003` |
| `tests/unit/test_lora_toa_calculator.py` | Valores exatos de `LoraToaCalculator.time_on_air_s` em `SF7..SF12` (`66,816 ms` a `1646,592 ms` para `PL=29 B`; `71,936 ms` a `1810,432 ms` para `PL=33 B`), `DE=1` restrito a SF11–SF12 em 125 kHz, janela de 1% DC e rejeição de parâmetros fora de faixa. | `RF-002`, `RF-007`, `CA-003` |
| `tests/unit/test_calibration_auditor.py` | `CalibrationAuditor.evaluate_run`, aprovação e rejeição de `assert_d_single_ca003` (`PDR < 0.99`, *jitter* MAC `>= 1 ms` ou bloqueio DC), cálculo de `nodes_sf_changed_fraction`/`steady_sf_drift` e subcomando CLI `audit-calibration`. | `CA-003`, `ADR-003`, `RNF-003` |
| `tests/integration/test_sprint5_calibration_e2e.py` | Integração real com `ns3.48-lorawan-eval-scenario-optimized`: (1) `D-SINGLE` cumprindo **CA-003**; (2) `D-NEAR` com 100% dos nós em SF7; (3) enquadramento não tautológico do `ToA` C++ em `SF12` (`p=80 s` com bloqueio vs. `p=165 s` sem bloqueio); (4) convergência real do `ADR` (`nodes_sf_changed_fraction >= 0.80` em $N=100$); e (5) invariância/linearidade de `energy_j` (**CA-006**). | `RF-001..002`, `RF-006..007`, `CA-003..004`, `CA-006`, `ADR-003` |

Prompt na `agy`:

> `Implemente test_warmup_filter_ca006.py, test_lora_toa_calculator.py, test_calibration_auditor.py e test_sprint5_calibration_e2e.py em tests/ sem remover testes existentes. Execute ./scripts/qa.sh e ajuste código/testes até obter 100% de aprovação com cobertura >= 85% em src/.`

### Passo 2: Limpeza de Temporários e Pipeline de QA no Terminal Ubuntu

```bash
rm -rf /tmp/s5_degenerate /tmp/s5_dc_check /tmp/s5_energy_ca006 /tmp/s5_benchmark
ls -la data/raw/
./scripts/qa.sh
```

### Passo 3: Auditoria *Headless* (`agy -p`) e Versionamento Git (`RNF-006`)

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval

agy -p "Audite a entrega da Sprint 5: (1) confirme via AST que src/core/ e src/ports/ respeitam RNF-007; (2) verifique WarmupFilter (CA-006), LoraToaCalculator (SF7..SF12, PL=29B/33B) e CalibrationAuditor (CA-003); (3) confirme convergência do ADR em N=100 (T_app=60s e 600s), aprovação de sim-ns3/scripts/smoke_sprint3.py e limpeza de data/raw/ (apenas .gitkeep); e (4) execute ./scripts/qa.sh reportando testes aprovados e cobertura em src/."

git status -s

git add \
  src/ \
  tests/ \
  configs/default_scenario.yaml \
  configs/campaigns/main_factorial.yaml \
  sim-ns3/scenarios/lorawan-eval-scenario.cc \
  sim-ns3/scripts/smoke_sprint3.py \
  docs/adr/003-mitigacao-riscos-simulacao-lorawan.md \
  docs/md/sdd-lorawan.md \
  docs/md/sprint05.md

git commit -m "feat(calibration): implementa WarmupFilter, LoraToaCalculator, auditoria ADR-003 e calibracao experimental (EP-05 Sprint 5, RF-001..002, RF-006..007, RF-009, RNF-002..004, RNF-007, CA-003..004, CA-006, ADR-003)"
```

## 7. Matriz de Homologação e Definição de Pronto (DoD)

| Critério | Verificação | Condição de Aprovação |
| :--- | :--- | :--- |
| **Isolamento do Domínio (`RNF-007`)** | `test_rnf007_core_isolation.py` | Zero *imports* de SO, subprocessos ou E/S em `src/core/` e `src/ports/` |
| **Descarte de *Warm-up* (`CA-006`)** | `test_warmup_filter_ca006.py` + E2E | Exclusão estrita de `timestamp_s < warmup_seconds`; `energy_j` invariante a $T_{\text{warmup}}$ e linear em $T_{\text{eff}}$ |
| **Teste Degenerado `D-SINGLE` (`CA-003`)** | `test_sprint5_calibration_e2e.py` + CLI | `pdr_end_to_end >= 0.99`, `COLLISION == 0`, *jitter* MAC `< 1 ms` e atraso $\approx \mathrm{ToA}(\mathrm{SF})$ |
| **Testes `D-NEAR`, `D-SF12` e `ToA` C++** | `test_sprint5_calibration_e2e.py` | `D-NEAR` 100% em SF7 ($d \le 100\text{ m}$); `D-SF12` 100% em SF12; limiar DC `p=80 s` vs. `165 s` confirmando `PL=29 B` |
| **Convergência do `ADR` (`ADR-003 §1`)** | `test_sprint5_calibration_e2e.py` + `smoke_sprint3.py` | `nodes_sf_changed_fraction >= 0.80` em $N=100$ ($T_{\text{app}} \in \{60, 600\}\text{ s}$) com $T_{\text{eff}} = 3600\text{ s}$ |
| **Aferição Computacional (`RNF-002`)** | Varredura `bench_seq`/`bench_w*` + `audit-calibration` | Comparação empírica `workers ∈ {9, 10, 11}` sob despacho LPT ([nota.md](nota.md)), *speedup* real e projeção de tempo/disco para 1350 runs |
| **Qualidade C++ e Python (`RNF-003..004`)** | `./ns3 build` + `./scripts/qa.sh` | Zero *warnings* C++; `ruff`, `mypy --strict`, `mdformat` e `pytest` (cobertura >= 85%) aprovados |

### Checklist Formal (DoD — Sprint 5)

- [x] **[Tarefa 5.1]** `WarmupFilter` (`CA-006`), `LoraToaCalculator` e `CalibrationAuditor` implementados em `src/core/services/` (`RNF-007`, `mypy --strict`).
- [x] **[Tarefa 5.2]** Topologia base ($R \in \{2000, 6000\}\text{ m}$, EU868, 3 canais, 20 B) e testes degenerados `D-SINGLE` (`CA-003`), `D-NEAR` e `D-SF12` homologados.
- [x] **[Tarefa 5.3]** Calibração do `ADR` (`adrHistoryRange = 4`, `warmup_seconds = 3000`, `duration_seconds = 6600`), regressão `smoke_sprint3.py`, enquadramento C++/Python do `ToA`, ensaio `E-DC` e estacionariedade energética (`CA-006`) concluídos e documentados no `ADR-003`/`SDD`.
- [x] **[Tarefa 5.4]** Subcomando CLI `audit-calibration` operacional e projeção empírica de CPU, `--workers` (`9` ótimo no `i7-1355U`) e disco (`RNF-002`) aferida.
- [x] **[Tarefa 5.5]** `./scripts/qa.sh` aprovado, `/tmp` limpo (`data/raw/` apenas com `.gitkeep`) e artefatos rastreados segundo `RNF-006`.

## 8. Transição para a Sprint 6 (29/12/2026 a 04/01/2027)

Homologada a calibração na Sprint 5, a **Sprint 6** executará integralmente as **1350 simulações** de [main_factorial.yaml](../../configs/campaigns/main_factorial.yaml) (`45` pontos × `30` replicações `RngRun = 1..30`) em `data/raw/main_factorial/` com despacho **LPT** anti-*straggler* via `python -m src.adapters.driving.cli run-campaign --campaign configs/campaigns/main_factorial.yaml --workers <BEST_WORKERS_OU_0>` (`--workers 0` seleciona automaticamente os `10` núcleos físicos do `i7-1355U`, [nota.md](nota.md)) e auditará 100% dos diretórios persistidos via `python -m src.adapters.driving.cli audit-calibration --campaign-dir data/raw/main_factorial`.
