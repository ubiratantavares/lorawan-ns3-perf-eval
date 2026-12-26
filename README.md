# lorawan-ns3-perf-eval

Plataforma de avaliação de desempenho de redes LoRaWAN Classe A em ns-3 (C++) e Python.
O projeto adota Specification-Driven Development (SDD), Arquitetura Hexagonal,
princípios SOLID e metodologia estatística de Raj Jain. Trabalho prático da disciplina
Redes de Computadores Sem Fio (UERJ/PEL, 2026/2).

## Estrutura do repositório

```text
configs/     Contratos JSON Schema (CT-001..003), cenário padrão e campanhas YAML
data/        Resultados brutos (raw/) e processados (processed/), ignorados no Git
docs/        Especificação SDD, plano, backlog, ADRs e artigos SBC (LaTeX/PDF)
scripts/     Automação de verificação de qualidade (qa.sh)
sim-ns3/     Motor C++: código autoral versionado (model/, helper/, scenarios/) e
             instalação local ns-3.48 + lorawan 0.3.7 em ns-3.48/ (ignorada no Git)
src/         Plataforma Python hexagonal: core/, ports/, adapters/
tests/       Testes unitários, de integração (contratos) e fixtures (pytest)
```

## Documentação de referência

- Especificação normativa (SDD): [docs/trabalho/sdd-lorawan.md](docs/trabalho/sdd-lorawan.md)
- Planejamento estratégico e metodológico: [docs/trabalho/plan.md](docs/trabalho/plan.md)
- Backlog e cronograma de sprints: [docs/trabalho/backlog.md](docs/trabalho/backlog.md)
- Arquitetura de diretórios: [docs/trabalho/estrutura_pasta.md](docs/trabalho/estrutura_pasta.md)
- Caracterização de hardware e paralelismo híbrido: [docs/trabalho/nota.md](docs/trabalho/nota.md)
- Decisões arquiteturais:
  [ADR-001](docs/trabalho/adr/001-versao-ns3-e-modulo-lorawan.md),
  [ADR-002](docs/trabalho/adr/002-desenho-experimental.md),
  [ADR-003](docs/trabalho/adr/003-mitigacao-riscos-simulacao-lorawan.md),
  [ADR-004](docs/trabalho/adr/004-ambiente-build-cmake-e-ponte-scratch.md)
- Motor de simulação C++: [sim-ns3/README.md](sim-ns3/README.md)
- Registros de execução:
  [Sprint 1](docs/trabalho/sprint01.md), [Sprint 2](docs/trabalho/sprint02.md),
  [Sprint 3](docs/trabalho/sprint03.md), [Sprint 4](docs/trabalho/sprint04.md),
  [Sprint 5](docs/trabalho/sprint05.md), [Sprint 6](docs/trabalho/sprint06.md),
  [Sprint 7](docs/trabalho/sprint07.md), [Sprint 8](docs/trabalho/sprint08.md)

## Requisitos

