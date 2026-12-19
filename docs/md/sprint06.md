# Sprint 6 (29/12/2026 a 04/01/2027) — Execução Integral da Matriz Experimental (1350 Simulações) e Auditoria da Base Bruta com Suporte da Antigravity CLI

- **Período:** 29/12/2026 a 04/01/2027

- **Épico:** `EP-05` (Campanhas de Simulação e Controle Estocástico — encerramento do épico)

- **Status:** Concluída

- **Fontes Normativas:** [plan.md](plan.md), [backlog.md](backlog.md), [sdd-lorawan.md](sdd-lorawan.md), [estrutura_pasta.md](estrutura_pasta.md), [termos-tecnicos-lorawan.md](termos-tecnicos-lorawan.md), [verbos.md](verbos.md), [nota.md](nota.md), [ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md), [ADR-002](../adr/002-desenho-experimental.md), [ADR-003](../adr/003-mitigacao-riscos-simulacao-lorawan.md), [ADR-004](../adr/004-ambiente-build-cmake-e-ponte-scratch.md)

- **Insumos Consolidados:** [sprint01.md](sprint01.md) (`ns-3.48` + `lorawan` 0.3.7), [sprint02.md](sprint02.md) (SDD v1.0, contratos JSON Schema `CT-001..003` e tag `v0.2-proposta-parcial`), [sprint03.md](sprint03.md) (binário otimizado `ns3.48-lorawan-eval-scenario-optimized`), [sprint04.md](sprint04.md) (plataforma Python hexagonal com despacho LPT e proteção `CA-005`) e [sprint05.md](sprint05.md) (calibração do *Adaptive Data Rate* `adrHistoryRange = 4`, janela estacionária `3000/6600 s` com $T_{\text{eff}} = 3600\text{ s}$, aprovação de `D-SINGLE`/`CA-003`, `D-NEAR`, `D-SF12` e aferição empírica `RNF-002` indicando `--workers 9` como configuração ótima no host `i7-1355U`)

A Sprint 6 encerra o épico **EP-05**, materializando a coleta experimental completa prevista no [ADR-002](../adr/002-desenho-experimental.md) e especificada em [configs/campaigns/main_factorial.yaml](../../configs/campaigns/main_factorial.yaml). Concluídas a implementação do motor C++ (Sprint 3), a orquestração hexagonal em Python (Sprint 4) e a calibração científica e computacional (Sprint 5), executa-se integralmente a matriz composta por **45 pontos experimentais** × **30 replicações estocásticas independentes** (`RngSeed = 1`, `RngRun = 1..30`), totalizando **1350 execuções** persistidas sob `data/raw/main_factorial/`.

Considerando-se o custo computacional aferido na Sprint 5 no host **Intel Core i7-1355U** (`2 P-cores` SMT + `8 E-cores` = 10 núcleos físicos / 12 *threads* lógicas, [nota.md](nota.md)) — projetado em **~8,70 h (~522,3 min)** de tempo de parede sob despacho **LPT** (*Longest Processing Time first*) com `--workers 9` e **~4,71 GiB (~4825,2 MiB; ~5,06 GB)** em disco —, estabelece-se um protocolo operacional em cinco etapas que assegura:

1. **Resiliência de longa duração sem violar `CA-005`:** extensão controlada do orquestrador e da CLI para suportar retomada explícita validada contra o `ScenarioSpec` esperado (`--resume`), trava preventiva de árvore Git limpa (`--require-clean-git`), filtragem opcional por bloco (`--block`), telemetria `[START]`/`[PROGRESS]` com ETA da sessão ativa e auditoria paralela em memória $O(\text{max\_workers})$ (`audit-campaign`), mantendo `src/core/` e `src/ports/` livres de E/S (**RNF-007**).

2. **Proveniência científica imaculada (`CT-002`):** execução sobre repositório Git limpo (`git_dirty = false` e `git_commit` único em todas as 1350 execuções) com controle térmico e inibição de suspensão no Ubuntu Linux.

3. **Execução completa da campanha (`RF-003`, `RF-005`, `RF-008`, `RNF-002`):** geração íntegra dos 900 cenários do fatorial principal (`factors`), 150 cenários do bloco `E-DC` ($H_3$ / QP-03) e 300 cenários do bloco `E-R` ($R = 6000\text{ m}$).

4. **Auditoria integral e determinismo criptográfico (`CA-002`, `CA-004`, `CA-005`, `CA-006`):** validação de 100% dos 5400 arquivos persistidos (`1350 × 4`), inventário SHA-256 no manifesto `data/processed/sprint06_campaign_manifest.json`, reexecução amostral estratificada byte a byte de `packets.csv` e `nodes.csv`, e cópia de segurança local preservando os caminhos canônicos fora do Git.

5. **Garantia de qualidade e rastreabilidade (`RNF-003`, `RNF-006`):** ampliação da suíte `pytest`, aprovação integral de [scripts/qa.sh](../../scripts/qa.sh), auditoria *headless* via `agy -p` e versionamento das extensões e documentação.

