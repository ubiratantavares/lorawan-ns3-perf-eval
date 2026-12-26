# Sprint 7 (05/01/2027 a 11/01/2027) — Métricas (HB/LB/JFI), Inferência Estatística de Raj Jain (IC 95% e Testes *t* Pareados) e Consolidação Analítica

- **Período:** 05/01/2027 a 11/01/2027

- **Épico:** `EP-06` (Processamento Estatístico e Visualização — domínio analítico e inferência)

- **Status:** Concluída (homologada com `147` testes e `7` artefatos auditados em `data/processed/`)

- **Fontes Normativas:** [plan.md](plan.md), [backlog.md](backlog.md), [sdd-lorawan.md](sdd-lorawan.md), [estrutura_pasta.md](estrutura_pasta.md),
  [termos-tecnicos-lorawan.md](termos-tecnicos-lorawan.md), [verbos.md](verbos.md), [guia_revisao.md](guia_revisao.md), [nota.md](nota.md),
  [proposta.tex](sbc-papers/proposta-parcial/proposta.tex), [ADR-001](adr/001-versao-ns3-e-modulo-lorawan.md), [ADR-002](adr/002-desenho-experimental.md),
  [ADR-003](adr/003-mitigacao-riscos-simulacao-lorawan.md), [ADR-004](adr/004-ambiente-build-cmake-e-ponte-scratch.md)

- **Insumos Consolidados:**

  - [sprint01.md](sprint01.md): `ns-3.48` + `lorawan` 0.3.7.

  - [sprint02.md](sprint02.md): SDD v1.0, contratos JSON Schema `CT-001..003` e Relatório Parcial (tag `v0.2-proposta-parcial`).

  - [sprint03.md](sprint03.md): binário C++ `ns3.48-lorawan-eval-scenario-optimized`.

  - [sprint04.md](sprint04.md): plataforma Python hexagonal com despacho LPT e proteção `CA-005`.

  - [sprint05.md](sprint05.md): `WarmupFilter` (`CA-006`), `LoraToaCalculator`, `CalibrationAuditor` (`CA-003`) e calibração `adrHistoryRange = 4`, `3000/6600 s` ($T\_{\\text{eff}} = 3600\\text{ s}$).

  - [sprint06.md](sprint06.md): `1350` execuções oficiais em `data/raw/main_factorial/` (`5400` arquivos, `4,80 GiB`), `git_commit` único `33374154c4a7b613e5fed12df6ffa35421396c0e`,
    `git_dirty = false`, manifesto SHA-256 `data/processed/sprint06_campaign_manifest.json`, `97` testes com `90,94%` de cobertura.

## Objetivo

A Sprint 7 inaugura o épico **EP-06**: converte as **1350 execuções** brutas da Sprint 6 em tabelas estatísticas segundo o protocolo de Raj Jain
(*The Art of Computer Systems Performance Analysis*, Caps. 12–15 e 22). Com `EP-01..05` concluídos, esta sprint encerra o último requisito funcional e o último critério de aceitação
pendentes em [sdd-lorawan.md](sdd-lorawan.md): **`RF-009`** e **`CA-007`**.

Restrições: isolamento do núcleo hexagonal (**RNF-007**), tipagem estática sem supressões (`mypy --strict`, **RNF-003**) e memória $O(\\text{max_workers})$ sobre os `4,80 GiB`
de CSVs brutos (**RNF-002**).

### Entregas

1. **Métricas estacionárias (`DOM-04` — `MetricsCalculator`):** agregação pura por `SimulationRun` (usa `WarmupFilter`, **CA-006**, e `LoraToaCalculator`):

   - *Higher is Better*: $\\mathrm{PDR}_{\\text{e2e}}$, $\\mathrm{PDR}_{\\text{phy}}$ e *goodput* $S$ (`bit/s`);

   - *Lower is Better*: atraso médio fim a fim $\\bar{D}$ (`ms`, espera MAC + atraso físico), energia por pacote entregue $E\_{\\text{pkt}}$ (`J/pacote`),
     taxa de colisão co-canal $R\_{\\text{coll}}$ e taxa de descartes por *duty cycle* $R\_{\\text{dc}}$;

   - equidade: *Jain's Fairness Index* ($\\mathrm{JFI}$) global e em três coroas concêntricas de distância ao gateway;

   - decomposição por Fator de Espalhamento (`SF7..SF12`).

1. **Inferência estatística (`DOM-02`, `DOM-04` — `ConfidenceInterval`, `StatisticalEngine`):**

   - média $\\bar{X}$, variância amostral $S_X^2$, desvio-padrão $S_X$ e IC 95% via *t* de Student ($n - 1 = 29$ graus de liberdade), validado de forma não tautológica
     contra `scipy.stats.t.interval` com tolerância $< 10^{-9}$ (**CA-007**);

   - mediana, `P10`, `P90` e $\\mathrm{SIQR}$;

   - testes *t* pareados por `RngRun` ($\\alpha = 0{,}05$) para $H_2$ e $H_3$;

   - ANOVA de três fatores com replicações ($5 \\times 3 \\times 2$, `900` execuções);

   - regressão em $\\ln(N)$ para $H_1$.

