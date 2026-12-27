# Especificação da Estrutura de Diretórios

Este documento define a organização de diretórios e módulos do repositório **`lorawan-ns3-perf-eval`**, estruturado segundo **Arquitetura Hexagonal (*Ports & Adapters*)**, **SOLID**, **Clean Code** e **Specification-Driven Development (SDD)**, com isolamento estrito entre o motor de simulação em C++ (`sim-ns3/`) e a plataforma analítica/orquestradora em Python (`src/`).

Todas as 9 sprints planejadas no [backlog.md](backlog.md) encontram-se concluídas (tag `v1.0-final`).

## 1. Árvore do Repositório

```text
lorawan-ns3-perf-eval/
├── .gitignore                              # Ignora /sim-ns3/ns-3.48/, data/{raw,processed}/*, intermediários LaTeX e caches
├── .python-version                         # Versão Python fixada para o ambiente uv (>= 3.14)
├── LICENSE                                 # Licença do projeto
├── README.md                               # Visão geral, requisitos, comandos de build e QA
├── pyproject.toml                          # Metadados, dependências (uv), ruff, mypy, pytest e mdformat
├── uv.lock                                 # Lockfile determinístico de dependências Python
│
├── scripts/
│   └── qa.sh                               # Pipeline local de QA (ruff, mypy, pytest, mdformat)
│
├── configs/                                # Contratos formais e matrizes experimentais
│   ├── default_scenario.yaml               # Instância de referência do CT-001 v1.0
│   ├── schemas/                            # Esquemas JSON Schema (draft 2020-12)
│   │   ├── ct-001-scenario.schema.json     # Contrato de entrada de cenário
│   │   ├── ct-002-metadata.schema.json     # Contrato de metadados de execução
│   │   └── ct-003-metrics.schema.json      # Contrato de métricas brutas (packets.csv, nodes.csv)
│   └── campaigns/
│       └── main_factorial.yaml             # Matriz experimental unificada (ADR-002)
│
├── data/                                   # Persistência isolada de saídas experimentais (ignorada no Git)
│   ├── raw/                                # Resultados brutos por campanha/cenário (CT-002 e CT-003)
│   │   └── .gitkeep
│   └── processed/                          # Tabelas estatísticas consolidadas e IC 95%
│       └── .gitkeep
│
├── docs/                                   # Acervo bibliográfico, governança técnica e produção acadêmica SBC
│   ├── artigos/                            # Artigos IEEE/literatura de referência (PDF)
│   ├── livros/                             # Livros-texto de referência (PDF)
│   ├── slides/                             # Slides da disciplina e de Raj Jain (PDF/MD)
│   └── trabalho/                           # Especificação SDD, planejamento, ADRs, backlog, sprints e artigos SBC
│       ├── adr/                            # Architecture Decision Records
│       │   ├── 001-versao-ns3-e-modulo-lorawan.md
│       │   ├── 002-desenho-experimental.md
│       │   ├── 003-mitigacao-riscos-simulacao-lorawan.md
│       │   └── 004-ambiente-build-cmake-e-ponte-scratch.md
│       ├── bib/                            # Exportações bibliográficas IEEE Xplore
│       ├── sbc-papers/                     # Artigos no padrão oficial da SBC (LaTeX/PDF)
│       │   ├── proposta-parcial/           # Marco 1 — Relatório Parcial (10 páginas, 08/12/2026)
│       │   │   ├── build_paper.sh          # Compilação automatizada com auditoria STRICT_PAGES=1
│       │   │   ├── proposta.tex
│       │   │   ├── referencias.bib
│       │   │   ├── sbc-template.sty
│       │   │   ├── sbc.bst
│       │   │   └── figures/
│       │   │       ├── topologia.tex       # Figura 1 (TikZ) — topologia celular e anéis de SF
│       │   │       └── arquitetura-hexagonal.tex # Figura 2 (TikZ) — Ports & Adapters e contratos
│       │   ├── entregas/
│       │   │   ├── relatorio-parcial-2026-12-08.pdf # Marco 1 homologado (tag v0.2-proposta-parcial)
│       │   │   ├── relatorio-final-2027-01-25.pdf   # Marco 2 homologado — 14 páginas SBC (tag v1.0-final)
│       │   │   └── apresentacao-final-2027-01-25.pdf # Marco 2 homologado — 21 quadros Beamer UERJ (20 min)
│       │   └── relatorio-final/            # Marco 2 — Relatório Final (14 páginas) e Apresentação (S8–S9)
│       │       ├── build_paper.sh          # Compilação automatizada com auditoria STRICT_PAGES=1 (14 págs)
│       │       ├── relatorio.tex
│       │       ├── relatorio.pdf
│       │       ├── referencias.bib
│       │       ├── sbc-template.sty
│       │       ├── sbc.bst
│       │       ├── figures/                # topologia.tex, arquitetura-hexagonal.tex, fig03..fig08.pdf
│       │       ├── tables/                 # tab03_paired_tests_summary.tex, tab04_three_way_anova.tex
│       │       └── apresentacao/           # Beamer UERJ (16:9, 20 min): apresentacao.{tex,pdf}, build_slides.sh, UERJpresentation.sty
│       ├── sdd-lorawan.md                  # Fonte única de verdade técnica (SDD v1.0)
│       ├── plan.md                         # Planejamento estratégico, metodológico e editorial
│       ├── backlog.md                      # Product Backlog e cronograma das 9 sprints
│       ├── estrutura_pasta.md              # Este documento
│       ├── nota.md                         # Caracterização de hardware e paralelismo híbrido
│       └── sprint01.md .. sprint09.md      # Registros técnicos e homologação das Sprints 1 a 9
│
├── sim-ns3/                                # Motor de simulação C++ (código autoral versionado; ns-3.48/ ignorado)
│   ├── README.md                           # Uso, provisionamento e formatação (ADR-004)
│   ├── model/                              # Modelos autorais (S3)
│   │   ├── sf-allocation-strategy.{h,cc}   # ISpreadingFactorAllocationStrategy + 4 estratégias (RF-006)
│   │   ├── duty-cycle-enforcer.{h,cc}      # Canais EU868 e sub-bandas 1% vs 100% (RF-002, RF-007)
│   │   └── lora-mac-protocol-decorator.{h,cc} # Trace CannotSendBecauseDutyCycle por nó (RF-004)
│   ├── helper/
│   │   └── metrics-tracker.{h,cc}          # Emissão de packets.csv e nodes.csv (CT-003, CA-004, CA-006)
│   ├── scenarios/
│   │   └── lorawan-eval-scenario.cc        # Ponto de entrada CLI parametrizado pelo CT-001
│   ├── cmake/
│   │   └── scratch-lorawan-eval-CMakeLists.txt # Ponte de build copiada para ns-3.48/scratch/ (ADR-004)
│   ├── scripts/
│   │   ├── provision.sh                    # Extrai zip/, aplica patches (ADR-001/004) e instala a ponte
│   │   └── smoke_sprint3.py                # Auditoria CT-003 e CA-001..004/CA-006
│   └── ns-3.48/                            # Árvore ns-3.48 com src/lorawan/ v0.3.7 (ADR-001; ignorada no Git)
│
├── src/                                    # Plataforma Python (Arquitetura Hexagonal)
│   ├── __init__.py
│   ├── core/                               # INSIDE: domínio puro (zero dependência de E/S ou SO, RNF-007)
│   │   ├── __init__.py
│   │   ├── domain/                         # Entidades, Value Objects (ConfidenceInterval), Enums e Exceptions (DOM-01..03)
│   │   │   ├── entities.py
│   │   │   ├── enums.py
│   │   │   ├── exceptions.py
│   │   │   └── value_objects.py
│   │   └── services/                       # Serviços puros de domínio (DOM-04)
│   │       ├── calibration_auditor.py      # Validação degenerada CA-003 e calibração ADR-003
│   │       ├── campaign_auditor.py         # Completude e proveniência CT-002
│   │       ├── campaign_expander.py        # Expansão fatorial determinística
│   │       ├── conservation_checker.py     # Conservação de pacotes CA-004
│   │       ├── lora_toa.py                 # Cálculo analítico de ToA LoRa
│   │       ├── metrics_calculator.py       # Métricas HB/LB/JFI 3 coroas 3D e SF7..SF12 (S7)
│   │       ├── statistical_engine.py       # IC 95% CA-007, testes t pareados, ANOVA 3 fatores e H1 (S7)
│   │       ├── warmup_filter.py            # Projeção estacionária CA-006 e steady_sf_drift
│   │       └── workload_scheduler.py       # Escalonamento LPT
│   ├── ports/                              # CONTRATOS: interfaces abstratas (DIP, RNF-007)
│   │   ├── __init__.py
│   │   ├── driving/                        # IExperimentOrchestrator, IAnalysisService
│   │   │   ├── analysis_service.py
│   │   │   └── experiment_orchestrator.py
│   │   └── driven/                         # INs3SimulationRunner, IResultsRepository, IPlotExporter, ITableExporter
│   │       ├── plot_exporter.py
│   │       ├── results_repository.py
│   │       └── simulation_runner.py
│   └── adapters/                           # OUTSIDE: infraestrutura, CLI, persistência e gráficos
│       ├── __init__.py
│       ├── driving/                        # CLI, ExperimentOrchestrator e CampaignAnalysisService
│       │   ├── analysis_service.py
│       │   ├── cli.py
│       │   └── orchestrator.py
│       └── driven/                         # ns-3, persistência, contratos, figuras PDF SBC e tabelas LaTeX
│           ├── filesystem_results_adapter.py
│           ├── latex_table_generator.py
│           ├── sbc_figure_generator.py
│           ├── schema_validator.py
│           ├── subprocess_ns3_adapter.py
│           └── yaml_config_loader.py
│
└── tests/                                  # Pirâmide de testes automatizados (pytest)
    ├── __init__.py
    ├── fixtures/
    │   └── ct003_packets_sample.csv        # Amostra canônica para validação do cabeçalho CT-003
    ├── unit/                               # Testes unitários de domínio, CA-003..007 e isolamento RNF-007
    └── integration/                        # Contratos CT-001..003, CA-002 e pipeline E2E analyze-campaign
```

