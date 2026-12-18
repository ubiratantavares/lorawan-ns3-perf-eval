# Sprint 4 (15/12/2026 a 21/12/2026) — Plataforma Orquestradora Python em Arquitetura Hexagonal com Suporte da Antigravity CLI

- **Período:** 15/12/2026 a 21/12/2026

- **Épico:** `EP-04` (Arquitetura Hexagonal & Engenharia C++/Python)

- **Status:** Planejada (especificação pronta para execução)

- **Fontes Normativas:** [plan.md](plan.md), [backlog.md](backlog.md), [sdd-lorawan.md](sdd-lorawan.md), [estrutura_pasta.md](estrutura_pasta.md), [termos-tecnicos-lorawan.md](termos-tecnicos-lorawan.md), [ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md), [ADR-002](../adr/002-desenho-experimental.md), [ADR-003](../adr/003-mitigacao-riscos-simulacao-lorawan.md), [ADR-004](../adr/004-ambiente-build-cmake-e-ponte-scratch.md)

- **Insumos Consolidados:** [sprint01.md](sprint01.md), [sprint02.md](sprint02.md) (tag `v0.2-proposta-parcial`) e [sprint03.md](sprint03.md) (binário C++ `lorawan-eval-scenario` homologado)

A Sprint 4 encerra o épico **EP-04** ao implementar a plataforma orquestradora em Python segundo **Arquitetura Hexagonal (*Ports & Adapters*)**, **SOLID** e **Clean Code**. 
Com o motor C++ (`sim-ns3/`) já homologado na Sprint 3 para consumir cenários via CLI (**CT-001**) e emitir métricas brutas (**CT-003**), esta sprint constrói o núcleo de domínio 
puro (`src/core/`), as portas abstratas (`src/ports/`) e os adaptadores (`src/adapters/`) responsáveis por expandir campanhas fatoriais (`configs/campaigns/main_factorial.yaml`), 
executar o binário otimizado do `ns-3.48` em paralelo, gerar metadados de proveniência (**CT-002**) e persistir resultados imutáveis em `data/raw/` com cobertura 
automatizada (`pytest` >= 80%, `ruff` e `mypy --strict`).

## 1. Visão Geral, Rastreabilidade e Verificação Preliminar

### 1.1 Matriz de Tarefas e Rastreabilidade SDD

| Tarefa | Escopo Técnico | Requisitos e Domínio | Contratos e Critérios |
| :--- | :--- | :--- | :--- |
| **[EP-04] - Tarefa 4.1** | Planejamento `/plan` na `agy`, modelo de domínio (`src/core/domain/`) e serviços puros (`CampaignExpander`, `PacketConservationChecker`) | `RF-008`, `RNF-003`, `RNF-007`, `DOM-01..03` | `CT-001..003`, `CA-001`, `CA-004` |
| **[EP-04] - Tarefa 4.2** | Portas *driven* e *driving* (`src/ports/`) via `typing.Protocol` (DIP) sem dependências de SO | `RNF-003`, `RNF-007` | Fronteira abstrata para `CT-001..003` |
| **[EP-04] - Tarefa 4.3** | Adaptadores *driven*: `JsonSchemaContractValidator`, `YamlConfigLoader`, `SubprocessNs3Adapter` e `FileSystemResultsAdapter` | `RF-003`, `RF-005`, `RNF-001`, `RNF-005` | `CT-001..003`, `CA-001`, `CA-002`, `CA-005` |
| **[EP-04] - Tarefa 4.4** | Serviço `ExperimentOrchestrator` com paralelismo eficiente em memória (`ProcessPoolExecutor`) e CLI (`src/adapters/driving/`) | `RF-005`, `RF-008`, `RNF-002`, `RNF-006` | `45` pontos × `30` runs (`1350` CT-001) + `3` degenerados |
| **[EP-04] - Tarefa 4.5** | Suíte `pytest` (unitários + E2E real com `ns-3`), `./scripts/qa.sh`, auditoria `agy -p` e versionamento Git | `RNF-001`, `RNF-003`, `RNF-006`, `RNF-007` | `CA-001`, `CA-002`, `CA-004`, `CA-005`, cobertura >= 80% |

### 1.2 Insumos Herdados e Fluxo Arquitetural

- **Contratos JSON Schema (draft 2020-12):** [ct-001-scenario.schema.json](../../configs/schemas/ct-001-scenario.schema.json) (`n_channels` em `1..8`, 
[ADR-004](../adr/004-ambiente-build-cmake-e-ponte-scratch.md)), [ct-002-metadata.schema.json](../../configs/schemas/ct-002-metadata.schema.json) 
(14 campos obrigatórios + `host`) e [ct-003-metrics.schema.json](../../configs/schemas/ct-003-metrics.schema.json) (descritor tabular de `packets.csv` e `nodes.csv`).