1. **Porta analítica e pipeline paralelo (`IAnalysisService`, `CampaignAnalysisService`, CLI `analyze-campaign`):** porta *driving* prevista em
   [plan.md §4.1](plan.md#41-arquitetura-hexagonal-na-plataforma-python) e [estrutura_pasta.md §1](estrutura_pasta.md#1-%C3%A1rvore-do-reposit%C3%B3rio);
   processa os `1350` diretórios com `--workers 9`, memória $O(\\text{max_workers})$ e exporta `7` artefatos determinísticos e atômicos em `data/processed/`.

1. **Homologação e rastreabilidade (`RNF-001`, `RNF-003`, `RNF-006`):** auditoria matemática das tabelas, backup comprimido fora do Git, ampliação da suíte `pytest`
   e aprovação de [scripts/qa.sh](../../scripts/qa.sh).

> **Fora do escopo (Sprint 8):** adaptador de visualização SBC (`matplotlib`/`seaborn`, PDF vetorial em alto contraste e escala de cinza) e Seção 5
> do Relatório Final (`EP-06` / `EP-07`, [backlog.md](backlog.md)).

## 1. Estado Atual (Sprints 1–6), Rastreabilidade e Pré-Verificação

### 1.1 Diagnóstico ao Término da Sprint 6

| Dimensão | Estado Verificado | Escopo da Sprint 7 |
| :--- | :--- | :--- |
| **Épicos (`EP-01..05`)** | 100% concluídos: ambiente (`EP-01`), SDD v1.0 + `CT-001..003` (`EP-02`), Relatório Parcial na tag `v0.2-proposta-parcial` (`EP-03`), motor C++ e orquestrador Python (`EP-04`), calibração e campanha de `1350` simulações (`EP-05`). | Iniciar `EP-06`: tabelas normalizadas para os gráficos da Sprint 8. |
| **Requisitos (`RF-001..009`)** | `RF-001..008` cumpridos; `RF-009` parcial (descarte de transiente por `WarmupFilter`, `3000/6600 s`). | Concluir **`RF-009`**: métricas por execução, IC 95% por ponto e testes *t* pareados. |
| **Domínio (`DOM-01..04`)** | `DOM-01` completo; `DOM-02` e `DOM-04` parciais (`CampaignExpander`, `PacketConservationChecker`, `WarmupFilter`, `LoraToaCalculator`, `CalibrationAuditor`, `CampaignCompletenessChecker`, `workload_scheduler`). | Implementar `ConfidenceInterval` (`DOM-02`), `MetricsCalculator` e `StatisticalEngine` (`DOM-04`). |
| **Portas e adaptadores** | `IExperimentOrchestrator`, `INs3SimulationRunner`, `IResultsRepository`; CLI `validate-campaign`, `run-scenario`, `run-campaign`, `audit-calibration`, `audit-campaign`. | Implementar `IAnalysisService`, `CampaignAnalysisService` e o subcomando `analyze-campaign`. |
| **Critérios (`CA-001..007`)** | `CA-001..006` homologados (`97` testes, `90,94%` de cobertura) e auditados nos `1350` diretórios. | Homologar **`CA-007`** (IC 95% vs. `scipy.stats.t.interval`, tolerância `1e-9`). |
| **Base experimental** | `1350` execuções (`900` `factors` + `150` `E-DC` + `300` `E-R`), `45` pontos × `30` runs, `4,80 GiB`, `git_commit` único, `git_dirty = false`, $P\_{\\text{succ}} \\ge 185$ em 100% das execuções. | Leitura somente-leitura; persistir artefatos em `data/processed/`. |

### 1.2 Decisões de Engenharia

1. **Janela estacionária parametrizada (`ADR-003 §1`).** Referências anteriores à calibração ([plan.md §5.2](plan.md#52-desenho-experimental-e-controle-estat%C3%ADstico-adr-002),
   [termos-tecnicos-lorawan.md §4](termos-tecnicos-lorawan.md#4-avalia%C3%A7%C3%A3o-de-desempenho-e-protocolo-estat%C3%ADstico-de-raj-jain), Tabela 2 de [proposta.tex](sbc-papers/proposta-parcial/proposta.tex))
   registram a janela nominal `600/4200 s`. A Sprint 5 recalibrou para `warmup_seconds = 3000` e `duration_seconds = 6600` ($T\_{\\text{eff}} = 3600\\text{ s}$, `adrHistoryRange = 4`,
   [sdd-lorawan.md §2](sdd-lorawan.md#2-requisitos-funcionais)). `MetricsCalculator` lê `warmup_seconds` e `effective_duration_s` de `ScenarioSpec` / `SteadyStateRun`, sem constantes temporais fixas.

1. **Geometria 3D na estratificação do JFI (`z_gw = 15,0 m`, `z_ed = 1,2 m`).** Conforme [lorawan-eval-scenario.cc](../../sim-ns3/scenarios/lorawan-eval-scenario.cc) e
   [metrics-tracker.cc](../../sim-ns3/helper/metrics-tracker.cc), `distance_m` é a distância euclidiana 3D: $d\_{3\\text{D}} = \\sqrt{r\_{2\\text{D}}^2 + 190{,}44}$.
   Nós na borda do disco atingem $\\sqrt{R^2 + 190{,}44}$ (`2000,0476 m` para $R = 2000\\text{ m}$; `6000,0159 m` para $R = 6000\\text{ m}$). Para não perder nós limítrofes,
   as coroas particionam $\[0, \\infty)$: `inner` ($0 \\le d \\le R/3$), `middle` ($R/3 < d \\le 2R/3$) e `outer` ($d > 2R/3$), de modo que $N\_{\\text{inner}} + N\_{\\text{middle}} + N\_{\\text{outer}} = N$.

1. **Reconstrução da espera MAC (`PostponeTransmission`) no atraso fim a fim $\\bar{D}$.** Em [metrics-tracker.cc](../../sim-ns3/helper/metrics-tracker.cc), `timestamp_s`
   registra o instante de geração $t\_{\\text{gen}, k}$ em envios imediatos e reagendados ([end-device-lorawan-mac.cc](../../sim-ns3/ns-3.48/src/lorawan/model/end-device-lorawan-mac.cc));
   `PeriodicSender` encerra em $T\_{\\text{sim}} = 6600\\text{ s}$ e `Simulator::Stop` drena transmissões pendentes até $6900\\text{ s}$. Os três canais EU868 (`868,1`, `868,3`, `868,5 MHz`)
   pertencem à sub-banda `g1` (`1%`, `LogicalLoraChannelHelper::AddEvent`). Rastrear cada nó desde $t = 0$ com o instante de liberação $t\_{\\text{free}, i}$ reconstrói o atraso de
   fila $\\Delta\_{\\text{mac}, k} = \\max(0, t\_{\\text{free}, i} - t\_{\\text{gen}, k})$ sem desvios (`0` divergências em `137.500` pacotes reais de `ADR` e `RANDOM`).
   O atraso é nulo com `duty_cycle_enabled == False` ou $T\_{\\text{app}} = 600\\text{ s}$; é positivo com $T\_{\\text{app}} = 60\\text{ s}$ e DC ativo para `SF11..SF12`, ou
   para `SF7..SF10` sob bloqueio residual após transição descendente do `ADR`. Reportam-se `mean_e2e_delay_ms` ($\\bar{D}$, [ADR-003 §3](adr/003-mitigacao-riscos-simulacao-lorawan.md),
   Eq. 4 de [proposta.tex](sbc-papers/proposta-parcial/proposta.tex)) e `mean_phy_delay_ms` ($\\mathrm{ToA} + d/c$).

1. **Guardas de denominador nulo.** Com `DISTANCE` e $R = 2000\\text{ m}$ (`realistic_channel = false`), 100% dos nós usam `SF7` ($P\_{\\text{tx,SF}} = 0$ para `SF8..SF12`).
   No contraste de $H_3$, o sistema `E-DC` (`DC Off`) tem `dc_block_rate == 0.0` em todas as replicações ($\\bar{Y} = 0$). Guardas: `collision_rate_sf = 0.0` se $P\_{\\text{tx,SF}} = 0$;
   `collision_share = 0.0` se $P\_{\\text{coll}} = 0$; `relative_gain_pct = None` se $|\\bar{Y}| \\le 10^{-15}$.

1. **Independência de `CA-007` e conformidade `mypy --strict` (`RNF-003`, `RNF-007`).** `scipy` (`1.18.1`) não possui *stubs* PEP-561 (`import-untyped` em `uv run mypy src/`),
   e delegar `StatisticalEngine` a `scipy.stats.t.interval` tornaria **CA-007** tautológico. A função beta incompleta regularizada $I_x(a, b)$ é implementada por frações contínuas
   de Lentz sobre `math.lgamma`, apenas com a biblioteca padrão do Python 3.14 (`src/core/` puro, zero `# type: ignore`), com erro $\\approx 1{,}1 \\times 10^{-16} \\ll 10^{-9}$ frente
   ao oráculo `scipy.stats` em `pytest`.

### 1.3 Matriz de Tarefas e Rastreabilidade SDD

| Tarefa | Escopo Técnico | Requisitos e Domínio | Contratos e Critérios |
| :--- | :--- | :--- | :--- |
| **7.1** | `/plan` na `agy`; `StatisticalAnalysisError`; `ConfidenceInterval` (`DOM-02`); `MetricsCalculator` (`src/core/services/metrics_calculator.py`: HB, LB, JFI global/3 coroas 3D, `SF7..SF12`) | `RF-004`, `RF-009`, `RNF-003`, `RNF-007`, `DOM-01..04`, `ADR-002`, `ADR-003` | `CT-001`, `CT-003`, `CA-004`, `CA-006` |
| **7.2** | `StatisticalEngine` (`src/core/services/statistical_engine.py`): média, variância, IC 95% *t*-Student, `P10`/`P50`/`P90`/`SIQR`, testes *t* pareados (`H2`, `H2-DIST`, `H3`), ANOVA 3 fatores, regressão log-linear (`H1`) | `RF-009`, `RNF-003`, `RNF-007`, `DOM-02`, `DOM-04`, `ADR-002` | `CA-007` (erro `< 1e-9` vs. `scipy.stats.t.interval`) |
| **7.3** | `IAnalysisService` (`src/ports/driving/analysis_service.py`); `CampaignAnalysisService` paralelo ($O(\\text{max_workers})$ RAM); exportação atômica CSV/JSON; CLI `analyze-campaign` | `RF-005`, `RF-008`, `RF-009`, `RNF-001..003`, `RNF-007` | `CT-001..003`; determinismo SHA-256 em `data/processed/` |
| **7.4** | `analyze-campaign --workers 9` sobre os `1350` diretórios; auditoria de invariantes e identidades estatísticas ($H_1..H_3$); backup comprimido local | `RF-009`, `RNF-001`, `RNF-002`, `RNF-006`, `ADR-002`, `ADR-003` | `7` artefatos; invariantes físicas 100% válidas |
| **7.5** | Suíte `pytest` (`CA-007`, `MetricsCalculator`, `StatisticalEngine`, E2E CLI); `./scripts/qa.sh`; auditoria *headless* `agy -p`; documentação; commit final | `RNF-003`, `RNF-006`, `RNF-007` | Cobertura ≥ 85% (piso `RNF-003`: 80%); `git status` limpo |

### 1.4 Fluxo Arquitetural do Pipeline

```mermaid
flowchart LR
    RAW["data/raw/main_factorial (1350 runs CT-001..003)"] --> REPO["FileSystemResultsAdapter.load_run (workers paralelos)"]
    REPO --> WF["WarmupFilter (janela estacionaria 3000..6600s, CA-006)"]
    WF --> MC["MetricsCalculator (HB, LB, JFI 3 aneis, SF7..SF12)"]
    MC --> IPC["RunMetricsReport (~1,5 KiB/run, O(max_workers) RAM)"]
    IPC --> SE["StatisticalEngine (IC 95% CA-007, Teste t H2/H3, ANOVA, H1)"]
    SE --> PROC["data/processed/ (5 CSVs + 2 JSONs atomicos e deterministicos)"]
```

### 1.5 Pré-Verificação (*Pre-flight Check*)

Com `.venv` (Python ≥ 3.14, via `uv`) ativado na raiz do repositório, verificar a base herdada antes da Tarefa 7.1:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate
python --version
uv sync

# 1. Suíte herdada (97 testes, ruff, mypy --strict, mdformat)
./scripts/qa.sh

# 2. Integridade das 1350 execuções brutas e do manifesto SHA-256 da Sprint 6
test "$(find data/raw/main_factorial -maxdepth 1 -mindepth 1 -type d | wc -l)" -eq 1350
test "$(find data/raw/main_factorial -maxdepth 2 -type f | wc -l)" -eq 5400
test -f data/processed/sprint06_campaign_manifest.json
python -c '
import json
from pathlib import Path
m = json.loads(Path("data/processed/sprint06_campaign_manifest.json").read_text(encoding="utf-8"))
assert m["expected_runs"] == m["found_runs"] == len(m["runs"]) == 1350
assert m["dirty_runs_count"] == 0 and m["failed_exit_codes_count"] == 0
print("[OK] Base Sprint 6 integra:", m["unique_git_commits"][0])
'
```

## 2. Tarefa 7.1 — Planejamento `/plan`, `ConfidenceInterval` (`DOM-02`) e `MetricsCalculator` (`DOM-04`)

### Passo 1: Plano Arquitetural na `agy`

Iniciar a **Antigravity CLI** na raiz do repositório:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
agy
```

Enviar o prompt `/plan` para produzir plano revisável em `/artifact`, aderente a **RNF-007** (apenas stdlib tipada em `src/core/` e `src/ports/`), a `mypy --strict` e às equações do SDD e do Relatório Parcial:

> `/plan Leia docs/md/sdd-lorawan.md, docs/md/plan.md, docs/md/backlog.md, docs/md/estrutura_pasta.md, docs/md/sprint05.md, docs/md/sprint06.md, docs/adr/002-desenho-experimental.md, docs/adr/003-mitigacao-riscos-simulacao-lorawan.md, docs/sbc-papers/proposta-parcial/proposta.tex (Seção 4), src/core/domain/exceptions.py, src/core/domain/value_objects.py, src/core/services/warmup_filter.py, src/core/services/lora_toa.py, src/core/services/calibration_auditor.py, src/ports/driving/experiment_orchestrator.py, src/adapters/driving/cli.py e tests/unit/test_rnf007_core_isolation.py. Gere um plano em /artifact com classes e assinaturas estritas (Python 3.14, mypy --strict, RNF-007 usando apenas stdlib em src/core/ e src/ports/) cobrindo: (1) StatisticalAnalysisError(DomainError) em src/core/domain/exceptions.py e ConfidenceInterval em src/core/domain/value_objects.py (DOM-02); (2) DTOs imutáveis DistanceRingMetrics, SpreadingFactorMetrics, RunMetricsReport, constante CANONICAL_POINT_METRICS (12 métricas) e serviço puro MetricsCalculator em src/core/services/metrics_calculator.py (DOM-04: PDR e2e e PHY, goodput bps, atraso médio fim a fim com reconstrução de espera MAC PostponeTransmission + atraso físico ToA+d/c, energia por pacote entregue, taxa de colisão, taxa de bloqueio DC, JFI global e estratificado em 3 coroas concêntricas inner/middle/outer cobrindo distância 3D, e decomposição SF7..SF12 com guardas de denominador nulo); (3) StatisticalEngine em src/core/services/statistical_engine.py (DOM-04, CA-007 via função beta incompleta regularizada pura sem scipy em src/core/, quantis P10/P50/P90/SIQR, testes t pareados por rng_run para H2, H2-DIST e H3, ANOVA 3 fatores parametrizada pelos níveis do bloco factors e regressão log-linear de H1); e (4) porta IAnalysisService em src/ports/driving/analysis_service.py (sem pathlib), CampaignAnalysisService paralelo O(max_workers) em src/adapters/driving/analysis_service.py e subcomando CLI analyze-campaign gravando os 7 artefatos determinísticos em data/processed/.`

Revisar o artefato via `/artifact` e confirmar:

- **Isolamento (`RNF-007`):** nenhum módulo de `src/core/` ou `src/ports/` importa pacotes de `FORBIDDEN_TOP_LEVEL_MODULES` ([test_rnf007_core_isolation.py](../../tests/unit/test_rnf007_core_isolation.py)) nem bibliotecas sem tipagem PEP-561 (`scipy`, `numpy`, `pandas`);
- **Retrocompatibilidade:** `CT-001..003` inalterados e `97` testes das Sprints 1–6 verdes;
- **Memória $O(\\text{max_workers})$:** cada *worker* carrega um único `SimulationRun`, calcula `RunMetricsReport` (~1,5 KiB) e descarta os registros brutos.

### Passo 2: `StatisticalAnalysisError` e `ConfidenceInterval` (`src/core/domain/`)

- `StatisticalAnalysisError(DomainError)` em [exceptions.py](../../src/core/domain/exceptions.py). Lançada para: amostra vazia ou insuficiente ($n < 2$ quando $\\nu = n - 1 \\ge 1$ é exigido); valores não finitos (`NaN`/`Inf`); nível de confiança ou $\\alpha$ fora de $(0, 1)$; desalinhamento ou duplicidade de `rng_run` em comparações pareadas.

- `ConfidenceInterval` em [value_objects.py](../../src/core/domain/value_objects.py) (`DOM-02`, [sdd-lorawan.md §4](sdd-lorawan.md#4-modelo-de-dom%C3%ADnio)):

  ```python
  @dataclass(frozen=True, slots=True)
  class ConfidenceInterval:
      """Student-t parametric confidence interval value object (DOM-02, CA-007)."""

      mean: float
      variance: float
      std_dev: float
      sample_size: int
      confidence_level: float
      t_critical: float
      half_width: float
      lower: float
      upper: float
  ```

  Invariantes em `__post_init__`: campos numéricos finitos (`require_float`/`require_int`); `sample_size >= 1`; `0.0 < confidence_level < 1.0`; `variance`, `std_dev`, `t_critical`, `half_width` ≥ `0.0`; `lower <= mean <= upper` (tolerância `1e-12`). Inclui `.to_dict()`.

### Passo 3: `MetricsCalculator` (`src/core/services/metrics_calculator.py`)

#### 3.1 Contratos de Domínio

```python
CANONICAL_POINT_METRICS: tuple[tuple[str, str], ...] = (
    ("pdr_end_to_end", "HB"),
    ("pdr_phy", "HB"),
    ("goodput_bps", "HB"),
    ("mean_e2e_delay_ms", "LB"),
    ("mean_phy_delay_ms", "LB"),
    ("energy_per_delivered_packet_j", "LB"),
    ("collision_rate_phy", "LB"),
    ("dc_block_rate", "LB"),
    ("jfi_global", "FAIRNESS"),
    ("jfi_phy_global", "FAIRNESS"),
    ("nodes_sf_changed_fraction", "DIAGNOSTIC"),
    ("mean_sf_final", "DIAGNOSTIC"),
)


@dataclass(frozen=True, slots=True)
class DistanceRingMetrics:
    ring_id: str  # "inner" | "middle" | "outer"
    lower_bound_m: float
    upper_bound_m: float
    node_count: int
    active_node_count: int
    mean_pdr_e2e: float
    mean_pdr_phy: float
    jfi_pdr_e2e: float
    mean_energy_j: float


@dataclass(frozen=True, slots=True)
class SpreadingFactorMetrics:
    spreading_factor: int  # 7..12
    tx_count: int
    success_count: int
    collision_count: int
    dc_blocked_count: int
    final_node_count: int
    tx_share: float
    collision_rate_sf: float
    collision_share: float
    final_node_share: float


@dataclass(frozen=True, slots=True)
class RunMetricsReport:
    scenario_id: str
    point_id: str
    block: str
    rng_seed: int
    rng_run: int
    n_devices: int
    radius_m: float
    sf_strategy: str
    app_period_s: float
    payload_bytes: int
    duty_cycle_enabled: bool
    warmup_seconds: float
    effective_duration_s: float
    steady_generated_count: int
    steady_transmitted_count: int
    steady_delivered_count: int
    steady_collision_count: int
    steady_under_sensitivity_count: int
    steady_no_more_receivers_count: int
    steady_gw_tx_busy_count: int
    steady_dc_blocked_count: int
    pdr_end_to_end: float
    pdr_phy: float
    goodput_bps: float
    mean_e2e_delay_ms: float
    mean_phy_delay_ms: float
    total_steady_energy_j: float
    energy_per_delivered_packet_j: float | None
    collision_rate_phy: float
    dc_block_rate: float
    jfi_global: float
    jfi_phy_global: float
    nodes_sf_changed_fraction: float
    mean_sf_final: float
    steady_sf_drift: float
    distance_rings: tuple[DistanceRingMetrics, ...]
    sf_metrics: tuple[SpreadingFactorMetrics, ...]
```

#### 3.2 Projeção Estacionária e Identificação de Ponto

`WarmupFilter.apply(run)` (**CA-006**) projeta `SteadyStateRun` em $[T\_{\\text{warmup}}, T\_{\\text{sim}}]$, com $T\_{\\text{eff}} = T\_{\\text{sim}} - T\_{\\text{warmup}} > 0$
e $L\_{\\text{payload}} = \\text{traffic.payload_bytes}$.

- `point_id`: `scenario_id` sem o sufixo `_r\d+$` (ex.: `fact_n1000_adr_p60_r17` $\\mapsto$ `fact_n1000_adr_p60`; `edc_n500_adr_p60_nodc_r03` $\\mapsto$ `edc_n500_adr_p60_nodc`;
  `er_rad6000_n250_distance_p600_r30` $\\mapsto$ `er_rad6000_n250_distance_p600`).

- `block`: obtido do mapa esperado da campanha ou, em `SimulationRun` avulso, do prefixo de `CampaignExpander`: `fact_` $\\mapsto$ `"factors"`, `edc_` $\\mapsto$ `"E-DC"`, `er_` $\\mapsto$
  `"E-R"`, `d_` $\\mapsto$ `"degenerate"`.

#### 3.3 Partição de Desfechos por `packet_id` (`RF-004`, `CA-004`, $1..M$ gateways)

- $P\_{\\text{dc}}$ (`steady_dc_blocked_count`): `packet_id` distintos com `status == DUTY_CYCLE_BLOCKED`.

- $P\_{\\text{tx}}$ (`steady_transmitted_count`): `packet_id` distintos emitidos na PHY (`status != DUTY_CYCLE_BLOCKED`); portanto $P\_{\\text{gen}} = P\_{\\text{tx}} + P\_{\\text{dc}}$.

- $P\_{\\text{succ}}$ (`steady_delivered_count`): `packet_id` de $P\_{\\text{tx}}$ com `status == SUCCESS` em ao menos um gateway.

- Pacote de $P\_{\\text{tx}}$ não entregue: desfecho do gateway de menor `distance_m` (com $M = 1$, o único registro). Totais: `steady_collision_count` ($P\_{\\text{coll}}$),
  `steady_under_sensitivity_count` ($P\_{\\text{under}}$), `steady_no_more_receivers_count` ($P\_{\\text{nomore}}$), `steady_gw_tx_busy_count` ($P\_{\\text{busy}}$).

Fechamento exato:

$$P\_{\\text{succ}} + P\_{\\text{coll}} + P\_{\\text{under}} + P\_{\\text{nomore}} + P\_{\\text{busy}} = P\_{\\text{tx}}$$

#### 3.4 Métricas *Higher is Better*

$$\\mathrm{PDR}_{\\text{e2e}} = \\frac{P_{\\text{succ}}}{P\_{\\text{gen}}}, \\qquad \\mathrm{PDR}_{\\text{phy}} = \\frac{P_{\\text{succ}}}{P\_{\\text{tx}}},
\\qquad S = \\frac{8 \\cdot L\_{\\text{payload}} \\cdot P\_{\\text{succ}}}{T\_{\\text{eff}}} ;; [\\text{bit/s}]$$

Retorna `0.0` se o denominador ($P\_{\\text{gen}}$ ou $P\_{\\text{tx}}$) for nulo ([ADR-003 §3](adr/003-mitigacao-riscos-simulacao-lorawan.md)).

#### 3.5 Métricas *Lower is Better*

- **Atraso médio fim a fim ($\\bar{D}$, `mean_e2e_delay_ms`) e físico (`mean_phy_delay_ms`).** Por nó $i$, percorrer os pacotes únicos de `run.packets` ordenados por `(timestamp_s, packet_id)`
  desde $t = 0$, mantendo o instante de liberação da sub-banda `g1`, $t\_{\\text{free}, i}$ (inicial `0.0`). Pacotes `DUTY_CYCLE_BLOCKED` não ocupam o meio nem alteram $t\_{\\text{free}, i}$.
  Para cada pacote transmitido:

  - $t\_{\\text{tx}, k} = \\max(t\_{\\text{gen}, k}, t\_{\\text{free}, i})$ se `duty_cycle_enabled`; senão $t\_{\\text{tx}, k} = t\_{\\text{gen}, k}$;

  - $\\Delta\_{\\text{mac}, k} = t\_{\\text{tx}, k} - t\_{\\text{gen}, k} \\ge 0$;

  - $\\mathrm{ToA}\_k = \\text{LoraToaCalculator.time_on_air_s}(\\mathrm{SF}_k, L_{\\text{payload}})$;

  - com DC ativo: $t\_{\\text{free}, i} = t\_{\\text{tx}, k} + \\mathrm{ToA}\_k / 0{,}01$.

  Sobre o conjunto $\\mathcal{S}$ de pacotes estacionários entregues ($t\_{\\text{gen}, k} \\ge T\_{\\text{warmup}}$, $|\\mathcal{S}| = P\_{\\text{succ}}$,
  $d_k = \\min\_{\\text{gw com SUCCESS}} \\text{distance_m}$):

  $$\\bar{D}_{\\text{phy}} = \\frac{1000}{P_{\\text{succ}}} \\sum\_{k \\in \\mathcal{S}} \\left(\\mathrm{ToA}_k + \\frac{d_k}{c}\\right), \\qquad \\bar{D} = \\frac{1000}{P_{\\text{succ}}} \\sum\_{k \\in \\mathcal{S}} \\left(\\Delta\_{\\text{mac}, k} + \\mathrm{ToA}\_k + \\frac{d_k}{c}\\right) ;; [\\text{ms}]$$

  Retorna `0.0` se $P\_{\\text{succ}} = 0$.

- **Energia por pacote entregue (`energy_per_delivered_packet_j`).**

  $$E\_{\\text{pkt}} = \\frac{\\sum\_{i=1}^{N} \\mathcal{E}_i}{P_{\\text{succ}}} ;; [\\text{J/pacote}]$$

  $\\mathcal{E}_i = \\text{node.energy_j}$ cobre apenas $\[T_{\\text{warmup}}, T\_{\\text{sim}}\]$ (**CA-006**, [ADR-003 §4](adr/003-mitigacao-riscos-simulacao-lorawan.md)). Retorna `None` se $P\_{\\text{succ}} = 0$ (cenários sintéticos); nas `1350` execuções oficiais, $P\_{\\text{succ}} \\ge 185$ e o valor é sempre `float` finito positivo.

- **Colisão co-canal e descartes por *duty cycle*.**

  $$R\_{\\text{coll}} = \\frac{P\_{\\text{coll}}}{P\_{\\text{tx}}}, \\qquad R\_{\\text{dc}} = \\frac{P\_{\\text{dc}}}{P\_{\\text{gen}}}$$

  Retorna `0.0` se o denominador for nulo.

#### 3.6 Equidade (*Jain's Fairness Index* — `QP-04`)

Para cada nó $i \\in {0, \\dots, N - 1}$, totalizar na janela estacionária $P\_{\\text{gen}, i} = P\_{\\text{tx}, i} + P\_{\\text{dc}, i}$ e $P\_{\\text{succ}, i}$. Definir $x_i^{\\text{e2e}} = P\_{\\text{succ}, i} / P\_{\\text{gen}, i}$ (nós com $P\_{\\text{gen}, i} > 0$) e $x_i^{\\text{phy}} = P\_{\\text{succ}, i} / P\_{\\text{tx}, i}$ (nós com $P\_{\\text{tx}, i} > 0$). A função pura `compute_jains_fairness_index(values: Sequence[float]) -> float` avalia:

$$\\mathrm{JFI}(\\mathbf{x}) = \\frac{\\left(\\sum\_{i=1}^{m} x_i\\right)^2}{m \\sum\_{i=1}^{m} x_i^2} \\in \\left[\\frac{1}{m}, 1\\right]$$

e retorna `0.0` se $m = 0$ ou $\\sum x_i^2 = 0$.

**Coroas concêntricas (`DistanceRingMetrics`).** Particionar `run.nodes` por `node.distance_m` frente a $R = \\text{topology.radius_m}$:

| `ring_id` | Condição | Limites nominais (m) |
| :--- | :--- | :--- |
| `inner` | $0 \\le d \\le R/3$ | `[0, R/3]` |
| `middle` | $R/3 < d \\le 2R/3$ | `[R/3, 2R/3]` |
| `outer` | $d > 2R/3$ (inclui bordas com $R < d\_{3\\text{D}} \\le \\sqrt{R^2 + 190{,}44}$) | `[2R/3, R]` |

Por coroa: `node_count`, `active_node_count`, `mean_pdr_e2e`, `mean_pdr_phy`, `jfi_pdr_e2e` e `mean_energy_j` (`0.0` se `node_count == 0`, ex.: `D-SINGLE`).

#### 3.7 Decomposição por SF (`SpreadingFactorMetrics`) e Convergência ADR

Para cada $\\mathrm{SF} \\in {7, \\dots, 12}$, contabilizar na janela estacionária `tx_count` ($P\_{\\text{tx,SF}}$), `success_count` ($P\_{\\text{succ,SF}}$), `collision_count` ($P\_{\\text{coll,SF}}$), `dc_blocked_count` ($P\_{\\text{dc,SF}}$) e `final_node_count` (nós com `sf_final == SF`). Derivar, com guarda de denominador nulo (resultado `0.0`):

| Campo | Fórmula | Condição |
| :--- | :--- | :--- |
| `tx_share` | $P\_{\\text{tx,SF}} / P\_{\\text{tx}}$ | $P\_{\\text{tx}} > 0$ |
| `collision_rate_sf` | $P\_{\\text{coll,SF}} / P\_{\\text{tx,SF}}$ | $P\_{\\text{tx,SF}} > 0$ |
| `collision_share` | $P\_{\\text{coll,SF}} / P\_{\\text{coll}}$ | $P\_{\\text{coll}} > 0$ |
| `final_node_share` | `final_node_count / N` | $N > 0$ |

Adicionalmente: `nodes_sf_changed_fraction`, `mean_sf_final` e `steady_sf_drift`.

## 3. Tarefa 7.2 — `StatisticalEngine` (`CA-007`), Testes *t* Pareados, ANOVA e Regressão de $H_1$

Módulo: `src/core/services/statistical_engine.py`. Em conformidade com **RNF-007** e **CA-007**, usa apenas `math`, `dataclasses` e `collections.abc`.

### 3.1 Estimação por Ponto Experimental

Amostra de $n \\ge 2$ observações finitas (campanha oficial: $n = 30$, $\\nu = 29$, nível $1 - \\alpha = 0{,}95$):

$$\\bar{X} = \\frac{1}{n} \\sum\_{r=1}^{n} X_r, \\qquad S_X^2 = \\frac{1}{n - 1} \\sum\_{r=1}^{n} (X_r - \\bar{X})^2, \\qquad S_X = \\sqrt{S_X^2}, \\qquad \\mathrm{IC}_{1-\\alpha} = \\bar{X} \\pm t_{n-1;,1-\\alpha/2} \\cdot \\frac{S_X}{\\sqrt{n}}$$

- **Quantil $t\_{\\nu;,1-\\alpha/2}$ e *p*-valores sem bibliotecas externas.** Avaliar $I_x(a, b)$ por frações contínuas de Lentz (`eps = 3e-15`, `max_iter = 200`), com simetria $x \\ge (a + 1)/(a + b + 2) \\implies I_x(a,b) = 1 - I\_{1-x}(b,a)$. Como $P(|T\_\\nu| \\ge t) = I\_{\\frac{\\nu}{\\nu + t^2}}(\\nu/2, 1/2)$, obter $t\_{\\nu;,1-\\alpha/2}$ por bisseção monótona (`tol = 1e-15`). Erro máximo $\\approx 1{,}1 \\times 10^{-16}$ frente a `scipy.stats.t.interval`, sete ordens abaixo da tolerância `1e-9` de **CA-007**.

- **Variância nula ($S_X = 0$, ex.: `dc_block_rate == 0.0` em `E-DC`).** Retorna `ConfidenceInterval` degenerado $[\\bar{X}, \\bar{X}]$ com `half_width = 0.0`, evitando o `NaN` de `scipy.stats.t.interval(..., scale=0.0)`.

- **Descritores de ordem (`MetricStatisticalSummary`, [proposta.tex §4.4](sbc-papers/proposta-parcial/proposta.tex)):**

  ```python
  @dataclass(frozen=True, slots=True)
  class MetricStatisticalSummary:
      ci: ConfidenceInterval
      min_val: float
      p10: float
      q1: float
      median: float
      q3: float
      p90: float
      max_val: float
      siqr: float  # (q3 - q1) / 2.0
  ```

  Quantis por interpolação linear (Hyndman-Fan tipo 7, equivalente a `numpy.percentile(..., method="linear")`).

### 3.2 Testes *t* Pareados pelo Mesmo `RngRun` ($H_2$, `H2-DIST`, $H_3$)

Conforme Raj Jain (Cap. 13) e [ADR-002 §4](adr/002-desenho-experimental.md), o pareamento por `RngRun` ($r \\in {1, \\dots, 30}$, `MRG32k3a`, `RngSeed = 1`, *Common Random Numbers*)
elimina a variância posicional entre sistemas, via $d_r = X_r - Y_r$.

```python
@dataclass(frozen=True, slots=True)
class PairedTTestResult:
    n_pairs: int
    degrees_of_freedom: int
    mean_a: float
    mean_b: float
    mean_diff: float
    std_diff: float
    ci_diff: ConfidenceInterval
    t_statistic: float
    p_value: float
    alpha: float
    significant: bool
    relative_gain_pct: float | None  # None when |mean_b| <= 1e-15
```

- **Validação de pareamento.** `paired_t_test(series_a: Mapping[int, float], series_b: Mapping[int, float], *, alpha: float = 0.05) -> PairedTTestResult` ordena as chaves `rng_run` e
  lança `StatisticalAnalysisError` para conjuntos divergentes, valores não finitos ou $n < 2$.

- **Estatística de teste.**

  $$\\bar{d} = \\frac{1}{n} \\sum\_{r=1}^{n} d_r, \\qquad S_d = \\sqrt{\\frac{1}{n - 1} \\sum\_{r=1}^{n} (d_r - \\bar{d})^2}, \\qquad t = \\frac{\\bar{d}}{S_d / \\sqrt{n}}, \\qquad p = I\_{\\frac{\\nu}{\\nu + t^2}}!\\left(\\frac{\\nu}{2}, \\frac{1}{2}\\right)$$

- **Variância nula ($S_d = 0$).** Se $\\bar{d} = 0$: $t = 0{,}0$, $p = 1{,}0$, `significant = False`. Se $\\bar{d} \\ne 0$: $t = \\pm\\infty$ (`math.copysign(math.inf, mean_diff)`), $p = 0{,}0$, `significant = True`.

- **Invariantes.** `ci_diff` no nível $1 - \\alpha$; `significant == (p_value < alpha)`; para $S_d > 0$, `0.0` está fora de `[ci_diff.lower, ci_diff.upper]` se e somente se `significant`.

**Bateria de contrastes** (cada par × `30` runs; `6` métricas por par):

| `hypothesis_id` | Sistema A ($X_r$) | Sistema B ($Y_r$) | Estratos | Pares | Métricas |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **`H2`** | `ADR` (`factors`) | `RANDOM` (`factors`) | $N \\in {100..2000} \\times T\_{\\text{app}} \\in {60, 600}\\text{ s}$, $R = 2000\\text{ m}$, DC 1% | `10` | `pdr_end_to_end`, `pdr_phy`, `goodput_bps`, `energy_per_delivered_packet_j`, `collision_rate_phy`, `jfi_global` |
| **`H2-DIST`** | `ADR` (`factors`, `E-R`) | `DISTANCE` (`factors`, `E-R`) | `10` pares em $R = 2000\\text{ m}$ (`factors`) + `5` em $R = 6000\\text{ m}$ (`E-R`, $T\_{\\text{app}} = 600\\text{ s}$) | `15` | idem `H2` |
| **`H3`** | `DC_ON` (`factors`: `ADR`, $p = 60\\text{ s}$) | `DC_OFF` (`E-DC`: `ADR`, $p = 60\\text{ s}$) | $N \\in {100, 250, 500, 1000, 2000}$, $R = 2000\\text{ m}$ | `5` | `dc_block_rate`, `collision_rate_phy`, `pdr_end_to_end`, `pdr_phy`, `mean_e2e_delay_ms`, `energy_per_delivered_packet_j` |

### 3.3 ANOVA de Três Fatores e Regressão Log-Linear de $H_1$ ([proposta.tex §4.4](sbc-papers/proposta-parcial/proposta.tex))

- **ANOVA balanceada com replicações (`compute_three_way_anova`, Raj Jain Cap. 22).** Descobrir, a partir do bloco `factors`, os níveis ordenados de $A = \\text{n_devices}$ ($a \\ge 2$), $B = \\text{sf_strategy}$ ($b \\ge 2$), $C = \\text{app_period_s}$ ($c \\ge 2$) e o número uniforme de replicações $r \\ge 2$ por célula $(i, j, k)$. Campanha oficial: $a = 5$, $b = 3$, $c = 2$, $r = 30$ (`900` observações); a parametrização permite validar minimatrizes sintéticas nos testes E2E. Decomposição a partir da média global, das médias marginais e das médias de célula:

  $$SST = SSA + SSB + SSC + SSAB + SSAC + SSBC + SSABC + SSE$$

  - Graus de liberdade: $(a-1,; b-1,; c-1,; (a-1)(b-1),; (a-1)(c-1),; (b-1)(c-1),; (a-1)(b-1)(c-1),; abc(r-1))$, somando $\\nu\_{\\text{total}} = abcr - 1$ (`899` na campanha oficial).

  - $\\eta_x^2 = SS_x / SST$ (`0.0` se $SST = 0$); $MS_x = SS_x / \\nu_x$; $F_x = MS_x / MSE$ (se $MSE > 0$).

  - *p*-valor: $P(F\_{\\nu_x, \\nu_E} \\ge F_x) = I\_{\\frac{\\nu_E}{\\nu_E + \\nu_x F_x}}(\\nu_E/2, \\nu_x/2)$.

  - Métricas: `pdr_end_to_end`, `goodput_bps`, `collision_rate_phy`, `energy_per_delivered_packet_j`, `jfi_global`.

- **Avaliação de $H_1$ (`evaluate_h1_degradation`, Raj Jain Caps. 14–15).** Para `sf_strategy == "RANDOM"` no bloco `factors` ($R = 2000\\text{ m}$) e para cada $T\_{\\text{app}} \\in {60, 600}\\text{ s}$, ajustar por mínimos quadrados $\\widehat{\\mathrm{PDR}}(N) = \\beta_0 + \\beta_1 \\ln(N)$ sobre as médias por ponto (e sobre as $5 \\times 30 = 150$ replicações). Registrar `intercept_beta0`, `slope_beta1`, `r_squared_log`, `r_squared_linear` (ajuste de comparação $\\gamma_0 + \\gamma_1 N$), `residual_std_error`, resíduos por densidade e quedas marginais $\\Delta\\mathrm{PDR}$ entre níveis adjacentes de $N$.

## 4. Tarefa 7.3 — `IAnalysisService`, Pipeline Paralelo e CLI `analyze-campaign`

### Passo 1: Porta *Driving* (`src/ports/driving/analysis_service.py`)

Conforme [plan.md §4.1](plan.md#41-arquitetura-hexagonal-na-plataforma-python) e [estrutura_pasta.md §1](estrutura_pasta.md#1-%C3%A1rvore-do-reposit%C3%B3rio), o protocolo é puro, sem importar `pathlib` nem módulos de SO (**RNF-007**):

```python
from typing import Protocol, runtime_checkable

from src.core.services.statistical_engine import CampaignAnalysisBundle


@runtime_checkable
class IAnalysisService(Protocol):
    """Primary driving port for steady-state metric aggregation and inference."""

    def analyze_campaign(
        self,
        campaign_yaml_path: str,
        campaign_dir: str,
        *,
        max_workers: int = 1,
        confidence_level: float = 0.95,
        alpha: float = 0.05,
        allow_dirty: bool = False,
    ) -> CampaignAnalysisBundle: ...
```

### Passo 2: `CampaignAnalysisService` (`src/adapters/driving/analysis_service.py`)

**Fluxo (`RNF-001`, `RNF-002`):**

1. Expandir o YAML via `CampaignExpander.expand_by_block(..., include_degenerate=False)`; rejeitar diretórios `.tmp_*`, arquivos avulsos e subdiretórios cujo conteúdo difira de `{"scenario.json", "metadata.json", "packets.csv", "nodes.csv"}`.
1. Executar `ProcessPoolExecutor` em janela deslizante de `max_workers`. Cada *worker* lê um `SimulationRun` (`FileSystemResultsAdapter.load_run`), valida conservação (`PacketConservationChecker`), computa `RunMetricsReport` (`MetricsCalculator`) e retorna apenas `(AuditedRunDigest, RunMetricsReport)`.
1. Validar completude e proveniência (`git_commit` único e `git_dirty == False`, salvo `allow_dirty=True`) via `CampaignCompletenessChecker.verify(...)`.
1. Ordenar os `RunMetricsReport` na sequência de `CampaignExpander` (`(block_index, point_index, rng_run, scenario_id)`) antes de acionar `StatisticalEngine`; serializar floats com precisão fixa reproduzível (`repr`/IEEE). Resultado: **arquivos byte-idênticos independentemente de `--workers`** (**RNF-001**).

**Artefatos em `data/processed/`** (escrita atômica `.tmp_*` $\\to$ `Path.replace`):

| Artefato | Linhas | Colunas | Descrição |
| :--- | :---: | :---: | :--- |
| `run_metrics.csv` | `1350` | `35` | Uma linha por execução |
| `point_statistics.csv` | `540` | `25` | `45` pontos × `12` métricas de `CANONICAL_POINT_METRICS` |
| `stratified_jfi_statistics.csv` | `135` | `26` | `45` pontos × `3` coroas |
| `sf_distribution_statistics.csv` | `270` | `25` | `45` pontos × `6` SFs |
| `hypothesis_paired_tests.csv` | `180` | `23` | `30` pares (`10` `H2` + `15` `H2-DIST` + `5` `H3`) × `6` métricas |
| `factorial_anova_and_h1.json` | — | — | ANOVA 3 fatores e regressão de $H_1$ |
| `sprint07_analysis_report.json` | — | — | Manifesto analítico |

**Esquemas de colunas:**

- **`run_metrics.csv`:**
  `scenario_id,point_id,block,rng_seed,rng_run,n_devices,radius_m,sf_strategy,app_period_s,payload_bytes,duty_cycle_enabled,warmup_seconds,effective_duration_s,steady_generated_count,steady_transmitted_count,steady_delivered_count,steady_collision_count,steady_under_sensitivity_count,steady_no_more_receivers_count,steady_gw_tx_busy_count,steady_dc_blocked_count,pdr_end_to_end,pdr_phy,goodput_bps,mean_e2e_delay_ms,mean_phy_delay_ms,total_steady_energy_j,energy_per_delivered_packet_j,collision_rate_phy,dc_block_rate,jfi_global,jfi_phy_global,nodes_sf_changed_fraction,mean_sf_final,steady_sf_drift`
- **`point_statistics.csv`:**
  `point_id,block,n_devices,radius_m,sf_strategy,app_period_s,duty_cycle_enabled,metric_name,metric_category,sample_size,mean,variance,std_dev,t_critical,ci95_half_width,ci95_lower,ci95_upper,min,p10,q1,median,q3,p90,max,siqr`
- **`stratified_jfi_statistics.csv`:**
  `point_id,block,n_devices,radius_m,sf_strategy,app_period_s,duty_cycle_enabled,ring_id,lower_bound_m,upper_bound_m,sample_size,node_count_mean,jfi_pdr_e2e_mean,jfi_pdr_e2e_std,jfi_pdr_e2e_ci95_lower,jfi_pdr_e2e_ci95_upper,mean_pdr_e2e_mean,mean_pdr_e2e_std,mean_pdr_e2e_ci95_lower,mean_pdr_e2e_ci95_upper,mean_pdr_phy_mean,mean_pdr_phy_ci95_lower,mean_pdr_phy_ci95_upper,mean_energy_j_mean,mean_energy_j_ci95_lower,mean_energy_j_ci95_upper`
- **`sf_distribution_statistics.csv`:**
  `point_id,block,n_devices,radius_m,sf_strategy,app_period_s,duty_cycle_enabled,spreading_factor,sample_size,tx_share_mean,tx_share_std,tx_share_ci95_lower,tx_share_ci95_upper,collision_rate_sf_mean,collision_rate_sf_std,collision_rate_sf_ci95_lower,collision_rate_sf_ci95_upper,collision_share_mean,collision_share_ci95_lower,collision_share_ci95_upper,dc_blocked_count_mean,final_node_share_mean,final_node_share_std,final_node_share_ci95_lower,final_node_share_ci95_upper`
- **`hypothesis_paired_tests.csv`:**
  `hypothesis_id,block_pair,n_devices,radius_m,app_period_s,system_a_label,system_b_label,point_id_a,point_id_b,metric_name,n_pairs,mean_a,mean_b,mean_diff,std_diff,ci95_diff_lower,ci95_diff_upper,t_statistic,degrees_of_freedom,p_value,alpha,significant,relative_gain_pct` (`relative_gain_pct` vazio `""` quando `None`)
- **`factorial_anova_and_h1.json`:** chaves de topo:
  - `"campaign_id"`;
  - `"three_way_anova"`: `{metric_name: {"total_ss", "total_df", "components": [{"source": "A"|"B"|"C"|"AB"|"AC"|"BC"|"ABC"|"Error", "ss", "df", "ms", "eta_squared", "f_statistic" (ou None), "p_value" (ou None)}]}}`;
  - `"h1_regression"`: mapa por `app_period_s` com `intercept_beta0`, `slope_beta1`, `r_squared_log`, `r_squared_linear`, `residual_std_error`, `points` e `marginal_drops`.
- **`sprint07_analysis_report.json`:** chaves de topo `"campaign_id"`, `"expected_runs"`, `"found_runs"`, `"unique_git_commits"`, `"dirty_runs_count"`, `"confidence_level"`, `"alpha"`, `"artifact_sha256"` (`{filename: sha256_hex}` dos 6 outros artefatos) e `"hypotheses_overview"` (síntese estruturada de $H_1$, $H_2$ e $H_3$).

### Passo 3: Subcomando CLI `analyze-campaign` (`src/adapters/driving/cli.py`)

Adicionar a `build_parser()` e `main()` de [cli.py](../../src/adapters/driving/cli.py):

| Opção | Padrão | Observação |
| :--- | :--- | :--- |
| `--campaign configs/campaigns/main_factorial.yaml` | — | Obrigatória |
| `--campaign-dir data/raw/main_factorial` | — | Obrigatória |
| `--output-dir` | `data/processed` | |
| `--workers` | `1` | `0` = núcleos físicos (`recommend_parallel_workers()`); recomendado `9` no `i7-1355U` |
| `--confidence` | `0.95` | |
| `--alpha` | `0.05` | |
| `--allow-dirty` | `False` | Se ausente, exige `git_dirty == False` na base bruta |

### Passo 4: Implementação via `agy` e Verificação Estática

Após aprovar o plano em `/artifact`, enviar na sessão `agy`:

> `Implemente o plano aprovado da Sprint 7 em src/core/domain/exceptions.py, src/core/domain/value_objects.py, src/core/domain/__init__.py, src/core/services/metrics_calculator.py, src/core/services/statistical_engine.py, src/core/services/__init__.py, src/core/__init__.py, src/ports/driving/analysis_service.py, src/ports/driving/__init__.py, src/ports/__init__.py, src/adapters/driving/analysis_service.py, src/adapters/driving/__init__.py, src/adapters/__init__.py e src/adapters/driving/cli.py. Garanta RNF-007 estrito (apenas stdlib em src/core/ e src/ports/, sem pathlib em src/ports/ e sem scipy em src/), mypy --strict sem type: ignore, formatação ruff e aprovação completa de ./scripts/qa.sh.`

Verificar no terminal:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate
./scripts/qa.sh
python -m src.adapters.driving.cli analyze-campaign --help
```

## 5. Tarefa 7.4 — Execução Oficial sobre as 1350 Simulações e Auditoria de Sanidade ($H_1, H_2, H_3$)

### Passo 1: Processamento Paralelo (`--workers 9`)

Executar `analyze-campaign` sobre os `1350` diretórios homologados (~1,5–2 min no `i7-1355U`, memória $O(\\text{max_workers})$), sem alterar `data/raw/main_factorial/` nem `data/processed/sprint06_campaign_manifest.json`:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate

python -m src.adapters.driving.cli analyze-campaign \
  --campaign configs/campaigns/main_factorial.yaml \
  --campaign-dir data/raw/main_factorial \
  --output-dir data/processed \
  --workers 9

ls -lh data/processed/
```

### Passo 2: Auditoria das Invariantes Físicas e Estatísticas

Executar script independente sobre os `7` artefatos, homologando as invariantes antes dos gráficos da Sprint 8:

```bash
python - <<'PY'
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

proc = Path("data/processed")
report = json.loads((proc / "sprint07_analysis_report.json").read_text(encoding="utf-8"))
assert report["campaign_id"] == "main_factorial"
assert report["expected_runs"] == report["found_runs"] == 1350
assert report["dirty_runs_count"] == 0
assert report["unique_git_commits"] == ["33374154c4a7b613e5fed12df6ffa35421396c0e"]
assert len(report["artifact_sha256"]) == 6

# 1. Hashes SHA-256 do manifesto analitico vs. arquivos em disco
for fname, expected_sha in report["artifact_sha256"].items():
    actual_sha = hashlib.sha256((proc / fname).read_bytes()).hexdigest()
    assert actual_sha == expected_sha, f"SHA-256 divergente em {fname}"

# 2. Invariantes fisicas nas 1350 execucoes (run_metrics.csv)
with (proc / "run_metrics.csv").open(encoding="utf-8") as f:
    runs = list(csv.DictReader(f))
assert len(runs) == 1350, f"Esperadas 1350 linhas em run_metrics.csv, obtidas {len(runs)}"
for r in runs:
    n_dev = int(r["n_devices"])
    pdr_e2e = float(r["pdr_end_to_end"])
    pdr_phy = float(r["pdr_phy"])
    r_coll = float(r["collision_rate_phy"])
    r_dc = float(r["dc_block_rate"])
    d_e2e = float(r["mean_e2e_delay_ms"])
    d_phy = float(r["mean_phy_delay_ms"])
    e_pkt = float(r["energy_per_delivered_packet_j"])
    jfi = float(r["jfi_global"])
    assert 0.0 <= pdr_e2e <= pdr_phy + 1e-12 <= 1.0 + 1e-12
    assert 0.0 <= r_coll <= 1.0 + 1e-12 and 0.0 <= r_dc <= 1.0 + 1e-12
    assert r["block"] != "E-DC" or r_dc == 0.0
    assert d_e2e + 1e-9 >= d_phy > 0.0
    assert math.isfinite(e_pkt) and e_pkt > 0.0
    assert (1.0 / n_dev) - 1e-9 <= jfi <= 1.0 + 1e-9

# 3. Cardinalidade (45 x 12 = 540) e ordem dos ICs (point_statistics.csv)
with (proc / "point_statistics.csv").open(encoding="utf-8") as f:
    pts = list(csv.DictReader(f))
assert len(pts) == 540, f"Esperadas 540 linhas em point_statistics.csv, obtidas {len(pts)}"
for p in pts:
    assert int(p["sample_size"]) == 30
    lo, mu, hi = float(p["ci95_lower"]), float(p["mean"]), float(p["ci95_upper"])
    assert lo <= mu + 1e-12 and mu <= hi + 1e-12

# 4. Particao 3D exaustiva das coroas (stratified_jfi_statistics.csv: 45 x 3 = 135)
with (proc / "stratified_jfi_statistics.csv").open(encoding="utf-8") as f:
    rings = list(csv.DictReader(f))
assert len(rings) == 135
nodes_by_point: dict[str, tuple[int, float]] = {}
for row in rings:
    pid = row["point_id"]
    prev_n, prev_sum = nodes_by_point.get(pid, (int(row["n_devices"]), 0.0))
    nodes_by_point[pid] = (prev_n, prev_sum + float(row["node_count_mean"]))
for pid, (expected_n, sum_ring_nodes) in nodes_by_point.items():
    assert abs(sum_ring_nodes - expected_n) < 1e-9, f"Perda 3D de nos em {pid}: {sum_ring_nodes} != {expected_n}"

# 5. Fechamento das fracoes por SF (sf_distribution_statistics.csv: 45 x 6 = 270)
with (proc / "sf_distribution_statistics.csv").open(encoding="utf-8") as f:
    sfs = list(csv.DictReader(f))
assert len(sfs) == 270
tx_share_by_pt: dict[str, float] = defaultdict(float)
node_share_by_pt: dict[str, float] = defaultdict(float)
for row in sfs:
    tx_share_by_pt[row["point_id"]] += float(row["tx_share_mean"])
    node_share_by_pt[row["point_id"]] += float(row["final_node_share_mean"])
for pid in tx_share_by_pt:
    assert abs(tx_share_by_pt[pid] - 1.0) < 1e-9
    assert abs(node_share_by_pt[pid] - 1.0) < 1e-9

# 6. Dualidade IC 95% vs. p-valor (hypothesis_paired_tests.csv: 180)
with (proc / "hypothesis_paired_tests.csv").open(encoding="utf-8") as f:
    tests = list(csv.DictReader(f))
assert len(tests) == 180
for t in tests:
    assert int(t["n_pairs"]) == 30 and int(t["degrees_of_freedom"]) == 29
    sig = t["significant"] == "True"
    pval = float(t["p_value"])
    lo_d, hi_d = float(t["ci95_diff_lower"]), float(t["ci95_diff_upper"])
    assert sig == (pval < float(t["alpha"]))
    if float(t["std_diff"]) > 0.0:
        excludes_zero = (lo_d > 0.0) or (hi_d < 0.0)
        assert sig == excludes_zero

# 7. Graus de liberdade (899) e soma de eta^2 (1.0) na ANOVA
anova_doc = json.loads((proc / "factorial_anova_and_h1.json").read_text(encoding="utf-8"))
for metric_name, table in anova_doc["three_way_anova"].items():
    df_sum = sum(comp["df"] for comp in table["components"])
    eta_sum = sum(comp["eta_squared"] for comp in table["components"])
    assert df_sum == 899, f"df_sum invalido em {metric_name}: {df_sum}"
    assert abs(eta_sum - 1.0) < 1e-9, f"eta_sum invalido em {metric_name}: {eta_sum}"

print("[PASS] Todas as invariantes fisicas, contagens e identidades estatisticas homologadas.")
PY
```

### Passo 3: Backup Local (`~/backups/lorawan-ns3-perf-eval/`)

Como `data/processed/*` é ignorado pelo [.gitignore](../../.gitignore), arquivar os `7` artefatos compactados fora da árvore Git, junto ao backup da Sprint 6:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
mkdir -p ~/backups/lorawan-ns3-perf-eval

S7_FILES=(
  data/processed/run_metrics.csv
  data/processed/point_statistics.csv
  data/processed/stratified_jfi_statistics.csv
  data/processed/sf_distribution_statistics.csv
  data/processed/hypothesis_paired_tests.csv
  data/processed/factorial_anova_and_h1.json
  data/processed/sprint07_analysis_report.json
)

if command -v zstd >/dev/null 2>&1; then
  tar --use-compress-program="zstd -T0 -6" \
    -cf ~/backups/lorawan-ns3-perf-eval/sprint07_processed_tables.tar.zst \
    "${S7_FILES[@]}"
  sha256sum ~/backups/lorawan-ns3-perf-eval/sprint07_processed_tables.tar.zst \
    > ~/backups/lorawan-ns3-perf-eval/sprint07_processed_tables.tar.zst.sha256
else
  tar -czf ~/backups/lorawan-ns3-perf-eval/sprint07_processed_tables.tar.gz \
    "${S7_FILES[@]}"
  sha256sum ~/backups/lorawan-ns3-perf-eval/sprint07_processed_tables.tar.gz \
    > ~/backups/lorawan-ns3-perf-eval/sprint07_processed_tables.tar.gz.sha256
fi

ls -lh ~/backups/lorawan-ns3-perf-eval/
```

## 6. Tarefa 7.5 — Suíte `pytest`, `./scripts/qa.sh`, Auditoria *Headless* `agy -p` e Versionamento (`RNF-006`)

### Passo 1: Testes Automatizados (`tests/`)

Preservar os `97` testes das Sprints 1–6 e acrescentar três módulos:

| Arquivo | Escopo e Asserções | Rastreabilidade |
| :--- | :--- | :--- |
| `tests/unit/test_metrics_calculator.py` | (1) `pdr_end_to_end`, `pdr_phy`, `goodput_bps`, `collision_rate_phy`, `dc_block_rate` e `energy_per_delivered_packet_j`: exclusão de pacotes `< warmup_seconds` (**CA-006**) e `None` se $P\_{\\text{succ}} = 0$; (2) atraso MAC (`PostponeTransmission`) em `SF12` e na transição `SF12 -> SF7` com $T\_{\\text{app}} = 60\\text{ s}$ e DC ativo (`mean_e2e_delay_ms > mean_phy_delay_ms`), e igualdade (`==`) com `DC off` ou $T\_{\\text{app}} = 600\\text{ s}$; (3) JFI (`JFI([c, ..., c]) == 1.0`, `JFI([1, 0, ..., 0]) == 1/N`, vetor nulo `-> 0.0`) e partição exaustiva das 3 coroas com $d\_{3\\text{D}} = \\sqrt{R^2 + 13{,}8^2} > R$; (4) decomposição `SF7..SF12` com guardas ($P\_{\\text{tx,SF}} = 0$, $P\_{\\text{coll}} = 0$) e soma `1.0` em `tx_share` e `final_node_share`. | `RF-004`, `RF-009`, `DOM-04`, `CT-003`, `CA-004`, `CA-006`, `ADR-003` |
| `tests/unit/test_statistical_engine_ca007.py` | (1) **`CA-007`:** `StatisticalEngine.confidence_interval` vs. `scipy.stats.t.interval` em grades `df ∈ {1, 2, 5, 10, 29, 60, 120}` × `confidence ∈ {0.90, 0.95, 0.99}` e testes baseados em propriedades (`hypothesis`), erro absoluto `< 1e-9` em `lower` e `upper`; (2) variância nula ($S_X = 0 \\implies \\text{lower} == \\text{mean} == \\text{upper}$); (3) `paired_t_test`: `t_statistic` e `p_value` vs. `scipy.stats.ttest_rel` (erro `< 1e-9`), `relative_gain_pct is None` se `mean_b == 0.0`, rejeição de `rng_run` desalinhado, dualidade $0 \\notin \\mathrm{IC}\_{95%}(\\bar{d}) \\iff p < 0{,}05$; (4) `compute_three_way_anova` ($\\sum df$, $\\sum SS = SST$, $F$ e `p_value` vs. `scipy.stats.f.sf`) e `evaluate_h1_degradation` ($R^2 = 1.0$ sobre curva logarítmica exata). | `RF-009`, `RNF-003`, `RNF-007`, `DOM-02`, `DOM-04`, `CA-007`, `ADR-002` |
| `tests/integration/test_analysis_pipeline_e2e.py` | `CampaignAnalysisService` e CLI `analyze-campaign` sobre minimatriz sintética em `tmp_path` (`factors` $2 \\times 3 \\times 2 \\times 3$ + `E-DC` + `E-R`): (1) geração atômica dos `7` artefatos em `--output-dir` com esquemas exatos; (2) SHA-256 idêntico dos CSVs com `--workers 1` e `--workers 2` (**RNF-001**); (3) código de saída `!= 0` para cenário faltante, `.tmp_*` órfão ou `git_dirty=True` sem `--allow-dirty`. | `RF-005`, `RF-008`, `RF-009`, `RNF-001..003`, `CT-001..003` |
| `tests/unit/test_rnf007_core_isolation.py` | *(Herdado — varredura AST)* `metrics_calculator.py`, `statistical_engine.py`, `value_objects.py` e `analysis_service.py` (`src/ports/driving/`) sem *imports* de SO, `pathlib`, serialização ou `src/adapters/`. | `RNF-007` |

Prompt na `agy`:

> `Implemente tests/unit/test_metrics_calculator.py, tests/unit/test_statistical_engine_ca007.py e tests/integration/test_analysis_pipeline_e2e.py cobrindo CA-007 (comparação explícita com scipy.stats.t.interval sob tolerância 1e-9, além de scipy.stats.ttest_rel e scipy.stats.f.sf), as guardas de denominador nulo, as invariantes 3D dos anéis de JFI, o atraso MAC+PHY, a ANOVA 3 fatores e o determinismo multi-worker do subcomando analyze-campaign, preservando todos os 97 testes anteriores. Execute ./scripts/qa.sh até obter 100% de aprovação com cobertura >= 85% em src/.`

### Passo 2: Pipeline de QA

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate
rm -rf /tmp/s7_*
./scripts/qa.sh
```

### Passo 3: Auditoria *Headless* (`agy -p`) e Versionamento Git

Executar auditoria independente para atestar o fechamento de `RF-009` e `CA-007`:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval

agy -p "Audite a entrega da Sprint 7 sem modificar data/raw/main_factorial/ nem data/processed/: (1) confirme via AST que src/core/ e src/ports/ respeitam RNF-007 e passam em mypy --strict sem type: ignore; (2) verifique que ConfidenceInterval (DOM-02), MetricsCalculator, StatisticalEngine (DOM-04) e IAnalysisService (src/ports/driving/) estão implementados e que CA-007 valida IC 95% contra scipy.stats.t.interval com tolerância <= 1e-9; (3) inspecione os 7 artefatos gerados em data/processed/ (run_metrics.csv com 1350 linhas, point_statistics.csv com 540 linhas, stratified_jfi_statistics.csv com 135 linhas, sf_distribution_statistics.csv com 270 linhas, hypothesis_paired_tests.csv com 180 linhas, factorial_anova_and_h1.json e sprint07_analysis_report.json) confirmando hashes SHA-256 íntegros; (4) execute ./scripts/qa.sh reportando total de testes e cobertura; e (5) confirme em git status -s que nenhum arquivo de data/raw/ ou data/processed/ está rastreado pelo Git."
```

Em seguida: atualizar o status da Sprint 7 em [backlog.md](backlog.md); preencher a Seção 8 deste documento; atualizar a árvore em [estrutura_pasta.md](estrutura_pasta.md) e o status em [README.md](../../README.md) (reexecutando `./scripts/qa.sh` para validar `mdformat --check README.md`); e registrar o commit de fechamento:

```bash
./scripts/qa.sh
git status -s

git add \
  src/ \
  tests/ \
  docs/trabalho/sprint07.md \
  docs/trabalho/backlog.md \
  docs/trabalho/estrutura_pasta.md \
  README.md

git commit -m "feat(analytics): implementa MetricsCalculator, StatisticalEngine CA-007 e consolidacao estatistica das 1350 simulacoes (EP-06 Sprint 7, RF-009, RNF-001..003, RNF-006..007, DOM-02, DOM-04, CT-003, CA-006..007, ADR-002..003)"
```

## 7. Matriz de Homologação e Definição de Pronto (DoD)

| Critério | Verificação | Condição de Aprovação |
| :--- | :--- | :--- |
| **Isolamento (`RNF-007`)** | `test_rnf007_core_isolation.py` + `mypy --strict` | `ConfidenceInterval`, `MetricsCalculator`, `StatisticalEngine` e `IAnalysisService` só com stdlib tipada; zero *imports* de SO, `pathlib`, E/S ou `src/adapters/` |
| **Métricas (`RF-009`, `CA-006`, `ADR-003`)** | `test_metrics_calculator.py` + auditoria de `run_metrics.csv` | Exclusão de `timestamp_s < warmup_seconds`; `0 <= PDR_e2e <= PDR_phy <= 1`; `mean_e2e_delay_ms >= mean_phy_delay_ms > 0`; `energy_per_delivered_packet_j > 0`; $N\_{\\text{inner}} + N\_{\\text{middle}} + N\_{\\text{outer}} = N$; $1/N \\le \\mathrm{JFI} \\le 1$ nas `1350` execuções |
| **IC (`CA-007`)** | `test_statistical_engine_ca007.py` | `abs(ci.lower - scipy_lower) < 1e-9` e `abs(ci.upper - scipy_upper) < 1e-9` nas baterias determinística e `hypothesis` |
| **Inferência (`H1..H3`, `ADR-002`)** | `test_statistical_engine_ca007.py` + `hypothesis_paired_tests.csv` | Pareamento por `rng_run = 1..30` ($\\nu = 29$, $\\alpha = 0{,}05$); coincidência `< 1e-9` com `scipy.stats.ttest_rel`; dualidade $0 \\notin \\mathrm{IC}\_{95%}(\\bar{d}) \\iff p < 0{,}05$; ANOVA ($\\sum df = 899$, $\\sum \\eta^2 = 1$); regressão log-linear de $H_1$ |
| **Determinismo (`RNF-001`, `RNF-002`)** | `test_analysis_pipeline_e2e.py` + `analyze-campaign --workers 9` | Memória $O(\\text{max_workers})$; SHA-256 idêntico para qualquer `--workers`; escrita atômica dos `7` artefatos (`1350`, `540`, `135`, `270`, `180` linhas nos 5 CSVs + 2 JSONs); `data/raw/main_factorial/` inalterado |
| **Qualidade (`RNF-003`, `RNF-006`)** | `./scripts/qa.sh` + `agy -p` + backup | `ruff`, `mypy --strict` (zero `type: ignore`), `mdformat` e `pytest` verdes; cobertura ≥ 85% (piso 80%); backup `sprint07_processed_tables.tar.zst` fora do Git |

### Checklist (DoD — Sprint 7)

- [x] **[7.1]** `StatisticalAnalysisError`, `ConfidenceInterval` (`DOM-02`) e `MetricsCalculator` (`DOM-04`: `12` métricas canônicas, 3 coroas 3D, `SF7..SF12` com guardas) implementados em `src/core/` (`RNF-007`, `mypy --strict`).
- [x] **[7.2]** `StatisticalEngine` (`DOM-04`: média, variância, IC 95% `CA-007`, `P10`/`P50`/`P90`/`SIQR`, testes *t* pareados `H2`/`H2-DIST`/`H3`, ANOVA 3 fatores, regressão de $H_1$) implementado sem dependências externas.
- [x] **[7.3]** `IAnalysisService` (livre de `pathlib`), `CampaignAnalysisService` paralelo ($O(\text{max\_workers})$) e CLI `analyze-campaign` operacionais, com exportação atômica determinística.
- [x] **[7.4]** `analyze-campaign --workers 9` concluído sobre as `1350` simulações; `7` artefatos auditados em `data/processed/`; backup `sprint07_processed_tables.tar.zst` criado.
- [x] **[7.5]** Testes novos aprovados em `./scripts/qa.sh` (cobertura ≥ 85%); auditoria concluída; Seção 8 preenchida; documentação atualizada (`RNF-006`).

## 8. Registro Empírico (Homologado)

Achados extraídos de `data/processed/sprint07_analysis_report.json`, `point_statistics.csv`, `stratified_jfi_statistics.csv`, `hypothesis_paired_tests.csv` e `factorial_anova_and_h1.json` (`1350/1350` execuções oficiais, commit `33374154c4a7b613e5fed12df6ffa35421396c0e`, `git_dirty = false`), como subsídio direto à Seção 5 (*Avaliação de Desempenho e Resultados*) do Relatório Final SBC (14 páginas):

- **Tempo de processamento (`analyze-campaign --workers 9`):** `117,34 s` (~1 min 57 s) para `1350` execuções (`4,80 GiB` brutos $\to$ `7` artefatos totalizando ~`830 KiB` em `data/processed/`), mantendo `data/raw/main_factorial/` e `sprint06_campaign_manifest.json` inalterados e passando 100% das invariantes físicas e estatísticas (`[PASS]`).
- **$H_1$ (`RANDOM`, $R = 2000\text{ m}$):** degradação estritamente monotônica da $\mathrm{PDR}_{\text{e2e}}$ em ambos os períodos:
  - **$T_{\text{app}} = 60\text{ s}$:** `0.7801 ± 0.0120` ($N=100$), `0.6985 ± 0.0077` ($250$), `0.5976 ± 0.0067` ($500$), `0.4487 ± 0.0052` ($1000$) e `0.2597 ± 0.0031` ($2000$); ajuste log-linear $\beta_0 = 1.6234$, $\beta_1 = -0.1729$, $R^2_{\log} = 0.9516$ (replicações: $0.9408$, $\mathrm{RSE} = 0.0526$) vs. $R^2_{\text{lin}} = 0.9644$; quedas marginais $\Delta\mathrm{PDR}$ de `-0.0816`, `-0.1010`, `-0.1489` e `-0.1889`.
  - **$T_{\text{app}} = 600\text{ s}$:** `0.9911 ± 0.0029` ($N=100$), `0.9827 ± 0.0025` ($250$), `0.9680 ± 0.0025` ($500$), `0.9363 ± 0.0020` ($1000$) e `0.8784 ± 0.0027` ($2000$); $\beta_0 = 1.1740$, $\beta_1 = -0.0361$, $R^2_{\log} = 0.8495$ (replicações: $0.8276$, $\mathrm{RSE} = 0.0205$) vs. $R^2_{\text{lin}} = 0.9997$; quedas marginais de `-0.0084`, `-0.0147`, `-0.0317` e `-0.0579`.
- **$H_2$ (testes *t* pareados `ADR` vs. `RANDOM` e `ADR` vs. `DISTANCE`, $\alpha = 0{,}05$, $\nu = 29$):**
  - **`H2` (`ADR` vs. `RANDOM`, `10` estratos em $R = 2000\text{ m}$):** significativo em `10/10` estratos para $\mathrm{PDR}_{\text{e2e}}$ (ganho relativo de `-98,96%` a `-2,38%`, $t \in [-410{,}53;\, -2{,}25]$, $p_{\max} = 3{,}24 \times 10^{-2}$), `10/10` para $E_{\text{pkt}}$ (`-42,93%` em baixa carga/período longo até `+23758%` sob colapso em $N=2000, p=60\text{ s}$, $t \in [-21{,}15;\, 223{,}33]$, $p_{\max} = 2{,}26 \times 10^{-4}$) e `9/10` para `jfi_global` (`-99,14%` a `-0,06%`).
  - **`H2-DIST` (`ADR` vs. `DISTANCE`, `15` estratos em $R = 2000\text{ m}$ e $R = 6000\text{ m}$):** significativo em `15/15` estratos para $\mathrm{PDR}_{\text{e2e}}$ (`-99,33%` a `-6,99%`, $t \in [-646{,}00;\, -20{,}83]$, $p_{\max} = 5{,}47 \times 10^{-19}$), $E_{\text{pkt}}$ (`+70,78%` a `+96200%`, $p_{\max} = 2{,}17 \times 10^{-4}$) e `jfi_global` (`-99,35%` a `-3,10%`, $p_{\max} = 8{,}76 \times 10^{-14}$), evidenciando o gargalo real de *downlink* do `ADR` em gateway único sujeito ao *duty cycle* EU868.
- **$H_3$ (`DC_ON` vs. `DC_OFF` em `ADR`, $T_{\text{app}} = 60\text{ s}$, $\alpha = 0{,}05$, $\nu = 29$, `5` níveis de $N$):**
  - `dc_block_rate`: significativo em `5/5` (`0.1275` a `0.6310` com DC ligado vs. `0.0000` desligado; $t \in [28{,}68;\, 3153{,}52]$, $p \le 7{,}78 \times 10^{-23}$);
  - `pdr_end_to_end`: significativo em `5/5`, queda de `-0.1801` ($N=100$, $t=-30{,}01$), `-0.2295` ($N=250$, $t=-34{,}88$), `-0.0146` ($500$), `-0.0036` ($1000$) e `-0.0004` ($2000$, $p=3{,}33 \times 10^{-2}$);
  - `pdr_phy`: significativo em `4/5` (não significativo em $N=250$, $p=0{,}427$); para $N \ge 500$, `DC_ON` eleva $\mathrm{PDR}_{\text{phy}}$ (`+0.0661` em $N=500$, $t=31{,}80$) por reduzir o tráfego efetivamente injetado na PHY;
  - `collision_rate_phy`: significativo em `5/5` (`+0.0130` em $N=100$, `+0.0792` em $N=250$, `-0.0143` em $N=500$, `+0.0023` em $N=1000$ e $2000$);
  - `mean_e2e_delay_ms`: significativo em `5/5`, aumento de `+1002,3 ms` ($N=100$) até `+2440,1 ms` ($N=250$, $t=59{,}28$, $p=8{,}09 \times 10^{-32}$) devido ao reagendamento `PostponeTransmission`;
  - `energy_per_delivered_packet_j`: significativo em `5/5`, maior sob `DC_ON` em $N \in \{100, 250\}$ (`+0.0173` e `+0.0186 J/pkt`) e menor em $N \ge 500$ (`-1.40`, `-6.80` e `-24.80 J/pkt`, $p \le 7{,}62 \times 10^{-3}$) pelo descarte na MAC antes da transmissão PHY.
- **Equidade espacial (`QP-04`; JFI global e coroas `inner`/`middle`/`outer`, $R = 2000\text{ m}$ e $R = 6000\text{ m}$):** em $R=2000\text{ m}, p=60\text{ s}$ e $N=2000$, `DISTANCE` mantém $\mathrm{JFI} = 0.6706 \pm 0.0019$ (`inner = 0.9456`, `outer = 0.6436`) e `RANDOM` atinge `0.5108 ± 0.0040` (`0.7017` / `0.4573`), enquanto `ADR` colapsa para `0.0044 ± 0.0007` (efeito de captura concentrado na coroa `inner`). Em $p=600\text{ s}$ e $N=2000$, `DISTANCE` preserva alta equidade tanto em $R=2000\text{ m}$ (`0.9607 ± 0.0011`) quanto em $R=6000\text{ m}$ (`0.9418 ± 0.0019`), frente a `0.2929 ± 0.0019` e `0.2791 ± 0.0020` do `ADR`.
- **ANOVA $5 \times 3 \times 2$ (`factors`, `900` execuções, $\sum \nu = 899$, $\sum \eta^2 = 1{,}0$):**
  - `pdr_end_to_end`: `B` (`sf_strategy`, `35,64%`), `C` (`app_period_s`, `27,30%`), `A` (`n_devices`, `24,13%`), `AB` (`5,72%`), `Error = 0,17%` (todos os efeitos $p < 10^{-15}$);
  - `goodput_bps`: `C` (`24,45%`), `B` (`20,54%`), `A` (`19,15%`), `AB` (`12,49%`), `BC` (`12,33%`), `Error = 0,07%`;
  - `collision_rate_phy`: `A` (`30,60%`), `ABC` (`25,66%`), `B` (`17,96%`), `C` (`9,24%`), `Error = 0,40%`;
  - `jfi_global`: `B` (`40,46%`), `A` (`18,94%`), `C` (`18,37%`), `AB` (`10,35%`), `Error = 0,17%`;
  - `energy_per_delivered_packet_j`: `AB` (`9,83%`, $p = 9{,}5 \times 10^{-24}$), `ABC` (`9,10%`, $p = 6{,}1 \times 10^{-22}$), `A` (`4,96%`, $p = 1{,}2 \times 10^{-13}$), `Error = 62,50%` (alta dispersão relativa nas replicações saturadas de `ADR` com $N=2000, p=60\text{ s}$, onde o mínimo estacionário observado em toda a campanha foi $P_{\text{succ}} = 31$ pacotes em `fact_n2000_adr_p60_r12`, $E_{\text{pkt}} = 264{,}47\text{ J}$; ainda assim $P_{\text{succ}} > 0$ e $E_{\text{pkt}}$ é finito positivo em 100% das `1350` execuções).
- **Revalidação cruzada independente (`scipy` / `numpy` sobre os 7 artefatos reais):** `point_statistics.csv` (`540` linhas) vs. `scipy.stats.t.interval` com erro máximo $9{,}10 \times 10^{-13}$ (quantis vs. `numpy.percentile`: $8{,}88 \times 10^{-16}$); `hypothesis_paired_tests.csv` (`180` linhas) vs. `scipy.stats.ttest_rel` com erro máximo $2{,}27 \times 10^{-13}$ em $t$ e $1{,}06 \times 10^{-14}$ em $p$; regressão $H_1$ vs. `scipy.stats.linregress` com erro $\le 6{,}66 \times 10^{-16}$; ANOVA *p*-valores vs. `scipy.stats.f.sf` com erro máximo $2{,}14 \times 10^{-19}$ e identidade $\sum SS = SST$ com erro relativo $< 10^{-15}$. Zero `NaN` ou `Inf` nos 7 artefatos; únicos `5` campos vazios correspondem à guarda `relative_gain_pct = None` em `H3 / dc_block_rate` ($\bar{Y} = 0$).
- **Backup:** `~/backups/lorawan-ns3-perf-eval/sprint07_processed_tables.tar.zst` (`206 KiB`), `SHA-256 = 0de2ada81ea4ad001e8442997e37a897787e8be7f93b3cf55dff8d5062e892ea` (checksum verificado com `sha256sum -c`: `SUCESSO`).

## 9. Transição para a Sprint 8 (12/01/2027 a 18/01/2027)

Com `MetricsCalculator` e `StatisticalEngine` (**CA-007**) homologados e as tabelas persistidas em `data/processed/`, a **Sprint 8** conclui o `EP-06` e inicia o `EP-07` (Relatório Final SBC — 14 páginas):

1. **Visualização científica SBC (`src/adapters/driven/` + CLI `plot-campaign`, Raj Jain Cap. 10):** figuras PDF vetoriais determinísticas, em alto contraste e com distinção por marcadores/tracejados (compatível com escala de cinza), exportadas para `docs/trabalho/sbc-papers/relatorio-final/figures/`:
   - PDR vs. densidade com barras de erro IC 95% (`point_statistics.csv`);
   - colisões e tráfego por SF (`sf_distribution_statistics.csv`);
   - energia por pacote entregue (`point_statistics.csv`);
   - JFI por coroa de distância (`stratified_jfi_statistics.csv`);
   - contraste `DC_ON` × `DC_OFF` para $H_3$ (`hypothesis_paired_tests.csv`).
1. **Estruturação de `docs/sbc-papers/relatorio-final/`:** projeto LaTeX de 14 páginas a partir de `proposta-parcial/`, com a Seção 4 atualizada (`adrHistoryRange = 4`, `3000/6600 s`) e a caracterização do host híbrido `i7-1355U` ([nota.md](nota.md), [sprint06.md](sprint06.md)).
1. **Seção 5 (*Avaliação de Desempenho e Resultados*, meta de 4,5 páginas):** discussão dos gráficos e tabelas inferenciais frente a `QP-01..QP-04` e $H_1, H_2, H_3$, conforme [verbos.md](verbos.md) e [guia_revisao.md](guia_revisao.md).