## 2. Regras de Isolamento Arquitetural

1. **Isolamento do motor C++ (`sim-ns3/`):**
   - Concentra exclusivamente o código executado no simulador de eventos discretos ns-3.48.
   - Não possui dependências de bibliotecas estatísticas ou gráficas; toda comunicação com a plataforma Python ocorre via argumentos de linha de comando (CT-001) e arquivos estruturados (`packets.csv` e `nodes.csv`, CT-003).
   - Apenas `/sim-ns3/ns-3.48/` é excluído do controle de versão via `.gitignore` (binários pesados); o código autoral em `sim-ns3/{model,helper,scenarios,cmake,scripts}` é versionado ([ADR-004](adr/004-ambiente-build-cmake-e-ponte-scratch.md)).

2. **Núcleo hexagonal Python (`src/`):**
   - `src/core/`: domínio puro (RNF-007). Proibida a importação de `os`, `subprocess`, sistema de arquivos ou bibliotecas de interface externa. Implementa as entidades, os 6 valores de `PacketStatus` (CT-003), o cálculo das métricas HB/LB/JFI e o motor estatístico de Raj Jain.
   - `src/ports/`: define contratos abstratos (`typing.Protocol` ou `abc.ABC`) invertendo a direção das dependências (DIP).
   - `src/adapters/`: isola detalhes de execução externa (`SubprocessNs3Adapter`), persistência imutável em disco (`FileSystemResultsAdapter`, critério CA-005), geração determinística de figuras em padrão SBC (`SbcFigureGenerator`, `matplotlib` OO puro) e exportação de tabelas LaTeX (`LaTeXTableGenerator`).

3. **Governança e rastreabilidade (`docs/` e `configs/`):**
   - [sdd-lorawan.md](sdd-lorawan.md) é a referência normativa central; divergências entre especificação e implementação exigem atualização prévia do SDD (e criação de ADR quando envolverem decisão arquitetural).
   - Os relatórios SBC (parcial de 10 páginas e final de 14 páginas) compartilham o mesmo ciclo de versionamento do código e dos contratos.