- **Configurações e fixtures:** [default_scenario.yaml](../../configs/default_scenario.yaml), [main_factorial.yaml](../../configs/campaigns/main_factorial.yaml) e 
[ct003_packets_sample.csv](../../tests/fixtures/ct003_packets_sample.csv).

- **Motor C++ (Sprint 3):** executável `sim-ns3/ns-3.48/build/scratch/ns3.48-lorawan-eval-scenario-optimized` (com *RPATH* embutido para `sim-ns3/ns-3.48/build/lib/`), 
provisionado por [provision.sh](../../sim-ns3/scripts/provision.sh) e auditado por [smoke_sprint3.py](../../sim-ns3/scripts/smoke_sprint3.py).

- **Ambiente Python:** Python >= 3.14 via `uv` (`.venv`), regido por [pyproject.toml](../../pyproject.toml) (`module-name = "src"`, `mypy --strict`, `ruff`, 
`pytest --cov=src --cov-fail-under=80`) e [scripts/qa.sh](../../scripts/qa.sh).

```mermaid
flowchart LR
    CLI["CLI Adapter<br/>src/adapters/driving/cli.py"] --> P_ORCH["IExperimentOrchestrator<br/>src/ports/driving/"]
    P_ORCH --> ORCH["ExperimentOrchestrator<br/>src/adapters/driving/orchestrator.py"]
    ORCH --> CORE["Core Puro (RNF-007)<br/>ScenarioSpec, RunMetadata,<br/>CampaignExpander, ConservationChecker"]
    ORCH --> P_RUN["INs3SimulationRunner<br/>src/ports/driven/"]
    ORCH --> P_REPO["IResultsRepository<br/>src/ports/driven/"]
    P_RUN --> AD_NS3["SubprocessNs3Adapter<br/>(CT-001 -> CLI, CT-002, CT-003)"]
    P_REPO --> AD_FS["FileSystemResultsAdapter<br/>(data/raw/, escrita atômica CA-005)"]
    AD_NS3 --> NS3["Binário Otimizado<br/>ns3.48-lorawan-eval-scenario-optimized"]
```

### 1.3 Pré-Verificação no Terminal Ubuntu (*Pre-flight Check*)

No terminal Linux Ubuntu, ative o ambiente `.venv` na raiz do repositório e confirme a integridade da base herdada antes de iniciar as edições:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate
uv sync

# Provisiona e compila o binário C++ caso a árvore local ns-3.48 ainda não esteja construída
if [[ ! -x sim-ns3/ns-3.48/build/scratch/ns3.48-lorawan-eval-scenario-optimized ]]; then
  ./sim-ns3/scripts/provision.sh
  (cd sim-ns3/ns-3.48 && \
    ./ns3 configure --build-profile=optimized --enable-modules=lorawan --enable-tests --enable-examples \
      -- -DNS3_CCACHE=OFF -DNS3_WARNINGS=ON -DNS3_WARNINGS_AS_ERRORS=ON && \
    ./ns3 build lorawan-eval-scenario -j 4)
fi

python sim-ns3/scripts/smoke_sprint3.py
./scripts/qa.sh
```

## 2. [EP-04] - Tarefa 4.1: Planejamento na `agy` e Núcleo de Domínio Puro (`src/core/`)

Pelo requisito **RNF-007**, nenhum módulo de `src/core/` pode importar bibliotecas de sistema operacional, 
subprocessos ou E/S (`os`, `sys`, `subprocess`, `pathlib`, `shutil`, `tempfile`, `platform`, `socket`, `yaml`, `jsonschema`, `pandas`, `matplotlib`, `seaborn`). 
Também não devem ser criadas classes ociosas reservadas a sprints futuras (como `MetricsCalculator` ou `StatisticalEngine`, previstas para as Sprints 5 e 7), mantendo o núcleo enxuto 
e 100% exercitado pelos testes.

### Passo 1: Sessão Interativa `agy` e Plano Arquitetural (`/plan`)

Inicie a Antigravity CLI na raiz do repositório:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
agy
```

Gere o plano revisável em `/artifact` ancorado nas especificações e contratos reais:

