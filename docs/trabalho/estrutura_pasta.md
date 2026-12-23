# Especificação da Estrutura de Diretórios

Este documento define a organização de diretórios e módulos do repositório **`lorawan-ns3-perf-eval`**, estruturado segundo **Arquitetura Hexagonal (*Ports & Adapters*)**, **SOLID**, **Clean Code** e **Specification-Driven Development (SDD)**, com isolamento estrito entre o motor de simulação em C++ (`sim-ns3/`) e a plataforma analítica/orquestradora em Python (`src/`).

Artefatos marcados com `(planejado Sx)` correspondem a entregas previstas para a Sprint indicada no [backlog.md](backlog.md).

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
├── docs/                                   # Governança técnica, decisões e produção acadêmica SBC
│   ├── adr/                                # Architecture Decision Records
│   │   ├── 001-versao-ns3-e-modulo-lorawan.md
│   │   ├── 002-desenho-experimental.md
│   │   ├── 003-mitigacao-riscos-simulacao-lorawan.md
│   │   └── 004-ambiente-build-cmake-e-ponte-scratch.md
│   ├── md/                                 # Especificação SDD, planejamento, backlog e registros de sprint
│   │   ├── sdd-lorawan.md                  # Fonte única de verdade técnica (SDD v1.0)
│   │   ├── plan.md                         # Planejamento estratégico, metodológico e editorial
│   │   ├── backlog.md                      # Product Backlog e cronograma das 9 sprints
│   │   ├── estrutura_pasta.md              # Este documento
│   │   ├── sprint01.md                     # Registro técnico e homologação da Sprint 1
│   │   ├── sprint02.md                     # Registro técnico e homologação da Sprint 2
│   │   └── sprint03.md                     # Registro técnico da Sprint 3 (núcleo C++ no ns-3)
│   └── sbc-papers/                         # Artigos no padrão oficial da SBC (LaTeX/PDF)
│       ├── proposta-parcial/               # Marco 1 — Relatório Parcial (10 páginas, 08/12/2026)
│       │   ├── build_paper.sh              # Compilação automatizada com auditoria STRICT_PAGES=1
│       │   ├── proposta.tex
│       │   ├── referencias.bib
│       │   ├── sbc-template.sty
│       │   ├── sbc.bst
│       │   └── figures/
│       │       ├── topologia.tex           # Figura 1 (TikZ) — topologia celular e anéis de SF
│       │       └── arquitetura-hexagonal.tex # Figura 2 (TikZ) — Ports & Adapters e contratos
│       ├── entregas/
│       │   └── relatorio-parcial-2026-12-08.pdf # Artefato homologado (tag v0.2-proposta-parcial)
│       └── relatorio-final/                # Marco 2 — Relatório Final (14 páginas, 25/01/2027) (planejado S8-S9)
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
│   ├── core/                               # INSIDE: domínio puro (zero dependência de E/S ou SO)
│   │   ├── __init__.py
│   │   ├── domain/                         # Entidades, Value Objects e Enums (DOM-01..03) (planejado S4)
│   │   │   └── __init__.py
│   │   └── services/                       # MetricsCalculator, StatisticalEngine (DOM-04) (planejado S4-S7)
│   │       └── __init__.py
│   ├── ports/                              # CONTRATOS: interfaces abstratas (DIP)
│   │   ├── __init__.py
│   │   ├── driving/                        # IExperimentOrchestrator, IAnalysisService (planejado S4)
│   │   │   └── __init__.py
│   │   └── driven/                         # INs3SimulationRunner, IResultsRepository (planejado S4)
│   │       └── __init__.py
│   └── adapters/                           # OUTSIDE: infraestrutura, CLI, persistência e gráficos
│       ├── __init__.py
│       ├── driving/                        # Adaptador CLI de orquestração e análise (planejado S4)
│       │   └── __init__.py
│       └── driven/                         # SubprocessNs3Adapter, FileSystemResultsAdapter, gerador SBC (planejado S4-S8)
│           └── __init__.py
│
└── tests/                                  # Pirâmide de testes automatizados (pytest)
    ├── __init__.py
    ├── fixtures/
    │   └── ct003_packets_sample.csv        # Amostra canônica para validação do cabeçalho CT-003
    ├── unit/
    │   ├── __init__.py
    │   └── test_smoke.py                   # Validação de importação dos pacotes hexagonais
    └── integration/
        ├── __init__.py
        └── test_config_contract.py         # Validação JSON Schema CT-001/002/003 e CA-001
```

## 2. Regras de Isolamento Arquitetural

1. **Isolamento do motor C++ (`sim-ns3/`):**
   - Concentra exclusivamente o código executado no simulador de eventos discretos ns-3.48.
   - Não possui dependências de bibliotecas estatísticas ou gráficas; toda comunicação com a plataforma Python ocorre via argumentos de linha de comando (CT-001) e arquivos estruturados (`packets.csv` e `nodes.csv`, CT-003).
   - Apenas `/sim-ns3/ns-3.48/` é excluído do controle de versão via `.gitignore` (binários pesados); o código autoral em `sim-ns3/{model,helper,scenarios,cmake,scripts}` é versionado ([ADR-004](../adr/004-ambiente-build-cmake-e-ponte-scratch.md)).

2. **Núcleo hexagonal Python (`src/`):**
   - `src/core/`: domínio puro (RNF-007). Proibida a importação de `os`, `subprocess`, sistema de arquivos ou bibliotecas de interface externa. Implementa as entidades, os 6 valores de `PacketStatus` (CT-003), o cálculo das métricas HB/LB/JFI e o motor estatístico de Raj Jain.
   - `src/ports/`: define contratos abstratos (`typing.Protocol` ou `abc.ABC`) invertendo a direção das dependências (DIP).
   - `src/adapters/`: isola detalhes de execução externa (`SubprocessNs3Adapter`), persistência imutável em disco (`FileSystemResultsAdapter`, critério CA-005) e geração de figuras em padrão SBC (`matplotlib`/`seaborn`).

3. **Governança e rastreabilidade (`docs/` e `configs/`):**
   - [sdd-lorawan.md](sdd-lorawan.md) é a referência normativa central; divergências entre especificação e implementação exigem atualização prévia do SDD (e criação de ADR quando envolverem decisão arquitetural).
   - Os relatórios SBC (parcial de 10 páginas e final de 14 páginas) compartilham o mesmo ciclo de versionamento do código e dos contratos.