> **Delimitação de escopo frente à Sprint 7:** na Sprint 6 coletam-se, consolidam-se e auditam-se os dados brutos de todas as 1350 execuções (`EP-05`). A implementação de `MetricsCalculator` (PDR agregado, *goodput*, atraso fim a fim, energia por pacote entregue, taxa de colisão, taxa de bloqueio por *duty cycle* e *Jain's Fairness Index* estratificado por distância) e de `StatisticalEngine` (IC 95% *t*-Student **CA-007** e testes *t* pareados de $H_2$ e $H_3$) permanece estritamente alocada à **Sprint 7** (`EP-06`, [backlog.md](backlog.md)).

## 1. Visão Geral, Rastreabilidade e Pré-Verificação

### 1.1 Matriz de Tarefas e Rastreabilidade SDD

| Tarefa | Escopo Técnico | Requisitos e Domínio | Contratos e Critérios |
| :--- | :--- | :--- | :--- |
| **[EP-05] - Tarefa 6.1** | Planejamento `/plan` na `agy` e extensões operacionais de resiliência: `--resume` (compatível com `CA-005`), `--require-clean-git`, `--block`, progresso/ETA, serviço puro `CampaignCompletenessChecker` (`src/core/services/`) e subcomando CLI `audit-campaign --workers` | `RF-005`, `RF-008`, `RNF-002`, `RNF-003`, `RNF-007`, `DOM-01`, `DOM-04` | `CT-001..003`, `CA-001`, `CA-004`, `CA-005`, `CA-006` |
| **[EP-05] - Tarefa 6.2** | Pré-voo de proveniência (`git_dirty = false`), verificação de disco/energia/binário `ns-3.48`, ensaio piloto ponta a ponta (`--resume` + `CA-005` + `audit-campaign`) em `/tmp/s6_pilot` e congelamento do commit da campanha | `RF-003`, `RNF-001`, `RNF-005`, `RNF-006` | `CT-002` (`git_dirty == false`), `CA-004..006` |
| **[EP-05] - Tarefa 6.3** | Execução integral da campanha [main_factorial.yaml](../../configs/campaigns/main_factorial.yaml) em `data/raw/main_factorial/`: `factors` (`900`), `E-DC` (`150`) e `E-R` (`300`) = **1350 execuções** (`RngSeed = 1`, `RngRun = 1..30`) sob despacho LPT e `--workers 9` em `tmux` | `RF-001..008`, `RNF-001`, `RNF-002`, `ADR-002`, `ADR-003` | `CT-001..003`, `CA-004`, `CA-005`, `CA-006` |
| **[EP-05] - Tarefa 6.4** | Auditoria paralela integral (`audit-campaign`) dos 1350 diretórios (`5400` arquivos), geração do manifesto `data/processed/sprint06_campaign_manifest.json`, verificação amostral SHA-256 (`CA-002`) e backup local comprimido da base bruta + log | `RF-003..005`, `RNF-001`, `RNF-006` | `CT-001..003`, `CA-002`, `CA-004`, `CA-006`, zero `.tmp_*` |
| **[EP-05] - Tarefa 6.5** | Suíte `pytest` da Sprint 6, pipeline `./scripts/qa.sh`, auditoria *headless* `agy -p`, encerramento de `tmux`/limpeza de `/tmp/s6_*`, atualização de documentação e commit Git final | `RNF-003`, `RNF-006`, `RNF-007` | Cobertura >= 85% (piso `RNF-003` >= 80%), `git status` sem dados brutos |

### 1.2 Composição Quantitativa da Matriz Experimental ([ADR-002](../adr/002-desenho-experimental.md))

Parâmetros fixos calibrados e homologados na Sprint 5 ([ADR-003](../adr/003-mitigacao-riscos-simulacao-lorawan.md)): `duration_seconds = 6600`, `warmup_seconds = 3000` ($T_{\text{eff}} = 3600\text{ s}$ estacionários), `adrHistoryRange = 4`, `n_gateways = 1`, banda `EU868` com `n_channels = 3` (`868,1`, `868,3` e `868,5 MHz`; largura de banda `125 kHz`), `payload_bytes = 20` ($\mathrm{PL} = 29\text{ B}$ efetivos no módulo `lorawan` 0.3.7), `realistic_channel = false`, `rng_seed = 1` e `rng_run = 1..30`.

| Bloco Experimental | Dimensões Variadas | Pontos | Replicações | Total de Execuções | Padrão de `scenario_id` (`CampaignExpander`) | Questões / Hipóteses |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| **`factors`** (Fatorial Principal) | $N \in \{100, 250, 500, 1000, 2000\}$ × `SF` $\in \{\text{RANDOM}, \text{DISTANCE}, \text{ADR}\}$ × $T_{\text{app}} \in \{60, 600\}\text{ s}$ ($R = 2000\text{ m}$, DC 1% ativo) | 30 | 30 | **900** | `fact_n{N}_{sf}_p{60\|600}_r{01..30}` | QP-01, QP-02, QP-04, $H_1$, $H_2$ |
| **`E-DC`** (*Duty Cycle* Desabilitado) | $N \in \{100, 250, 500, 1000, 2000\}$, `ADR`, $T_{\text{app}} = 60\text{ s}$, `duty_cycle_enabled = false`, $R = 2000\text{ m}$ | 5 | 30 | **150** | `edc_n{N}_adr_p60_nodc_r{01..30}` | QP-03, $H_3$ |
| **`E-R`** (Sensibilidade ao Raio) | $N \in \{100, 250, 500, 1000, 2000\}$ × `SF` $\in \{\text{DISTANCE}, \text{ADR}\}$, $T_{\text{app}} = 600\text{ s}$, `duty_cycle_enabled = true`, $R = 6000\text{ m}$ | 10 | 30 | **300** | `er_rad6000_n{N}_{distance\|adr}_p600_r{01..30}` | Sensibilidade espacial / alcance CSS |
| **Total da Campanha** | **Matriz completa `main_factorial`** | **45** | **30** | **1350** | **1350 diretórios × 4 arquivos = 5400 arquivos** | **Base integral para Sprint 7 (`EP-06`)** |

### 1.3 Fluxo Operacional de Execução Resiliente e Auditoria em Escala

```mermaid
flowchart LR
    YAML["main_factorial.yaml (45 pontos x 30 runs)"] --> EXP["CampaignExpander (1350 CT-001: 900 + 150 + 300)"]
    EXP --> LPT["build_lpt_dispatch_indices (LPT global: N=2000, p=60s)"]
    LPT --> ORCH["ExperimentOrchestrator (--workers 9, O(max_workers) RAM, --resume)"]
    ORCH --> NS3["ns3.48-lorawan-eval-scenario-optimized (HR=4, 3000/6600s)"]
    NS3 --> FS["FileSystemResultsAdapter (escrita atômica CA-005 em data/raw/)"]
    FS --> AUD["audit-campaign (--workers 9, CT-001..003, CA-004, CA-006)"]
    AUD --> MAN["CampaignCompletenessChecker (sprint06_campaign_manifest.json)"]
    FS --> BKP["Backup local tar.zst/tar.gz + SHA-256 (fora do Git)"]
```

### 1.4 Pré-Verificação Inicial no Terminal Linux Ubuntu (*Pre-flight Check*)

Com o ambiente virtual `.venv` (Python >= 3.14 gerenciado via `uv`) ativado na raiz do repositório, verifica-se a integridade da base herdada das Sprints 1 a 5 antes de iniciar a Tarefa 6.1:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate
python --version
uv sync

# 1. Confirma o executável C++ otimizado do ns-3.48 + lorawan 0.3.7 (ADR-001/ADR-004)
if [[ ! -x sim-ns3/ns-3.48/build/scratch/ns3.48-lorawan-eval-scenario-optimized ]]; then
  ./sim-ns3/scripts/provision.sh
  (cd sim-ns3/ns-3.48 && \
    ./ns3 configure --build-profile=optimized --enable-modules=lorawan --enable-tests --enable-examples \
      -- -DNS3_CCACHE=OFF -DNS3_WARNINGS=ON -DNS3_WARNINGS_AS_ERRORS=ON && \
    ./ns3 build lorawan-eval-scenario -j "$(nproc)")
fi

# 2. Valida expansão dos 1350 cenários CT-001 e integridade da suíte herdada
python -m src.adapters.driving.cli validate-campaign \
  --campaign configs/campaigns/main_factorial.yaml
./scripts/qa.sh

# 3. Verifica espaço disponível em disco (mínimo recomendado >= 15 GiB livres) e limpeza de data/raw/
df -h .
ls -la data/raw/
```

## 2. [EP-05] - Tarefa 6.1: Planejamento `/plan` na `agy` e Extensões Operacionais de Resiliência e Auditoria Paralela

Na análise do código herdado das Sprints 4–5 ([orchestrator.py](../../src/adapters/driving/orchestrator.py), [cli.py](../../src/adapters/driving/cli.py), [filesystem_results_adapter.py](../../src/adapters/driven/filesystem_results_adapter.py) e [results_repository.py](../../src/ports/driven/results_repository.py)), identificam-se quatro lacunas operacionais relevantes para uma campanha contínua de **~8,70 horas** e **~4,71 GiB (~4825,2 MiB)**:

1. **Ausência de retomada segura (`--resume`) e de trava preventiva de proveniência (`--require-clean-git`):** atualmente, `run_campaign` interrompe o lote inteiro via `ResultAlreadyExistsError` se qualquer diretório já existir e grava `git_dirty` sem alerta prévio. Embora o bloqueio *fail-fast* deva permanecer como **padrão** (**CA-005**), uma interrupção após centenas de execuções exige um modo explícito `--resume` que **pule apenas diretórios íntegros cujo `scenario_sha256` coincida exatamente com o `ScenarioSpec` esperado, sem jamais sobrescrevê-los**, aliado a `--require-clean-git` para impedir disparos acidentais com `git_dirty = true`.

2. **Ausência de telemetria `[START]`/`[PROGRESS]` e ETA em tempo real:** durante ~8,70 h, a CLI só imprime `[DONE]` ao término do lote completo, dificultando o acompanhamento de vazão efetiva, temperatura e tempo restante.

3. **Ausência de filtro opcional por bloco (`--block`):** embora o despacho LPT global de todos os 1350 cenários minimize a cauda de *stragglers*, oferecer `--block {factors,E-DC,E-R}` em `run-campaign` e `audit-campaign` provê flexibilidade operacional para janelas segmentadas com *checkpoints* intermediários auditáveis.

4. **Auditoria sequencial sem verificação formal de completude nem contenção de RAM:** o subcomando `audit-calibration` valida sequencialmente apenas os subdiretórios presentes, sem confrontar a matriz esperada do YAML (`900 + 150 + 300 = 1350`), `len(nodes) == n_devices`, ausência de `.tmp_*`, homogeneidade de `git_commit`/`git_dirty` ou paralelismo em memória $O(\text{max\_workers})$ sobre ~4,71 GiB de CSVs.

### Passo 1: Sessão Interativa `agy` e Plano Arquitetural (`/plan`)

Inicia-se a **Antigravity CLI** na raiz do repositório em modo de planejamento:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
agy
```

Envia-se o prompt `/plan` para produzir um plano revisável em `/artifact` estritamente aderente a **RNF-007** (zero E/S e zero `json`/`pathlib`/`os` em `src/core/` e `src/ports/`), `mypy --strict` e **CA-005**:

> `/plan Leia docs/md/sdd-lorawan.md, docs/md/nota.md, docs/md/sprint05.md, docs/adr/002-desenho-experimental.md, docs/adr/003-mitigacao-riscos-simulacao-lorawan.md, 
configs/campaigns/main_factorial.yaml, src/core/domain/exceptions.py, src/ports/driven/results_repository.py, src/ports/driving/experiment_orchestrator.py, 
src/adapters/driven/filesystem_results_adapter.py, src/adapters/driving/orchestrator.py, src/adapters/driving/cli.py, src/core/services/calibration_auditor.py 
e tests/unit/test_rnf007_core_isolation.py. Gere um plano em /artifact com assinaturas estritas (Python 3.14, mypy --strict, RNF-007) 
para as extensões operacionais da Sprint 6: (1) exceção CampaignAuditError(ScenarioValidationError) em src/core/domain/exceptions.py; 
(2) load_metadata(campaign_id, scenario_id, *, expected_scenario: ScenarioSpec | None = None) -> RunMetadata em IResultsRepository 
e FileSystemResultsAdapter (validando CT-001/CT-002, campaign_id, scenario_id, exit_code == 0, igualdade de scenario_sha256 com o scenario.json 
persistido e com expected_scenario quando fornecido, e existência não vazia st_size > 0 de packets.csv e nodes.csv); (3) parâmetros keyword-only *, 
skip_existing: bool = False, on_progress: Callable[[int, int, RunMetadata], None] | None = None em IExperimentOrchestrator.run_campaign e 
ExperimentOrchestrator.run_campaign (mantendo fail-fast CA-005 quando skip_existing=False e jamais sobrescrevendo diretórios existentes 
quando skip_existing=True); (4) flags --resume, --require-clean-git e --block (repetível) no subcomando run-campaign de cli.py com cabeçalho [START] 
e progresso [PROGRESS]/ETA da sessão ativa com flush=True; (5) DTOs puros AuditedRunDigest, BlockAuditStats, CampaignAuditSummary (calculando earliest_started_at, 
latest_finished_at e campaign_wall_clock_s via datetime.fromisoformat, com .to_dict()) e serviço puro CampaignCompletenessChecker em src/core/services/campaign_auditor.py (zero E/S, RNF-007); 
e (6) subcomando audit-campaign --campaign <yaml> --campaign-dir <dir> [--block <id>] [--workers N] [--allow-dirty] [--manifest-out <json>] em cli.py verificando zero .tmp_*/arquivos avulsos, 
conjunto exato de 4 arquivos por cenário e escopo seletivo de --block, com workers paralelos retornando apenas AuditedRunDigest leve (O(max_workers) RAM, CT-001..003, CA-004, CA-006, 
hashes SHA-256 de packets.csv/nodes.csv e proveniência homogênea).`

Revisa-se o plano gerado via `/artifact`, confirmando:

- **Zero quebra de retrocompatibilidade:** todas as chamadas posicionais ou nomeadas existentes a `run_campaign(scenarios, campaign_id, max_workers)` continuam com `skip_existing=False` 
(*fail-fast* **CA-005**);

- **Isolamento estrito de camadas (`RNF-007`):** `src/core/` e `src/ports/` não importam nenhum módulo proibido em [test_rnf007_core_isolation.py](../../tests/unit/test_rnf007_core_isolation.py) 
(incluindo `os`, `sys`, `pathlib`, `json`, `csv`, `io` e `subprocess`);

- **Memória limitada $O(\text{max\_workers})$ também na auditoria:** cada *worker* de `audit-campaign` valida `SimulationRun` completo localmente e devolve via IPC 
apenas um `AuditedRunDigest` (~250 B), evitando acumular milhões de `PacketRecord` no processo coordenador;

- **Imutabilidade `CA-005`:** mesmo com `--resume`, `FileSystemResultsAdapter.save_execution` nunca remove nem sobrescreve um diretório existente.

### Passo 2: Especificação das Extensões de Domínio, Portas e Adaptadores

1. **`src/core/domain/exceptions.py` e `src/core/services/campaign_auditor.py` (`RNF-007` — Domínio Puro):**

   - `CampaignAuditError(ScenarioValidationError)`: exceção semântica para violações de completude fatorial, divergência entre `scenario.json` persistido e `ScenarioSpec` esperado da campanha ou heterogeneidade de proveniência `CT-002`.

   - `AuditedRunDigest` (`@dataclass(frozen=True, slots=True)`): resumo por execução contendo `scenario: ScenarioSpec`, `metadata: RunMetadata`, `node_count: int`, `disk_bytes: int`, `packets_sha256: str` e `nodes_sha256: str`.

   - `BlockAuditStats` e `CampaignAuditSummary` (`@dataclass(frozen=True, slots=True)` com `.to_dict()`): consolidam `campaign_id`, `expected_runs`, `found_runs`, `block_counts`, estatísticas por bloco (`runs`, `sum_wall_clock_s`, `mean_wall_clock_s`, `max_wall_clock_s`, `disk_bytes`), `missing_scenario_ids: tuple[str, ...]`, `unexpected_scenario_ids: tuple[str, ...]`, `unique_git_commits: tuple[str, ...]`, `dirty_runs_count: int`, `failed_exit_codes_count: int`, `earliest_started_at: str`, `latest_finished_at: str`, `campaign_wall_clock_s: float` (ordenados e subtraídos via `datetime.fromisoformat`, evitando distorções lexicográficas entre sufixos RFC-3339 com e sem microssegundos), `sum_wall_clock_s: float`, `mean_wall_clock_s: float`, `max_wall_clock_s: float` e `total_disk_bytes: int`.

   - `CampaignCompletenessChecker.verify(campaign_id, expected_by_block, digests, *, allow_dirty=False) -> CampaignAuditSummary`: confronta o mapa esperado `{block_id: tuple[ScenarioSpec, ...]}` aos `AuditedRunDigest` auditados, lançando `CampaignAuditError` se houver qualquer:

     - `scenario_id` ausente, duplicado ou excedente (`found_runs != expected_runs`);

     - divergência entre `digest.scenario` (lido de `scenario.json`) e o `ScenarioSpec` esperado do YAML (garantindo `warmup_seconds == 3000`, `duration_seconds == 6600`, topologia, tráfego e `stochastic` exatos);

     - `digest.node_count != expected_spec.topology.n_devices`;

     - `metadata.campaign_id != campaign_id`, `ns3_version != "3.48"`, `lorawan_version != "0.3.7"` ([ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md)), `exit_code != 0` ou `rng_seed`/`rng_run` divergentes do `ScenarioSpec`;

     - mais de um `git_commit` distinto no lote auditado;

     - `git_dirty == True` (salvo quando `allow_dirty=True` for solicitado explicitamente em ensaios exploratórios).

2. **`IResultsRepository.load_metadata` e `FileSystemResultsAdapter.load_metadata`:**

   - Assinatura: `load_metadata(self, campaign_id: str, scenario_id: str, *, expected_scenario: ScenarioSpec | None = None) -> RunMetadata`;

   - Valida `scenario.json` (`CT-001`) e `metadata.json` (`CT-002`), confirma `metadata.campaign_id == campaign_id`, `metadata.scenario_id == scenario_id`, `metadata.exit_code == 0`, igualdade entre `metadata.scenario_sha256` e `compute_scenario_sha256(persisted_scenario)` (e também `compute_scenario_sha256(expected_scenario)` quando informado), e verifica que `packets.csv` e `nodes.csv` são arquivos regulares com `st_size > 0` — executando em fração de milissegundo sem carregar gigabytes de CSV em memória;

   - Se o diretório já existir com metadados corrompidos, CSV ausente/vazio ou `scenario_sha256` incompatível com a campanha atual, falha imediatamente com `ScenarioValidationError` (impedindo mascaramento silencioso de dados danificados ou obsoletos).

3. **`ExperimentOrchestrator.run_campaign(..., *, skip_existing=False, on_progress=None)`:**

   - Quando `skip_existing=False` (padrão): mantém exatamente o comportamento **CA-005** (*fail-fast* com `ResultAlreadyExistsError`).

   - Quando `skip_existing=True`: particiona os cenários em já persistidos (validados via `load_metadata(..., expected_scenario=spec)`) e pendentes; despacha **apenas os pendentes** sob ordenação **LPT** (`build_lpt_dispatch_indices`) com janela deslizante de memória $O(\text{max\_workers})$, remontando ao final a tupla `tuple[RunMetadata, ...]` na ordem determinística de entrada (se `pending == 0`, retorna imediatamente os metadados validados sem instanciar *pool*).

   - Invoca `on_progress(completed_count, total_count, metadata)` ao concluir cada execução pendente (`completed_count = existing_count + session_done`), permitindo à CLI estimar o `eta` estritamente pela vazão da sessão ativa (`eta_s = (elapsed_s / session_done) * (total_count - completed_count)`; sob despacho LPT, o ETA inicial constitui um limitante superior conservador que decresce conforme cenários mais leves entram no *pool*):

     ```text
     [START] campaign_id=main_factorial total=1350 existing=0 pending=1350 workers=9 git_commit=<40-hex> git_dirty=False
     [PROGRESS] 42/1350 (3.1%) scenario_id=fact_n2000_adr_p60_r12 wall_clock_s=172.4s elapsed=00:14:22 eta=07:28:10
     ```

4. **Subcomandos da CLI ([cli.py](../../src/adapters/driving/cli.py)):**

   - `run-campaign`: acrescido de `--resume` (`action="store_true"`), `--require-clean-git` (`action="store_true"`, aborta com `ScenarioValidationError` antes de iniciar o lote caso `git_dirty == True`) e `--block` (`action="append"`, incompatível com `--only-degenerate`, validado contra as chaves de `CampaignExpander.expand_by_block`: `factors`, `E-DC`, `E-R`, preservando a ordem determinística do YAML sem duplicatas).

   - `audit-campaign`:

     - `--campaign configs/campaigns/main_factorial.yaml` (obrigatório: define o conjunto exato esperado de `ScenarioSpec` por bloco);

     - `--campaign-dir data/raw/main_factorial` (obrigatório: rejeita imediatamente qualquer subdiretório temporário órfão `.tmp_*`, arquivo avulso na raiz da campanha ou diretório `<scenario_id>/` cujo conteúdo difira do conjunto exato `{"scenario.json", "metadata.json", "packets.csv", "nodes.csv"}`);

     - `--block` (`action="append"`, opcional: quando omitido, audita todos os subdiretórios presentes contra os `1350` cenários da matriz completa; quando informado, confirma que quaisquer outros diretórios já presentes em `--campaign-dir` pertencem a blocos válidos do YAML — sem diretórios estranhos — e audita 100% dos cenários esperados apenas dos blocos selecionados, viabilizando *checkpoints* intermediários isolados ou cumulativos);

     - `--workers` (padrão `1`; `0` = núcleos físicos via `recommend_parallel_workers()`; recomendado `--workers 9` no `i7-1355U`);

     - `--allow-dirty` (opcional, padrão `False`: exige `git_dirty == False` na homologação da campanha oficial);

     - `--manifest-out data/processed/sprint06_campaign_manifest.json` (opcional: grava relatório JSON consolidado a partir de `CampaignAuditSummary.to_dict()` acrescido da chave `"runs"`, contendo o inventário ordenado por `scenario_id` com `block`, `scenario_sha256`, `packets_sha256`, `nodes_sha256`, `wall_clock_s` e `disk_bytes`).

### Passo 3: Implementação via `agy` e Verificação Estática Imediata

Envia-se na sessão `agy` o comando de implementação após aprovação do artefato `/plan`:

> `Implemente o plano aprovado em src/core/domain/exceptions.py, src/core/domain/__init__.py, src/core/services/campaign_auditor.py, src/core/services/__init__.py, src/core/__init__.py, 
src/ports/driven/results_repository.py, src/ports/driving/experiment_orchestrator.py, src/adapters/driven/filesystem_results_adapter.py, src/adapters/driving/orchestrator.py 
e src/adapters/driving/cli.py. Atualize os repositórios fake em tests/unit/test_orchestrator_and_cli.py e tests/unit/test_parallel_scheduling.py para implementar load_metadata 
e adicione testes unitários completos em tests/unit/test_campaign_resume_and_audit.py. Garanta RNF-007 (zero imports proibidos em src/core/ e src/ports/), mypy --strict, ruff e aprovação integral de ./scripts/qa.sh com cobertura >= 85%.`

Valida-se imediatamente no terminal Ubuntu:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate
./scripts/qa.sh
python -m src.adapters.driving.cli run-campaign --help
python -m src.adapters.driving.cli audit-campaign --help
```

## 3. [EP-05] - Tarefa 6.2: Pré-Voo de Proveniência (`git_dirty = false`), Ambiente Térmico e Piloto Ponta a Ponta

Para que todos os 1350 arquivos `metadata.json` (`CT-002`) da campanha oficial registrem um único `git_commit` reprodutível e **`"git_dirty": false`**, realiza-se o commit de 
todas as alterações pendentes **antes** do disparo da campanha em `data/raw/main_factorial/`.

### Passo 1: Commit Prévio e Asserção Programática de Árvore Git Limpa

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate

# Confirma QA verde antes do congelamento do código que gerará os 1350 runs
./scripts/qa.sh

# Inspeciona toda a árvore de trabalho (incluindo docs modificados ou arquivos não rastreados)
git status -s
git add src/ tests/ docs/md/
git commit -m "feat(campaign): adiciona --resume CA-005, --require-clean-git, --block e audit-campaign paralelo (EP-05 Sprint 6, RF-005, RF-008, RNF-002..003, RNF-006..007, CA-004..006)"

# Asserção obrigatória: falha se restar qualquer arquivo modificado ou não rastreado (garante git_dirty=false)
test -z "$(git status --porcelain)" && echo "[PASS] Repositório limpo: $(git rev-parse HEAD)"
```

### Passo 2: Verificação Operacional do Host Linux Ubuntu (`i7-1355U`)

Confirma-se a disponibilidade de recursos físicos, alimentação AC contínua e ferramentas de persistência de terminal (`tmux`):

```bash
# 1. Espaço livre em disco (~4,71 GiB para dados brutos + ~1,2 GiB para backup comprimido)
df -h /home/bira/github/projetos/lorawan-ns3-perf-eval /tmp

# 2. Topologia de CPU e memória livre (referência: 10 núcleos físicos 2P+8E, 12 threads, nota.md)
lscpu | grep -E "Nome do modelo|Model name|CPU\(s\)|Núcleo|Core"
free -h

# 3. Perfil de energia e alimentação AC (evitar throttling artificial em modo economia de bateria)
if command -v powerprofilesctl >/dev/null 2>&1; then
  powerprofilesctl get
fi
cat /sys/class/power_supply/AC*/online 2>/dev/null || echo "Verificar fonte AC conectada"

# 4. Confirma disponibilidade do tmux e systemd-inhibit para execução de ~8,7 h sem interrupção
command -v tmux systemd-inhibit sha256sum
```

### Passo 3: Ensaio Piloto Ponta a Ponta (`--resume` + `CA-005` + `--require-clean-git` + `audit-campaign`) em `/tmp/s6_pilot`

Antes de iniciar as ~8,70 horas de simulação, exercita-se o ciclo completo (incluindo os três blocos `factors`, `E-DC` e `E-R`, *checkpoint* parcial `--block`, 
bloqueio **CA-005**, retomada `--resume` e auditoria paralela `audit-campaign` com geração de manifesto) sobre uma minimatriz temporária de `10` execuções 
reais em `/tmp/s6_pilot` (~5 segundos no `i7-1355U`, mantendo a árvore Git e `data/raw/` estritamente intocados):

```bash
rm -rf /tmp/s6_pilot /tmp/s6_pilot_campaign.yaml /tmp/s6_pilot_manifest.json

cat <<'YAML' > /tmp/s6_pilot_campaign.yaml
campaign_id: main_factorial
contract_version: "1.0"
base_scenario:
  duration_seconds: 6600
  warmup_seconds: 3000
  topology: {radius_m: 2000, n_gateways: 1}
  lora_settings: {region: EU868, n_channels: 3, duty_cycle_enabled: true, realistic_channel: false}
  traffic: {payload_bytes: 20}
stochastic:
  rng_seed: 1
  rng_runs: {first: 1, last: 2}
factors:
  - {name: n_devices,   path: topology.n_devices,        levels: [100]}
  - {name: sf_strategy, path: lora_settings.sf_strategy, levels: [DISTANCE, ADR]}
  - {name: app_period_s, path: traffic.app_period_s,     levels: [600]}
complementary:
  - id: E-DC
    overrides: {lora_settings.sf_strategy: ADR, traffic.app_period_s: 60, lora_settings.duty_cycle_enabled: false}
    vary: [n_devices]
  - id: E-R
    overrides: {topology.radius_m: 6000, traffic.app_period_s: 600}
    vary: [n_devices]
    levels: {sf_strategy: [DISTANCE, ADR]}
YAML

# 1. Executa os 6 primeiros cenários (4 factors + 2 E-DC; E-R ainda pendente) exigindo Git limpo
python -m src.adapters.driving.cli run-campaign \
  --campaign /tmp/s6_pilot_campaign.yaml \
  --limit 6 \
  --workers 9 \
  --require-clean-git \
  --output-root /tmp/s6_pilot

# 2. Valida checkpoint parcial por bloco (--block E-DC completo mesmo com factors presente e E-R ausente)
python -m src.adapters.driving.cli audit-campaign \
  --campaign /tmp/s6_pilot_campaign.yaml \
  --campaign-dir /tmp/s6_pilot/main_factorial \
  --block E-DC \
  --workers 2

# 3. Confirma CA-005: nova invocação SEM --resume sobre destino existente deve falhar (exit code != 0)
if python -m src.adapters.driving.cli run-campaign \
  --campaign /tmp/s6_pilot_campaign.yaml \
  --workers 9 \
  --output-root /tmp/s6_pilot; then
  echo "[FAIL] CA-005 deveria ter bloqueado sobrescrita" >&2
  exit 1
else
  echo "[PASS] CA-005 bloqueou sobrescrita sem --resume"
fi

# 4. Confirma retomada segura COM --resume: preserva os 6 existentes e executa apenas os 4 restantes (E-R)
python -m src.adapters.driving.cli run-campaign \
  --campaign /tmp/s6_pilot_campaign.yaml \
  --workers 9 \
  --resume \
  --require-clean-git \
  --output-root /tmp/s6_pilot

# 5. Homologa audit-campaign integral e geração de manifesto sobre os 10 cenários (factors=4, E-DC=2, E-R=4)
python -m src.adapters.driving.cli audit-campaign \
  --campaign /tmp/s6_pilot_campaign.yaml \
  --campaign-dir /tmp/s6_pilot/main_factorial \
  --workers 9 \
  --manifest-out /tmp/s6_pilot_manifest.json

rm -rf /tmp/s6_pilot /tmp/s6_pilot_campaign.yaml /tmp/s6_pilot_manifest.json
```

## 4. [EP-05] - Tarefa 6.3: Execução Integral da Matriz Experimental (`1350` Simulações em `data/raw/main_factorial/`)

Conforme calibrado na Sprint 5 ([sprint05.md](sprint05.md), [nota.md](nota.md)), executa-se a campanha completa em **lote único LPT** com **`--workers 9`** 
sobre todos os **1350 cenários** (`factors` + `E-DC` + `E-R`). O despacho LPT global aloca os cenários mais custosos ($N = 2000, T_{\text{app}} = 60\text{ s}$) logo no início da fila, 
evitando três caudas separadas de *stragglers* nos E-cores e mantendo o consumo de RAM em $O(\text{max\_workers})$ ($\approx 150\text{–}300\text{ MiB}$).

### Passo 1: Disparo Oficial em Sessão `tmux` com Inibição de Suspensão

Confirma-se primeiro que `data/raw/` contém apenas `.gitkeep` e que a árvore Git permanece limpa, iniciando em seguida a sessão persistente `tmux`:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
ls -la data/raw/
test -z "$(git status --porcelain)"

# Cria a sessão tmux dedicada à campanha da Sprint 6
tmux new -s sprint06_campaign
```

Dentro da sessão `tmux`, executa-se a campanha oficial com `--require-clean-git`, gravando o log de progresso em `/tmp/sprint06_main_factorial.log` (fora da árvore Git e fora de `data/raw/`, 
preservando `git_dirty = false` e a estrutura estrita de `RF-005`):

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate

systemd-inhibit --what=idle:sleep --who="lorawan-sprint06" \
  --why="Execucao oficial de 1350 simulacoes ns-3 LoRaWAN (Sprint 6)" \
  python -u -m src.adapters.driving.cli run-campaign \
    --campaign configs/campaigns/main_factorial.yaml \
    --workers 9 \
    --require-clean-git \
    --output-root data/raw \
  2>&1 | tee /tmp/sprint06_main_factorial.log
```

Para desconectar da sessão `tmux` sem interromper a execução, pressiona-se `Ctrl+B` seguido de `D`. Para reconectar posteriormente:

```bash
tmux attach -t sprint06_campaign
```

### Passo 2: Monitoramento em Tempo Real e Protocolo de Retomada (`--resume`)

Em outro terminal Ubuntu, acompanha-se o andamento da campanha, a contagem de diretórios persistidos por bloco e as condições térmicas do processador:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval

# 1. Progresso em tempo real (linhas [START]/[PROGRESS] com ETA da sessão ativa)
tail -n 20 -f /tmp/sprint06_main_factorial.log

# 2. Contagem instantânea por bloco experimental em data/raw/main_factorial/
python - <<'PY'
from pathlib import Path

root = Path("data/raw/main_factorial")
if not root.is_dir():
    print("Diretorio ainda nao criado.")
else:
    dirs = [d.name for d in root.iterdir() if d.is_dir() and not d.name.startswith(".")]
    tmp_dirs = [d.name for d in root.iterdir() if d.is_dir() and d.name.startswith(".tmp_")]
    n_fact = sum(name.startswith("fact_") for name in dirs)
    n_edc = sum(name.startswith("edc_") for name in dirs)
    n_er = sum(name.startswith("er_") for name in dirs)
    print(f"factors={n_fact}/900 | E-DC={n_edc}/150 | E-R={n_er}/300 | total={len(dirs)}/1350 | tmp_ativos={len(tmp_dirs)}")
PY

# 3. Uso de CPU, disco acumulado e temperatura (opcional, se lm-sensors estiver instalado)
du -sh data/raw/main_factorial
ps -o pid,pcpu,pmem,etime,comm -C ns3.48-lorawan-eval-scenario-optimized | head -n 15
command -v sensors >/dev/null 2>&1 && sensors | grep -E "Package id|Core|temp"
```

- **Protocolo em caso de interrupção (queda de energia, pausa voluntária ou reinício):**

  1. Verifica-se via nome de processo do kernel (`ps -C`, imune a falso positivo de *wrappers* `bash -c` que afetaria `pgrep -f`) que nenhum binário `ns-3` continua em execução e removem-se 
  diretórios de *staging* órfãos (`.tmp_*` em `data/raw/main_factorial/` e `/tmp/ns3_*`), jamais alterando diretórios já promovidos `<scenario_id>/`:

     ```bash
     if ps -C ns3.48-lorawan-eval-scenario-optimized -o pid= >/dev/null; then
       echo "[ABORT] Processos ns-3 ainda ativos; aguarde ou encerre-os antes da limpeza." >&2
     else
       [[ -d data/raw/main_factorial ]] && \
         find data/raw/main_factorial -maxdepth 1 -type d -name '.tmp_*' -exec rm -rf {} +
       rm -rf /tmp/ns3_*
     fi
     ```
  2. Retoma-se a campanha de forma idempotente sob **CA-005** e no mesmo commit limpo (`--resume --require-clean-git`):

     ```bash
     cd ~/github/projetos/lorawan-ns3-perf-eval
     source .venv/bin/activate
     systemd-inhibit --what=idle:sleep --who="lorawan-sprint06" \
       --why="Retomada da campanha oficial de 1350 simulacoes (Sprint 6)" \
       python -u -m src.adapters.driving.cli run-campaign \
         --campaign configs/campaigns/main_factorial.yaml \
         --workers 9 \
         --resume \
         --require-clean-git \
         --output-root data/raw \
       2>&1 | tee -a /tmp/sprint06_main_factorial.log
     ```

- **Alternativa opcional por blocos com *checkpoints* intermediários auditados:** caso se deseje distribuir a execução em três janelas distintas (ex.: `E-DC` → `E-R` → `factors`), 
emprega-se a mesma pasta `data/raw/main_factorial/` com `--block`, `--resume` e auditoria parcial `audit-campaign --block`:

  ```bash
  python -u -m src.adapters.driving.cli run-campaign   --campaign configs/campaigns/main_factorial.yaml --block E-DC    --workers 9 --resume --require-clean-git --output-root data/raw
  python    -m src.adapters.driving.cli audit-campaign --campaign configs/campaigns/main_factorial.yaml --campaign-dir data/raw/main_factorial --block E-DC --workers 9

  python -u -m src.adapters.driving.cli run-campaign   --campaign configs/campaigns/main_factorial.yaml --block E-R     --workers 9 --resume --require-clean-git --output-root data/raw
  python    -m src.adapters.driving.cli audit-campaign --campaign configs/campaigns/main_factorial.yaml --campaign-dir data/raw/main_factorial --block E-DC --block E-R --workers 9

  python -u -m src.adapters.driving.cli run-campaign   --campaign configs/campaigns/main_factorial.yaml --block factors --workers 9 --resume --require-clean-git --output-root data/raw
  ```

- **Apoio opcional da Antigravity CLI (`agy`) durante a execução longa:**

  - Caso deseje checagens periódicas automáticas do progresso em uma sessão interativa da `agy`, pode-se utilizar o comando `/schedule` (ex.: verificar a cada 30 minutos a contagem em `data/raw/main_factorial/` e eventuais erros em `/tmp/sprint06_main_factorial.log`);

  - Caso surja qualquer falha de contrato ou de execução em um cenário específico, inspeciona-se a causa raiz de forma não destrutiva via `agy -p "Analise as últimas 80 linhas de /tmp/sprint06_main_factorial.log, identifique o scenario_id com falha e diagnostique a causa sem modificar data/raw/main_factorial/ nem sujar a árvore Git."`.

## 5. [EP-05] - Tarefa 6.4: Auditoria Integral, Consolidação da Base Bruta (`data/raw/main_factorial/`), Determinismo `CA-002` e Backup

Concluídas as 1350 execuções, realiza-se a homologação completa dos dados persistidos antes de liberar a base para o motor estatístico da Sprint 7.

### Passo 1: Auditoria Paralela Integral (`audit-campaign`) e Geração do Manifesto Consolidado

Executa-se o subcomando `audit-campaign` (sem `--block`, exigindo a matriz completa) sobre 100% dos diretórios em `data/raw/main_factorial/`, validando simultaneamente em memória $O(\text{max\_workers})$:

- **Completude estrutural e paramétrica:** exatamente `1350` diretórios (`900` `factors`, `150` `E-DC`, `300` `E-R`), `5400` arquivos (`scenario.json`, `metadata.json`, `packets.csv`, `nodes.csv`), igualdade exata entre cada `scenario.json` persistido e o `ScenarioSpec` esperado do YAML (`30` replicações `rng_run = 1..30` para cada um dos `45` pontos experimentais), `len(nodes) == n_devices` e **zero** diretórios órfãos `.tmp_*`;

- **Conformidade de contratos:** validação integral contra [ct-001-scenario.schema.json](../../configs/schemas/ct-001-scenario.schema.json), [ct-002-metadata.schema.json](../../configs/schemas/ct-002-metadata.schema.json) e [ct-003-metrics.schema.json](../../configs/schemas/ct-003-metrics.schema.json);

- **Proveniência uniforme (`CT-002`):** `campaign_id == "main_factorial"`, `ns3_version == "3.48"`, `lorawan_version == "0.3.7"`, `rng_seed == 1`, `exit_code == 0`, `git_commit` único e `git_dirty == false`;

- **Invariantes físicas, estatísticas e criptográficas:** conservação exata de pacotes (**CA-004**), janela estacionária calibrada `warmup_seconds == 3000` / `duration_seconds == 6600` (**CA-006**), `energy_j >= 0.0` finito em todos os nós, `scenario_sha256` consistente e registro dos hashes SHA-256 de `packets.csv` e `nodes.csv` das 1350 execuções no manifesto.

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate

# 1. Verifica ausência de diretórios temporários órfãos e contagem bruta de diretórios (1350) e arquivos (5400)
test -z "$(find data/raw/main_factorial -maxdepth 1 -type d -name '.tmp_*')"
find data/raw/main_factorial -maxdepth 1 -mindepth 1 -type d | wc -l
find data/raw/main_factorial -maxdepth 2 -type f | wc -l

# 2. Auditoria paralela integral (CT-001..003, CA-004, CA-006, completude e proveniência)
python -m src.adapters.driving.cli audit-campaign \
  --campaign configs/campaigns/main_factorial.yaml \
  --campaign-dir data/raw/main_factorial \
  --workers 9 \
  --manifest-out data/processed/sprint06_campaign_manifest.json

# 3. Inspeciona o cabeçalho consolidado gravado no manifesto (métricas globais e por bloco)
python -m json.tool data/processed/sprint06_campaign_manifest.json | head -n 55
```

### Passo 2: Verificação Amostral Estratificada de Reprodutibilidade (`CA-002` / `RNF-001`)

Para comprovar empiricamente que a execução paralela sob contenção híbrida (`2P+8E`, `--workers 9`) preservou determinismo estrito IEEE-754/`x86_64` frente à execução sequencial isolada, 
reexecutam-se sequencialmente 3 cenários representativos (um de cada bloco experimental) em `/tmp/s6_ca002_check`, conferindo igualdade criptográfica **SHA-256 byte a byte** 
de `packets.csv` e `nodes.csv` contra a base oficial `data/raw/main_factorial/`:

```bash
rm -rf /tmp/s6_ca002_check

python - <<'PY'
import hashlib
import json
from pathlib import Path
from src.adapters.driven import (
    FileSystemResultsAdapter,
    JsonSchemaContractValidator,
    SubprocessNs3Adapter,
    YamlConfigLoader,
)
from src.adapters.driving import ExperimentOrchestrator
from src.core.services import CampaignExpander

val = JsonSchemaContractValidator()
camp = YamlConfigLoader(val).load_campaign_dict(Path("configs/campaigns/main_factorial.yaml"))
specs = {s.scenario_id: s for s in CampaignExpander().expand(camp)}
manifest = json.loads(Path("data/processed/sprint06_campaign_manifest.json").read_text(encoding="utf-8"))
manifest_runs = {entry["scenario_id"]: entry for entry in manifest["runs"]}

sample_ids = (
    "fact_n100_adr_p60_r01",
    "edc_n100_adr_p60_nodc_r01",
    "er_rad6000_n100_distance_p600_r01",
)

orch = ExperimentOrchestrator(
    runner=SubprocessNs3Adapter(validator=val),
    repository=FileSystemResultsAdapter(output_root=Path("/tmp/s6_ca002_check"), validator=val),
)

for scen_id in sample_ids:
    orch.run_single(specs[scen_id], campaign_id="main_factorial")
    for stem in ("packets", "nodes"):
        fname = f"{stem}.csv"
        ref_path = Path("data/raw/main_factorial") / scen_id / fname
        new_path = Path("/tmp/s6_ca002_check/main_factorial") / scen_id / fname
        h_ref = hashlib.sha256(ref_path.read_bytes()).hexdigest()
        h_new = hashlib.sha256(new_path.read_bytes()).hexdigest()
        h_man = manifest_runs[scen_id][f"{stem}_sha256"]
        assert h_ref == h_new == h_man, f"CA-002 falhou em {scen_id}/{fname}: {h_ref} vs {h_new} vs {h_man}"
    print(f"[PASS] CA-002 SHA-256 idêntico (disco == reexecução == manifesto) em {scen_id}")
PY

rm -rf /tmp/s6_ca002_check
```

### Passo 3: Proteção e Backup Local da Base Bruta (~4,71 GiB) e do Log Operacional

Como `data/raw/*` e `data/processed/*` são explicitamente ignorados pelo [.gitignore](../../.gitignore) para manter o repositório Git enxuto, gera-se uma cópia de segurança comprimida 
**fora da árvore Git** (`~/backups/lorawan-ns3-perf-eval/`) preservando os caminhos relativos canônicos a partir da raiz do 
repositório (`data/raw/main_factorial/` e `data/processed/sprint06_campaign_manifest.json`), acompanhada de soma SHA-256 e cópia do log operacional:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
mkdir -p ~/backups/lorawan-ns3-perf-eval

if [[ -f /tmp/sprint06_main_factorial.log ]]; then
  cp -f /tmp/sprint06_main_factorial.log ~/backups/lorawan-ns3-perf-eval/sprint06_main_factorial.log
fi

if command -v zstd >/dev/null 2>&1; then
  tar --use-compress-program="zstd -T0 -6" \
    -cf ~/backups/lorawan-ns3-perf-eval/main_factorial_1350runs.tar.zst \
    data/raw/main_factorial \
    data/processed/sprint06_campaign_manifest.json
  sha256sum ~/backups/lorawan-ns3-perf-eval/main_factorial_1350runs.tar.zst \
    > ~/backups/lorawan-ns3-perf-eval/main_factorial_1350runs.tar.zst.sha256
else
  tar -czf ~/backups/lorawan-ns3-perf-eval/main_factorial_1350runs.tar.gz \
    data/raw/main_factorial \
    data/processed/sprint06_campaign_manifest.json
  sha256sum ~/backups/lorawan-ns3-perf-eval/main_factorial_1350runs.tar.gz \
    > ~/backups/lorawan-ns3-perf-eval/main_factorial_1350runs.tar.gz.sha256
fi

ls -lh ~/backups/lorawan-ns3-perf-eval/
```

## 6. [EP-05] - Tarefa 6.5: Suíte `pytest` da Sprint 6, Pipeline `./scripts/qa.sh`, Auditoria `agy -p` e Versionamento Git (`RNF-006`)

### Passo 1: Matriz de Testes Automatizados da Sprint 6 (`tests/`)

Preservam-se integralmente todos os testes das Sprints 1 a 5, acrescentando-se cobertura dedicada às novas capacidades operacionais e de auditoria:

| Arquivo | Escopo e Asserções Principais | Rastreabilidade |
| :--- | :--- | :--- |
| `tests/unit/test_campaign_resume_and_audit.py` | (1) `run_campaign(..., skip_existing=False)` lança `ResultAlreadyExistsError` (**CA-005**); (2) `skip_existing=True` pula execuções íntegras sem invocar o *runner* nem sobrescrever arquivos e despacha apenas as pendentes sob ordenação LPT (incluindo caso idempotente `pending == 0`); (3) rejeição imediata em `load_metadata` se diretório existente estiver corrompido, com CSV vazio (`0 B`) ou com `scenario_sha256` divergente do `ScenarioSpec` esperado; (4) trava `--require-clean-git` bloqueando execução quando `git_dirty=True`, filtragem `--block` (`factors`, `E-DC`, `E-R`) e telemetria `on_progress`; (5) `CampaignCompletenessChecker` aprovando lote íntegro (com ordenação RFC-3339 exata via `datetime.fromisoformat` em `campaign_wall_clock_s`) e lançando `CampaignAuditError` para `scenario_id` faltante/excedente, `scenario.json` divergente do YAML, `node_count != n_devices`, `git_commit` heterogêneo, `git_dirty=True` ou `exit_code != 0`; (6) subcomando `audit-campaign` (sequencial, paralelo e em *checkpoint* seletivo `--block` coexistindo com outros blocos já persistidos) rejeitando `.tmp_*`/arquivos extras e gerando manifesto JSON válido com chave `"runs"` e hashes SHA-256. | `RF-005`, `RF-008`, `RNF-002`, `RNF-003`, `RNF-007`, `CT-001..003`, `CA-004..006` |
| `tests/unit/test_rnf007_core_isolation.py` | *(Herdado — varredura AST automática em `src/core/` e `src/ports/`)* Confirma que `src/core/services/campaign_auditor.py`, `src/ports/driven/results_repository.py` e `src/ports/driving/experiment_orchestrator.py` não importam bibliotecas de SO, serialização (`json`/`csv`) ou E/S, nem dependem de `src/adapters/`. | `RNF-007` |

### Passo 2: Encerramento de `tmux`, Limpeza de Temporários e Pipeline de QA

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate

# 1. Encerra sessão tmux da campanha (se ainda aberta) e remove temporários residuais de /tmp
tmux kill-session -t sprint06_campaign 2>/dev/null || true
rm -rf /tmp/s6_pilot* /tmp/s6_ca002_check /tmp/sprint06_main_factorial.log /tmp/ns3_*

# 2. Executa a suíte completa de qualidade (ruff, mypy --strict, pytest >= 80% / meta >= 85%, mdformat)
./scripts/qa.sh
```

### Passo 3: Auditoria *Headless* (`agy -p`) e Versionamento Git (`RNF-006`)

Executa-se uma auditoria *headless* com a **Antigravity CLI (`agy -p`)** para verificar de forma independente a completude da campanha em `data/raw/main_factorial/`, a integridade 
do manifesto e a aderência ao SDD:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval

agy -p "Audite a entrega da Sprint 6 sem modificar data/raw/main_factorial/: (1) confirme que existem exatamente 1350 diretórios (900 factors, 150 E-DC, 300 E-R) e 5400 arquivos em data/raw/main_factorial/, sem diretórios .tmp_*; (2) inspecione data/processed/sprint06_campaign_manifest.json verificando expected_runs == found_runs == 1350, len(runs) == 1350, unique_git_commits com exatamente 1 commit, dirty_runs_count == 0, failed_exit_codes_count == 0 e métricas campaign_wall_clock_s/sum_wall_clock_s/mean_wall_clock_s/max_wall_clock_s/total_disk_bytes; (3) confirme via ./scripts/qa.sh que ruff, mypy --strict, pytest (cobertura >= 85%) e mdformat passam; e (4) verifique em git status -s que nenhum arquivo de data/raw/ ou data/processed/ está rastreado pelo Git."
```

Após atualizar o status da Sprint 6 em [backlog.md](backlog.md), o resumo quantitativo real na Seção 8 deste arquivo [sprint06.md](sprint06.md) e o status em [README.md](../../README.md) 
(executando novamente `./scripts/qa.sh` para validar `mdformat --check README.md`), efetua-se o commit de fechamento da Sprint 6:

```bash
./scripts/qa.sh
git status -s

git add \
  docs/md/sprint06.md \
  docs/md/backlog.md \
  README.md

git commit -m "docs(campaign): registra execucao e auditoria integral das 1350 simulacoes da Sprint 6 (EP-05 Sprint 6, RF-001..008, RNF-001..003, RNF-006, CT-001..003, CA-002, CA-004..006, ADR-002..003)"
```

## 7. Matriz de Homologação e Definição de Pronto (DoD)

| Critério | Verificação | Condição de Aprovação |
| :--- | :--- | :--- |
| **Completude Fatorial (`RF-008`, `ADR-002`)** | `audit-campaign` + `sprint06_campaign_manifest.json` | Exatamente `1350` diretórios (`900` `factors` + `150` `E-DC` + `300` `E-R`), `45` pontos × `30` `rng_run` (`1..30`), `5400` arquivos, `scenario.json == ScenarioSpec`, `len(nodes) == n_devices` e `0` diretórios `.tmp_*` |
| **Proveniência e Contratos (`RF-005`, `CT-001..003`)** | `audit-campaign` + `--require-clean-git` | 100% válidos em `CT-001`, `CT-002` e `CT-003`; `ns3_version == "3.48"`, `lorawan_version == "0.3.7"`, `rng_seed == 1`, `exit_code == 0`, `git_commit` único e `git_dirty == false` |
| **Conservação e *Warm-up* (`CA-004`, `CA-006`)** | `audit-campaign` | Duas equações de conservação de pacotes exatas em 100% das 1350 execuções; `warmup_seconds == 3000`, `duration_seconds == 6600` e `energy_j >= 0.0` finito em todos os nós |
| **Imutabilidade e Retomada (`CA-005`)** | `test_campaign_resume_and_audit.py` + piloto | Sem `--resume`, diretório existente falha com `ResultAlreadyExistsError`; com `--resume`, diretórios íntegros compatíveis com o `ScenarioSpec` são preservados sem sobrescrita e diretórios divergentes/corrompidos são rejeitados |
| **Determinismo Criptográfico (`CA-002`, `RNF-001`)** | Reexecução amostral estratificada + manifesto | `sha256sum` byte-idêntico em `packets.csv` e `nodes.csv` para amostras de `factors`, `E-DC` e `E-R`, coincidindo com o inventário do manifesto |
| **Isolamento e Qualidade (`RNF-003`, `RNF-007`)** | `./scripts/qa.sh` + `agy -p` | Zero imports proibidos em `src/core/` e `src/ports/`; `ruff`, `mypy --strict`, `mdformat` limpos; `pytest` 100% verde com cobertura >= 85% (piso `RNF-003` >= 80%); `data/raw/` e `data/processed/` fora do Git |
| **Preservação dos Dados Brutos** | Backup comprimido local | Arquivo `tar.zst`/`tar.gz` (com caminhos `data/raw/...` e `data/processed/...`) + `.sha256` + log salvos fora do repositório Git |

### Checklist Formal (DoD — Sprint 6)

- [x] **[Tarefa 6.1]** Extensões `--resume` (preservando `CA-005` e validando `expected_scenario`), `--require-clean-git`, `--block`, progresso/ETA da sessão ativa, `CampaignCompletenessChecker` (`RNF-007`) e subcomando `audit-campaign` (`O(max_workers)` RAM) implementados e aprovados em `./scripts/qa.sh`.
- [x] **[Tarefa 6.2]** Commit prévio realizado com `test -z "$(git status --porcelain)"` aprovado (`git_dirty = false`), ambiente Ubuntu/AC verificado e ensaio piloto ponta a ponta (`run-campaign` + `CA-005` + `--resume` + `audit-campaign`) em `/tmp/s6_pilot` aprovado.
- [x] **[Tarefa 6.3]** Campanha completa [main_factorial.yaml](../../configs/campaigns/main_factorial.yaml) executada em `data/raw/main_factorial/` (`900` `factors` + `150` `E-DC` + `300` `E-R` = `1350` execuções sob despacho LPT, `--workers 9` e `--require-clean-git`).
- [x] **[Tarefa 6.4]** Auditoria paralela `audit-campaign` aprovada em 100% dos 1350 diretórios (`sprint06_campaign_manifest.json` gerado com hashes SHA-256), determinismo `CA-002` confirmado por reexecução amostral e backup local comprimido criado.
- [x] **[Tarefa 6.5]** Suíte `pytest` ampliada (`97` testes, `90,94%` de cobertura), `./scripts/qa.sh` e auditoria `agy` aprovados, sessão `tmux` e temporários em `/tmp` limpos, e fechamento documentado e versionado no Git (`RNF-006`).

## 8. Registro Empírico da Execução Homologada

Valores reais consolidados a partir de `data/processed/sprint06_campaign_manifest.json` para subsidiar a Seção 4 (*Arquitetura e Modelo Experimental*) do Relatório Final SBC (14 páginas):

- **Commit Git de geração (`CT-002`):** `33374154c4a7b613e5fed12df6ffa35421396c0e` (`git_dirty = false`, `dirty_runs_count = 0`, `failed_exit_codes_count = 0`, `expected_runs = found_runs = 1350`).
- **Configuração de execução:** Intel Core i7-1355U (`10` núcleos físicos `2P+8E` / `12` *threads*, Ubuntu LTS), binário `ns3.48-lorawan-eval-scenario-optimized`, despacho LPT global em sessão contínua única, `--workers 9`.
- **Janela temporal e tempo de parede real (`campaign_wall_clock_s`):** `2026-12-18T23:04:44.918231Z` a `2026-12-19T16:51:24.182835Z` — `63999,26 s` (`17:46:39` / `17,78 h` de relógio civil UTC; `16:11:38` / `16,19 h` de relógio monotônico ativo na sessão, correspondendo a *speedup* paralelo efetivo de `8,18x` sobre o relógio civil e `8,98x` sobre o tempo ativo frente à soma serial). A superação da projeção da Sprint 5 (`~8,70 h`, estimada com sondas sob *duty cycle* de 1%) decorreu da ausência de limitação de *duty cycle* no bloco `E-DC` ($N = 2000, T_{\text{app}} = 60\text{ s}$), que elimina bloqueios/adiamentos MAC e multiplica os eventos co-canal $O(N^2)$ na camada PHY.
- **Tempo acumulado de execução (`sum_wall_clock_s`), média (`mean_wall_clock_s`) e máximo (`max_wall_clock_s`):**
  - **Global (`1350` runs):** `sum = 523758,70 s` (`145,49 h`), `mean = 387,97 s`, `max = 10297,63 s`.
  - **`factors` (`900` runs):** `sum = 215129,90 s` (`59,76 h`), `mean = 239,03 s`, `max = 3967,53 s`.
  - **`E-DC` (`150` runs):** `sum = 299388,67 s` (`83,16 h`), `mean = 1995,92 s`, `max = 10297,63 s`.
  - **`E-R` (`300` runs):** `sum = 9240,13 s` (`2,57 h`), `mean = 30,80 s`, `max = 140,04 s`.
- **Volume total em disco (`total_disk_bytes` em `data/raw/main_factorial/`):** `5 153 637 475 B` (`4914,89 MiB` / `4,80 GiB`; `3531,02 MiB` em `factors`, `1159,58 MiB` em `E-DC` e `224,30 MiB` em `E-R`, a `1,8%` da projeção da Sprint 5 de `4825,2 MiB`).
- **Verificação `CA-002` e Backup:** igualdade criptográfica SHA-256 byte a byte confirmada entre disco, reexecução isolada e manifesto para `fact_n100_adr_p60_r01` (`packets.csv` `2202c9c3...`, `nodes.csv` `da7cf366...`), `edc_n100_adr_p60_nodc_r01` (`packets.csv` `3743b824...`, `nodes.csv` `5e0fc27f...`) e `er_rad6000_n100_distance_p600_r01` (`packets.csv` `25f26921...`, `nodes.csv` `a9e462b3...`). Backup comprimido persistido fora do repositório Git em `~/backups/lorawan-ns3-perf-eval/main_factorial_1350runs.tar.zst` (`355 875 704 B` / `339,39 MiB`, SHA-256 `fa3fa8c5cf71357e18fad065126ac36748c91e5b62e241250606486a6c41a0f8`), acompanhado de `.sha256` e `sprint06_main_factorial.log`.

## 9. Transição para a Sprint 7 (05/01/2027 a 11/01/2027)

Encerrado o épico **EP-05** com os 1350 diretórios brutos auditados em `data/raw/main_factorial/` e inventariados em `data/processed/sprint06_campaign_manifest.json`, a **Sprint 7** inaugurará o épico **EP-06 (Processamento Estatístico e Visualização — Raj Jain, Caps. 12 e 13)** implementando em `src/core/services/` (`DOM-04`, **RNF-007**):
1. **`MetricsCalculator`:** agregação sobre `SteadyStateRun` (`WarmupFilter`, **CA-006**) das métricas HB (`PDR` fim a fim e PHY, *goodput* útil em bit/s), LB (atraso médio fim a fim, consumo energético por pacote entregue em J/pacote, taxa de colisão co-canal $R_{\text{coll}}$ e taxa de descartes por *duty cycle* $R_{\text{dc}}$) e equidade (*Jain's Fairness Index* — JFI — estratificado por anéis de distância ao gateway);
2. **`StatisticalEngine`:** estimação de média, variância amostral e intervalos de confiança de 95% via distribuição *t* de Student ($t_{29;\,0{,}975} \approx 2{,}045$), validado contra `scipy.stats.t.interval` com tolerância $10^{-9}$ (**CA-007**);
3. **Inferência de hipóteses:** execução de testes *t* pareados pelo mesmo `RngRun` ($\alpha = 0{,}05$) para `ADR` × `RANDOM` ($H_2$) e *duty cycle* ligado × desligado ($H_3$), consolidando as tabelas estatísticas finais em `data/processed/`.