> `/plan Leia docs/md/sdd-lorawan.md, docs/md/estrutura_pasta.md, docs/adr/002-desenho-experimental.md, docs/adr/003-mitigacao-riscos-simulacao-lorawan.md, 
docs/adr/004-ambiente-build-cmake-e-ponte-scratch.md, configs/schemas/ct-001-scenario.schema.json, configs/schemas/ct-002-metadata.schema.json, 
configs/schemas/ct-003-metrics.schema.json, configs/default_scenario.yaml, configs/campaigns/main_factorial.yaml e sim-ns3/scenarios/lorawan-eval-scenario.cc. 
Gere um plano em /artifact com os módulos, classes e assinaturas estritas (Python 3.14, mypy --strict) para implementar a Sprint 4 em src/core/, src/ports/ e src/adapters/, 
garantindo RNF-007 (zero E/S em src/core), invocação direta do binário ns3.48-lorawan-eval-scenario-optimized e uso de memória O(max_workers) na execução paralela.`

Revise o plano via `/artifact` confirmando: 

(1) ausência total de `pathlib`/`os`/`subprocess` em `src/core/` e `src/ports/`; 
(2) imports absolutos `src.core...`, `src.ports...`, `src.adapters...`; e 
(3) retorno leve de `RunMetadata` entre *workers* paralelos (evitando trafegar dezenas de milhões de registros `PacketRecord` via `pickle` na campanha de 1350 execuções).

### Passo 2: Modelo de Domínio (`src/core/domain/`)

| Módulo | Classes (`DOM-01..03`) | Responsabilidades e Invariantes |
| :--- | :--- | :--- |
| `exceptions.py` | `DomainError`, `ScenarioValidationError`, `PacketConservationError`, `ResultAlreadyExistsError`, `SimulationExecutionError` | Exceções semânticas para violações de `CA-001`, `CA-004`, `CA-005` e falhas do simulador. |
| `enums.py` | `Region` (`EU868`), `SfStrategy` (`RANDOM`, `DISTANCE`, `ADR`, `FIXED_SF12`), `PacketStatus` (6 valores do `CT-003`) | `enum.StrEnum` espelhando exatamente os valores literais de `CT-001` e `CT-003`. |
| `value_objects.py` | `TopologyConfig`, `LoraSettings`, `TrafficConfig`, `StochasticConfig`, `HostInfo` | `@dataclass(frozen=True, slots=True)` validando em `__post_init__`: `radius_m` $\in [100, 10000]$, `n_gateways >= 1`, `n_devices >= 1`, `n_channels` $\in [1, 8]$, `payload_bytes` $\in [1, 222]$, `app_period_s > 0`, `rng_seed >= 1`, `rng_run >= 1`. |
| `entities.py` | `ScenarioSpec` (`CT-001`), `RunMetadata` (`CT-002`), `PacketRecord`, `NodeRecord` (`CT-003`), `SimulationRun` | `ScenarioSpec` impõe `contract_version == "1.0"`, `scenario_id` $\sim$ `^[a-z0-9_-]+$`, `duration_seconds > 0`, `warmup_seconds >= 0` e **`warmup_seconds < duration_seconds` (`CA-001`)**, com `from_dict()` e `to_dict()` determinísticos. |

Prompt na `agy`:

> `Implemente em src/core/domain/ os módulos exceptions.py, enums.py, value_objects.py, entities.py e exporte a API pública em src/core/domain/__init__.py. Cumpra mypy --strict, 
ruff (py314), RNF-007 e todas as invariantes de CT-001 (incluindo n_channels em 1..8 e CA-001), CT-002 e CT-003.`

### Passo 3: Serviços Puros de Domínio (`src/core/services/`)

1. **`campaign_expander.py` (`CampaignExpander` — `RF-008`):** recebe o dicionário de campanha (`Mapping[str, Any]`, carregado externamente de [main_factorial.yaml](../../configs/campaigns/main_factorial.yaml)) e expande:

   - **`factors` (Fatorial 5 × 3 × 2 = 30 pontos × `rng_run` `1..30` = 900 instâncias):** `scenario_id` determinístico `fact_n{n_devices}_{sf_strategy.lower()}_p{int(app_period_s)}_r{rng_run:02d}`.

   - **`complementary` (15 pontos × `1..30` = 450 instâncias):**

     - `E-DC` (5 pontos: `ADR`, `60 s`, `duty_cycle_enabled=false` → 150 instâncias `edc_n{n_devices}_adr_p60_nodc_r{rng_run:02d}`);

     - `E-R` (10 pontos: `radius_m=6000`, `600 s`, `DISTANCE`/`ADR` → 300 instâncias `er_rad6000_n{n_devices}_{sf_strategy.lower()}_p600_r{rng_run:02d}`).

     - Total da campanha fatorial (`factors` + `complementary`): **1350 instâncias `ScenarioSpec`** com `scenario_id` únicos.

   - **`degenerate_tests` (`expand_degenerate` ou flag `include_degenerate`):** expande os 3 casos funcionais (`D-SF12`, `D-SINGLE`, `D-NEAR`) com `rng_run = stochastic.rng_runs.first` (`1`), gerando **3 instâncias** (`d_sf12_n100_fixed_sf12_p600_r01`, `d_single_n1_distance_p600_r01`, `d_near_rad100_n5_distance_p600_r01`).