- Ubuntu 22.04 LTS ou 24.04 LTS (`x86_64`)
- Compilação C++: `gcc`/`g++` >= 11 (C++17), `cmake` >= 3.22, `ninja` >= 1.10
- Ambiente Python: Python >= 3.14 e [uv](https://docs.astral.sh/uv/)
- Compilação SBC: `pdflatex`, `bibtex`, `pdfinfo`

## Ambiente Python e QA

Sincronização de dependências e execução da suíte completa de verificação:

```bash
uv sync
./scripts/qa.sh
```

Execução individual das etapas de QA:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src/
uv run pytest
uv run mdformat --check README.md
```

## Simulador ns-3

Compilação e validação do módulo `lorawan` 0.3.7 sobre o ns-3.48 (ver
[ADR-001](docs/trabalho/adr/001-versao-ns3-e-modulo-lorawan.md)):

```bash
cd sim-ns3/ns-3.48
./ns3 configure --build-profile=optimized --enable-modules=lorawan --enable-tests --enable-examples
./ns3 build -j "$(nproc)"
./test.py -s lorawan
./ns3 run "complete-network-example --nDevices=20 --radius=1000 --appPeriod=10 --simulationTime=60"
```

Nota de compatibilidade: o módulo `lorawan` 0.3.7 exige `#include "ns3/log.h"` em
`src/lorawan/model/logical-lora-channel.cc` e inclusões explícitas nas suítes de teste
para compilação no ns-3.48. Em hosts com `cmake` < 3.25 (ex.: Ubuntu 22.04), o mínimo do
CMake raiz do ns-3 é reduzido para 3.22 ([ADR-004](docs/trabalho/adr/004-ambiente-build-cmake-e-ponte-scratch.md)).

Provisionamento reprodutível e cenário parametrizado pelo CT-001 (Sprint 3):

```bash
sim-ns3/scripts/provision.sh   # extrai zip/, aplica patches e instala a ponte de build
cd sim-ns3/ns-3.48
./ns3 configure --build-profile=optimized --enable-modules=lorawan --enable-tests --enable-examples \
  -- -DNS3_CCACHE=OFF -DNS3_WARNINGS=ON -DNS3_WARNINGS_AS_ERRORS=ON
./ns3 build lorawan-eval-scenario -j "$(nproc)"
cd ../.. && .venv/bin/python sim-ns3/scripts/smoke_sprint3.py   # auditoria CT-003/CA-001..006
```

Orquestração, análise estatística e visualização SBC de campanhas (Sprints 4–8 — despacho LPT, dimensionamento por núcleos físicos via `--workers 0`, consolidação paralela $O(\\text{max_workers})$ e exportação determinística de figuras/tabelas, ver [nota.md](docs/trabalho/nota.md)):

```bash
uv run python -m src.adapters.driving.cli validate-campaign \
  --campaign configs/campaigns/main_factorial.yaml --include-degenerate
uv run python -m src.adapters.driving.cli run-campaign \
  --campaign configs/campaigns/main_factorial.yaml --only-degenerate --workers 0 --output-root /tmp/lorawan_deg
uv run python -m src.adapters.driving.cli analyze-campaign \
  --campaign configs/campaigns/main_factorial.yaml --campaign-dir data/raw/main_factorial --output-dir data/processed --workers 9
uv run python -m src.adapters.driving.cli plot-campaign \
  --processed-dir data/processed --figures-dir docs/trabalho/sbc-papers/relatorio-final/figures --tables-dir docs/trabalho/sbc-papers/relatorio-final/tables
```

## Relatórios SBC (Parcial e Final)

Compilação do Relatório Parcial (10 páginas — Marco 1) e do Relatório Final (14 páginas — Marco 2):

```bash
cd docs/trabalho/sbc-papers/proposta-parcial && STRICT_PAGES=1 ./build_paper.sh
cd docs/trabalho/sbc-papers/relatorio-final && ./build_paper.sh
```

Artefato homologado do Marco 1:
[relatorio-parcial-2026-12-08.pdf](docs/trabalho/sbc-papers/entregas/relatorio-parcial-2026-12-08.pdf).
Manuscrito do Marco 2 (Seções 1–5 consolidadas):
[relatorio.pdf](docs/trabalho/sbc-papers/relatorio-final/relatorio.pdf).

## Status do projeto

- **Sprint 1 (concluída):** ambiente homologado, ns-3.48 + `lorawan` 0.3.7 validados,
  estrutura hexagonal criada, ADRs 001 e 002 publicados, esqueleto SBC estruturado.
- **Sprint 2 (concluída — tag `v0.2-proposta-parcial`):** SDD v1.0 formalizado,
  contratos JSON Schema CT-001/CT-002/CT-003 validados por `pytest` (12 testes),
  Relatório Parcial homologado com 10 páginas e 20 referências (Marco 1 — 08/12/2026).
- **Sprint 3 (concluída):** `lorawan-eval-scenario` (CLI = CT-001) com estratégias de SF
  (`RANDOM`, `DISTANCE`, `ADR`, `FIXED_SF12`), `DutyCycleEnforcer`, `MetricsTracker`
  (`packets.csv`/`nodes.csv` — CT-003) e auditoria de CA-001..004/CA-006
  ([sprint03.md](docs/trabalho/sprint03.md), [ADR-004](docs/trabalho/adr/004-ambiente-build-cmake-e-ponte-scratch.md)).
- **Sprint 4 (concluída):** plataforma Python hexagonal (`SubprocessNs3Adapter`,
  `FileSystemResultsAdapter`, `ExperimentOrchestrator` com memória $O(\\text{max_workers})$,
  despacho LPT e `--workers 0`) e expansão fatorial (`CampaignExpander`, `CT-002`).
- **Sprint 5 (concluída):** `WarmupFilter` (`CA-006`), `LoraToaCalculator`, `CalibrationAuditor`
  (`CA-003`), calibração do `ADR` (`adrHistoryRange = 4`, `3000/6600 s`), subcomando
  `audit-calibration` e aferição `RNF-002` (`--workers 9` ótimo no `i7-1355U`,
  [sprint05.md](docs/trabalho/sprint05.md), [nota.md](docs/trabalho/nota.md)).
- **Sprint 6 (concluída):** execução integral sob despacho LPT (`--workers 9`,
  `--require-clean-git`) e auditoria paralela (`audit-campaign`) das 1350 simulações de
  `configs/campaigns/main_factorial.yaml` (`900` `factors` + `150` `E-DC` + `300` `E-R`,
  `4,80 GiB` em `data/raw/main_factorial/`, `git_commit` único `3337415`,
  `git_dirty = false`), determinismo `CA-002` homologado, manifesto SHA-256 em
  `data/processed/sprint06_campaign_manifest.json` e backup local comprimido `zstd`
  ([sprint06.md](docs/trabalho/sprint06.md)).
- **Sprint 7 (concluída):** `ConfidenceInterval` (`DOM-02`), `MetricsCalculator` e
  `StatisticalEngine` (`DOM-04`, pure stdlib `RNF-007`), `IAnalysisService`,
  `CampaignAnalysisService` paralelo (`analyze-campaign --workers 9`, `117,34 s`),
  homologação de `RF-009` e `CA-007` (IC 95% vs. `scipy.stats.t.interval` com erro
  $< 10^{-9}$), testes *t* pareados (`H2`, `H2-DIST`, `H3`), ANOVA $5 \\times 3 \\times 2$,
  regressão de $H_1$ e `7` artefatos determinísticos auditados em `data/processed/` com
  backup comprimido `zstd` ([sprint07.md](docs/trabalho/sprint07.md)).
- **Sprint 8 (concluída):** portas `IPlotExporter`/`ITableExporter` (`RNF-007`),
  adaptadores `SbcFigureGenerator` (`matplotlib` OO puro, `6` PDFs vetoriais
  determinísticos `fig03..fig08`, Raj Jain Cap. 10) e `LaTeXTableGenerator` (`tab03`,
  `tab04` em `booktabs`), subcomando CLI `plot-campaign` (`2,32 s`, SHA-256
  byte-idêntico `RNF-001`), projeto LaTeX `docs/trabalho/sbc-papers/relatorio-final/`,
  Seção 4 atualizada e Seção 5 (*Avaliação de Desempenho e Resultados*) redigida e
  compilada sem erros (`0` `Overfull \hbox`, `14` páginas, [sprint08.md](docs/trabalho/sprint08.md)).
- **Próxima etapa (Sprint 9):** redação definitiva da Seção 6 (*Conclusões e Trabalhos
  Futuros*), ajuste fino `STRICT_PAGES=1` para exatas 14 páginas SBC, apresentação
  Beamer de 20 minutos e congelamento sob a tag `v1.0-final`.