2. **`conservation_checker.py` (`PacketConservationChecker` — `CA-004`):** recebe `packets: Sequence[PacketRecord]` e `nodes: Sequence[NodeRecord]` e lança `PacketConservationError` se violada qualquer das duas equações:

   - **Por dispositivo final:** `node.packets_generated == |tx_ids(node_id)| + |dc_blocked_ids(node_id)|`, exigindo ainda `gateway_id == -1`, `rssi_dbm is None` e `snr_db is None` em todo `DUTY_CYCLE_BLOCKED`.

   - **Por gateway (`gateway_id >= 0`):** a contagem dos 5 desfechos PHY (`SUCCESS`, `COLLISION`, `UNDER_SENSITIVITY`, `NO_MORE_RECEIVERS`, `GW_TX_BUSY`) para aquele gateway coincide exatamente com o total global de `packet_id` transmitidos no ar (`status != DUTY_CYCLE_BLOCKED`).

Prompt na `agy`:

> `Implemente campaign_expander.py (CampaignExpander) e conservation_checker.py (PacketConservationChecker) em src/core/services/ e exporte-os em __init__.py, sem qualquer dependência de E/S (RNF-007) e compatíveis com mypy --strict.`

### Passo 4: Verificação Gradual no Terminal Ubuntu

```bash
python -m ruff check src/core
python -m mypy src/core
python -c '
import ast, pathlib
forbidden = {"os", "sys", "subprocess", "pathlib", "shutil", "tempfile", "platform", "socket", "yaml", "pandas", "matplotlib", "seaborn", "jsonschema"}
for p in pathlib.Path("src/core").rglob("*.py"):
    for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
        mods = {a.name.split(".")[0] for a in n.names} if isinstance(n, ast.Import) else ({n.module.split(".")[0]} if isinstance(n, ast.ImportFrom) and n.module else set())
        assert not (mods & forbidden), f"RNF-007 violado em {p}: {mods & forbidden}"
print("[PASS] RNF-007 confirmado em src/core/")
```

## 3. [EP-04] - Tarefa 4.2: Portas da Arquitetura Hexagonal (`src/ports/` — DIP)

A camada `src/ports/` contém apenas interfaces `typing.Protocol` referenciando tipos nativos e objetos de `src.core.domain`. (A porta `IAnalysisService` 
prevista em [estrutura_pasta.md](estrutura_pasta.md) permanece reservada às Sprints 5–7 junto com `DOM-04`, evitando código não referenciado na cobertura da Sprint 4.)

| Porta | Arquivo | Assinaturas Obrigatórias |
| :--- | :--- | :--- |
| **`INs3SimulationRunner`** (*Driven*) | `src/ports/driven/simulation_runner.py` | DTO imutável `SimulationExecutionOutput(metadata: RunMetadata, packets: tuple[PacketRecord, ...], nodes: tuple[NodeRecord, ...], raw_packets_csv: bytes, raw_nodes_csv: bytes)` e método `run_scenario(self, scenario: ScenarioSpec, campaign_id: str) -> SimulationExecutionOutput`. |
| **`IResultsRepository`** (*Driven*) | `src/ports/driven/results_repository.py` | `exists(self, campaign_id: str, scenario_id: str) -> bool`<br>`save_execution(self, campaign_id: str, scenario: ScenarioSpec, output: SimulationExecutionOutput) -> str`<br>`load_run(self, campaign_id: str, scenario_id: str) -> SimulationRun` |
| **`IExperimentOrchestrator`** (*Driving*) | `src/ports/driving/experiment_orchestrator.py` | `run_single(self, scenario: ScenarioSpec, campaign_id: str) -> SimulationRun`<br>`run_campaign(self, scenarios: Sequence[ScenarioSpec], campaign_id: str, max_workers: int = 1) -> tuple[RunMetadata, ...]` |

> **Decisão de eficiência e determinismo:** (1) `SimulationExecutionOutput` carrega `raw_packets_csv` e `raw_nodes_csv` para que o repositório grave em disco os bytes exatos produzidos 
pelo C++, preservando a identidade SHA-256 exigida pelo **CA-002**; (2) `run_campaign` retorna apenas `tuple[RunMetadata, ...]` (já tendo persistido os CSVs em cada *worker*), 
mantendo o consumo de RAM em $O(\text{max\_workers})$ (~150 MB em vez de > 8 GB para os ~35 milhões de linhas das 1350 execuções).

Prompt na `agy` e validação imediata:

> `Implemente em src/ports/driven/ (simulation_runner.py e results_repository.py) e src/ports/driving/ (experiment_orchestrator.py) os contratos typing.Protocol acima, 
exportando-os nos respectivos __init__.py sem importar módulos de SO ou E/S.`

```bash
python -m ruff check src/ports
python -m mypy src/core src/ports
```

## 4. [EP-04] - Tarefa 4.3: Adaptadores Secundários (*Driven* — `src/adapters/driven/`)

### Passo 1: Mapeamento `CT-001` → Flags do Executável C++ (`ns3.48-lorawan-eval-scenario-optimized`)

Invocar o binário compilado diretamente (em vez do wrapper `./ns3 run`) elimina a disputa pelo *lock* do CMake/Ninja em execuções paralelas e economiza ~0,4 s de *overhead* por invocação. 
As flags devem corresponder exatamente a [lorawan-eval-scenario.cc](../../sim-ns3/scenarios/lorawan-eval-scenario.cc):

| Campo `ScenarioSpec` (`CT-001`) | Flag C++ | Formato | Campo `ScenarioSpec` (`CT-001`) | Flag C++ | Formato |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `scenario_id` | `--scenarioId` | `str` | `lora_settings.sf_strategy` | `--sfStrategy` | `str` (`ADR`, etc.) |
| `duration_seconds` | `--durationSeconds` | `float` | `lora_settings.duty_cycle_enabled` | `--dutyCycleEnabled` | `"true"` / `"false"` |
| `warmup_seconds` | `--warmupSeconds` | `float` | `lora_settings.realistic_channel` | `--realisticChannel` | `"true"` / `"false"` |
| `topology.radius_m` | `--radiusM` | `float` | `traffic.app_period_s` | `--appPeriodS` | `float` |
| `topology.n_gateways` | `--nGateways` | `int` | `traffic.payload_bytes` | `--payloadBytes` | `int` (`1..222`) |
| `topology.n_devices` | `--nDevices` | `int` | `stochastic.rng_seed` | `--rngSeed` | `int` (`>= 1`) |
| `lora_settings.region` | `--region` | `"EU868"` | `stochastic.rng_run` | `--rngRun` | `int` (`>= 1`) |
| `lora_settings.n_channels` | `--nChannels` | `int` (`1..8`) | *(diretório temporário)* | `--outputDir` | caminho de *staging* |

### Passo 2: Especificação dos Quatro Módulos *Driven*

1. **`schema_validator.py` (`JsonSchemaContractValidator`):**

   - Valida dicionários `CT-001` e `CT-002` com `Draft202012Validator(..., format_checker=Draft202012Validator.FORMAT_CHECKER)` + checagem `warmup_seconds < duration_seconds` 
   (**CA-001**, lançando `ScenarioValidationError`).

   - **Atenção à estrutura do `CT-003`:** [ct-003-metrics.schema.json](../../configs/schemas/ct-003-metrics.schema.json) define descritores tabulares em `properties.packets_csv.const` 
   e `properties.nodes_csv.const` (lista de especificações `{name, type, nullable, constraints}`). O método `validate_ct003_csv(packets_bytes, nodes_bytes)` deve ler essas definições 
   do esquema para validar a ordem exata dos cabeçalhos, os tipos/limites de cada célula, a nulabilidade exclusiva de `rssi_dbm`/`snr_db` e o `enum` dos 6 `status`, convertendo as 
   linhas em tuplas `(tuple[PacketRecord, ...], tuple[NodeRecord, ...])`.

2. **`yaml_config_loader.py` (`YamlConfigLoader`):** carrega cenários (`load_scenario`) e campanhas (`load_campaign_dict`) em UTF-8 via `yaml.safe_load`, validando cenários 
com `JsonSchemaContractValidator`.

3. **`subprocess_ns3_adapter.py` (`SubprocessNs3Adapter`):**

   - Valida o `CT-001` antes de executar (**CA-001**) e calcula `scenario_sha256` sobre JSON canônico (`json.dumps(scenario.to_dict(), sort_keys=True, separators=(",", ":"))`).

   - Obtém `git_commit` (`git rev-parse HEAD`, 40 hex), `git_dirty` (`bool(git status --porcelain)`) e `host` (`platform.platform()`, `os.cpu_count() or 1`), permitindo 
   cachear `git_commit`/`git_dirty`/`host` na instância para evitar milhares de chamadas ao Git durante uma campanha.

   - Executa o binário C++ em `tempfile.TemporaryDirectory`, mede `started_at`/`finished_at` (UTC RFC 3339 com sufixo `"Z"`) e `wall_clock_s` (`time.perf_counter()`), 
   lança `SimulationExecutionError` se `returncode != 0`, valida `RunMetadata` contra o `CT-002` e os CSVs contra o `CT-003`, e retorna `SimulationExecutionOutput`.

4. **`filesystem_results_adapter.py` (`FileSystemResultsAdapter`):**

   - Destino padrão: `data/raw/<campaign_id>/<scenario_id>/` (**RF-005**).

   - **Regra CA-005:** se o diretório alvo já existir, lança imediatamente `ResultAlreadyExistsError` sem tocar no conteúdo existente.

   - Grava `metadata.json` (`indent=2`), `packets.csv` (`raw_packets_csv`) e `nodes.csv` (`raw_nodes_csv`) em diretório temporário irmão `.tmp_<scenario_id>_<pid>_<uuid4>` 
   e promove-o atomicamente com `Path.rename(target_dir)` (capturando `FileExistsError`/`OSError` de corrida concorrente e convertendo em `ResultAlreadyExistsError`).

### Passo 3: Implementação via `agy` e Checagem Estática

> `Implemente em src/adapters/driven/ os módulos schema_validator.py, yaml_config_loader.py, subprocess_ns3_adapter.py e filesystem_results_adapter.py conforme especificado, 
exportando-os em src/adapters/driven/__init__.py com suporte total a mypy --strict e ruff.`

```bash
python -m ruff check src/adapters/driven
python -m mypy src/
```

## 5. [EP-04] - Tarefa 4.4: Orquestrador Paralelo (`RF-008`) e Adaptador CLI (`src/adapters/driving/`)

### Passo 1: `ExperimentOrchestrator` (`src/adapters/driving/orchestrator.py`)

- **`run_single(scenario, campaign_id) -> SimulationRun`:**

  1. Falha imediatamente com `ResultAlreadyExistsError` se `repository.exists(campaign_id, scenario.scenario_id)` (**CA-005** *fail-fast* antes de gastar CPU no `ns-3`).

  2. Executa `output = runner.run_scenario(scenario, campaign_id)`.

  3. Audita `PacketConservationChecker.verify(output.packets, output.nodes)` (**CA-004**) antes de persistir.

  4. Salva via `repository.save_execution(campaign_id, scenario, output)` e retorna `SimulationRun`.

- **`run_campaign(scenarios, campaign_id, max_workers=1) -> tuple[RunMetadata, ...]`:**

  1. Pré-valida unicidade de `scenario_id` no lote e ausência de diretórios já existentes para todos os itens (**CA-005**).

  2. Se `max_workers == 1`, executa no processo atual retornando `tuple(run.metadata for run in ...)`.

  3. Se `max_workers > 1`, utiliza `concurrent.futures.ProcessPoolExecutor(max_workers=max_workers)` invocando uma **função *worker* de escopo de módulo** (serializável por `pickle`) 
  ou um *executor/mapper* injetável (permitindo testes unitários com *fakes* em memória sem erro de *pickling*), persistindo cada execução no próprio *worker* e retornando 
  apenas `RunMetadata` na mesma ordem de `scenarios`.

### Passo 2: CLI da Plataforma (`src/adapters/driving/cli.py`)

Implemente via `argparse` (`python -m src.adapters.driving.cli`) os três subcomandos:

- `validate-campaign --campaign configs/campaigns/main_factorial.yaml [--include-degenerate]`: expande e valida todas as instâncias contra o `CT-001`, exibindo o sumário por 
bloco (`factors=900`, `E-DC=150`, `E-R=300`, `total=1350`; `+3` com `--include-degenerate`).

- `run-scenario --scenario configs/default_scenario.yaml --campaign-id <id> [--output-root data/raw] [--ns3-binary <path>]`.

- `run-campaign --campaign configs/campaigns/main_factorial.yaml [--workers 4] [--limit N] [--include-degenerate | --only-degenerate] [--output-root data/raw] [--ns3-binary <path>]`.

Prompt na `agy`:

> `Implemente orchestrator.py (ExperimentOrchestrator) e cli.py em src/adapters/driving/ e exporte-os em __init__.py. Garanta função worker de nível de módulo compatível com 
pickle para ProcessPoolExecutor, consumo de memória O(max_workers) retornando tuple[RunMetadata, ...] em run_campaign, e conformidade com mypy --strict e ruff.`

### Passo 3: Teste Operacional Interativo no Terminal Ubuntu

```bash
source .venv/bin/activate

# 1. Validação seca da matriz experimental (1350 cenários + 3 degenerados)
python -m src.adapters.driving.cli validate-campaign --campaign configs/campaigns/main_factorial.yaml

python -m src.adapters.driving.cli validate-campaign --campaign configs/campaigns/main_factorial.yaml --include-degenerate

# 2. Execução unitária real em /tmp (mantendo data/raw/ limpo para a Sprint 6)
rm -rf /tmp/s4_cli

python -m src.adapters.driving.cli run-scenario \
  --scenario configs/default_scenario.yaml \
  --campaign-id s4_smoke --output-root /tmp/s4_cli

ls -la /tmp/s4_cli/s4_smoke/base_n100_adr_p600_r01/

# 3. Verificação imediata de CA-005 (segunda execução sobre o mesmo destino deve retornar erro != 0)

python -m src.adapters.driving.cli run-scenario \
  --scenario configs/default_scenario.yaml \
  --campaign-id s4_smoke --output-root /tmp/s4_cli && echo "[PASS] CA-005 bloqueou sobrescrita"

# 4. Execução paralela real dos 3 testes degenerados com 2 processos trabalhadores

python -m src.adapters.driving.cli run-campaign \
  --campaign configs/campaigns/main_factorial.yaml \
  --only-degenerate --workers 2 --output-root /tmp/s4_cli

rm -rf /tmp/s4_cli
```

## 6. [EP-04] - Tarefa 4.5: Suíte `pytest`, Pipeline `./scripts/qa.sh`, Auditoria `agy -p` e Commit

### Passo 1: Matriz da Pirâmide de Testes (`tests/`)

| Arquivo | Escopo e Asserções Principais | Rastreabilidade |
| :--- | :--- | :--- |
| `tests/unit/test_rnf007_core_isolation.py` | Inspeção AST garantindo zero imports proibidos de SO/E/S em `src/core/` e `src/ports/`. | `RNF-007` |
| `tests/unit/test_domain_models.py` | Validação de `ScenarioSpec`, rejeição de `warmup >= duration`, `n_channels` fora de `1..8`, parâmetros fora de faixa e *round-trip* `from_dict`/`to_dict`. | `DOM-01..03`, `CA-001` |
| `tests/unit/test_campaign_expander.py` | Contagem exata (`900 + 150 + 300 = 1350`), unicidade de `scenario_id`, validade `CT-001` de todas as 1350 instâncias e expansão dos `3` `degenerate_tests`. | `RF-008`, `CT-001` |
| `tests/unit/test_conservation_ca004.py` | Aprovação de lotes íntegros (com/sem `DUTY_CYCLE_BLOCKED`, multi-gateway) e falha `PacketConservationError` sob perda de desfecho PHY, contagem divergente ou `gateway_id != -1` em bloqueio DC. | `RF-004`, `CA-004` |
| `tests/unit/test_results_repository_ca005.py` | Escrita atômica em `tmp_path`, `load_run`, preservação byte a byte de `packets.csv` e lançamento de `ResultAlreadyExistsError` na tentativa de sobrescrita. | `RF-005`, `CA-005` |
| `tests/unit/test_orchestrator_and_cli.py` | Coordenação com *fakes*, *fail-fast* `CA-005` antes do runner, aborto de gravação se `CA-004` falhar, execução com `max_workers=2` e subcomandos da CLI. | `RF-008`, `RNF-002..003` |
| `tests/integration/test_config_contract.py` | *(Herdado das Sprints 2/3)* Validação dos esquemas `CT-001..003` e limites de `n_channels` (`1..8`). | `CT-001..003`, `CA-001` |
| `tests/integration/test_ns3_pipeline_e2e.py` | Integração real com `ns3.48-lorawan-eval-scenario-optimized`: (1) `metadata.json` válido no `CT-002`; (2) cenário curto `FIXED_SF12` (`app_period_s=60`) validando `DUTY_CYCLE_BLOCKED`, `CT-003` e `CA-004`; (3) duas execuções do mesmo `CT-001` em campanhas distintas gerando **SHA-256 idêntico** em `packets.csv` (**CA-002**); (4) rejeição `CA-001` e `CA-005`. | `RF-003..005`, `CT-002..003`, `CA-001..002`, `CA-004..005` |

### Passo 2: Implementação dos Testes e Pipeline de QA

Prompt na `agy`:

> `Implemente os testes unitários e de integração da tabela acima em tests/unit/ e tests/integration/test_ns3_pipeline_e2e.py sem remover os testes existentes. 
Em seguida rode ./scripts/qa.sh e ajuste código/testes até obter 100% de aprovação com cobertura >= 85% em src/.`

Validação consolidada no terminal Ubuntu (executa `ruff check`, `ruff format --check`, `mypy src/`, `pytest --cov=src --cov-fail-under=80` e `mdformat --check README.md`):

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
./scripts/qa.sh
```

### Passo 3: Auditoria *Headless* (`agy -p`) e Versionamento Git (`RNF-006`)

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval

agy -p "Audite a entrega da Sprint 4: (1) confirme via AST que src/core/ e src/ports/ respeitam RNF-007 e DIP; (2) verifique que CampaignExpander gera 1350 cenários CT-001 únicos 
mais 3 testes degenerados a partir de configs/campaigns/main_factorial.yaml; (3) confirme conformidade de metadata.json com CT-002, proteção CA-005, conservação CA-004 e 
determinismo SHA-256 CA-002; e (4) execute ./scripts/qa.sh reportando testes aprovados e cobertura em src/."

git status -s

git add src/ tests/ docs/md/sprint04.md

git commit -m "feat(python): implementa orquestrador hexagonal, adaptadores ns-3/FS e expansao de campanhas (EP-04 Sprint 4, RF-005, RF-008, RNF-001..003, RNF-007, CT-001..003, CA-001..002, CA-004..005)"
```

## 7. Matriz de Homologação e Definição de Pronto (DoD)

| Critério | Verificação | Condição de Aprovação |
| :--- | :--- | :--- |
| **Isolamento do Domínio (`RNF-007`)** | `test_rnf007_core_isolation.py` | Zero imports de SO, subprocessos ou E/S em `src/core/` e `src/ports/` |
| **Qualidade Python (`RNF-003`)** | `./scripts/qa.sh` | `ruff`, `mypy --strict`, `mdformat` limpos; `pytest` com cobertura >= 80% |
| **Rejeição Prévia (`CA-001`)** | `test_domain_models.py` + E2E | Falha `ScenarioValidationError` antes do `ns-3` se `CT-001` inválido ou `warmup >= duration` |
| **Expansão Fatorial (`RF-008`)** | `cli validate-campaign` + `pytest` | `1350` instâncias `CT-001` únicas (`900 + 150 + 300`) + `3` degenerados |
| **Metadados e Saída (`RF-005`, `CA-005`)** | `test_results_repository_ca005.py` + E2E | `metadata.json` válido no `CT-002`; escrita atômica; `ResultAlreadyExistsError` em duplicatas |
| **Conservação e Determinismo (`CA-002`, `CA-004`)** | `test_conservation_ca004.py` + E2E | Duas equações de conservação exatas e SHA-256 idêntico em `packets.csv` |

### Checklist Formal (DoD — Sprint 4)

- [ ] **[Tarefa 4.1]** `src/core/domain/` e `src/core/services/` (`CampaignExpander`, `PacketConservationChecker`) implementados e isolados (`RNF-007`).
- [ ] **[Tarefa 4.2]** Portas `INs3SimulationRunner`, `IResultsRepository` e `IExperimentOrchestrator` definidas em `src/ports/` (`mypy --strict`).
- [ ] **[Tarefa 4.3]** `JsonSchemaContractValidator`, `YamlConfigLoader`, `SubprocessNs3Adapter` (`CT-002`) e `FileSystemResultsAdapter` (`CA-005`) operacionais em `src/adapters/driven/`.
- [ ] **[Tarefa 4.4]** `ExperimentOrchestrator` (memória $O(\text{max\_workers})$ com `ProcessPoolExecutor`) e CLI (`validate-campaign`, `run-scenario`, `run-campaign`) operacionais em `src/adapters/driving/`.
- [ ] **[Tarefa 4.5]** `./scripts/qa.sh` e auditoria `agy -p` aprovados; código versionado no Git com referências SDD (`RNF-006`).

## 8. Transição para a Sprint 5 (22/12/2026 a 28/12/2026)

Encerrado o épico **EP-04**, a **Sprint 5** iniciará o épico **EP-05 (Campanhas de Simulação e Controle Estocástico)** empregando `run-campaign --only-degenerate` 
para validar `D-SF12`, `D-SINGLE` (**CA-003**: $\mathrm{PDR} \ge 0{,}99$ e atraso igual ao *Time-on-Air* analítico) e `D-NEAR`, 
calibrar a convergência do `ADR` ([ADR-003](../adr/003-mitigacao-riscos-simulacao-lorawan.md)), aferir o tempo de CPU por execução (**RNF-002**) e implementar em `src/core/services/` 
o filtro de descarte de *warm-up* (`timestamp_s >= warmup_seconds`, **CA-006**).
