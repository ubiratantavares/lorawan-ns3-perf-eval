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
sim-ns3/     Instalação local do ns-3.48 + módulo lorawan 0.3.7 (ignorado no Git)
src/         Plataforma Python hexagonal: core/, ports/, adapters/
tests/       Testes unitários, de integração (contratos) e fixtures (pytest)
```

## Documentação de referência

- Especificação normativa (SDD): [docs/md/sdd-lorawan.md](docs/md/sdd-lorawan.md)
- Planejamento estratégico e metodológico: [docs/md/plan.md](docs/md/plan.md)
- Backlog e cronograma de sprints: [docs/md/backlog.md](docs/md/backlog.md)
- Arquitetura de diretórios: [docs/md/estrutura_pasta.md](docs/md/estrutura_pasta.md)
- Decisões arquiteturais:
  [ADR-001](docs/adr/001-versao-ns3-e-modulo-lorawan.md),
  [ADR-002](docs/adr/002-desenho-experimental.md),
  [ADR-003](docs/adr/003-mitigacao-riscos-simulacao-lorawan.md)
- Registros de execução:
  [Sprint 1](docs/md/sprint01.md), [Sprint 2](docs/md/sprint02.md)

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
[ADR-001](docs/adr/001-versao-ns3-e-modulo-lorawan.md)):

```bash
cd sim-ns3/ns-3.48
./ns3 configure --build-profile=optimized --enable-modules=lorawan --enable-tests --enable-examples
./ns3 build -j 4
./test.py -s lorawan
./ns3 run "complete-network-example --nDevices=20 --radius=1000 --appPeriod=10 --simulationTime=60"
```

Nota de compatibilidade: o módulo `lorawan` 0.3.7 exige `#include "ns3/log.h"` em
`src/lorawan/model/logical-lora-channel.cc` e inclusões explícitas nas suítes de teste
para compilação no ns-3.48.

## Relatório parcial (SBC)

Compilação com auditoria estrita de citações e contagem exata de 10 páginas:

```bash
cd docs/sbc-papers/proposta-parcial
STRICT_PAGES=1 ./build_paper.sh
```

Artefato homologado:
[relatorio-parcial-2026-12-08.pdf](docs/sbc-papers/entregas/relatorio-parcial-2026-12-08.pdf).

## Status do projeto

- **Sprint 1 (concluída):** ambiente homologado, ns-3.48 + `lorawan` 0.3.7 validados,
  estrutura hexagonal criada, ADRs 001 e 002 publicados, esqueleto SBC estruturado.
- **Sprint 2 (concluída — tag `v0.2-proposta-parcial`):** SDD v1.0 formalizado,
  contratos JSON Schema CT-001/CT-002/CT-003 validados por `pytest` (12 testes),
  Relatório Parcial homologado com 10 páginas e 20 referências (Marco 1 — 08/12/2026).
- **Próxima etapa (Sprint 3):** implementação C++ no ns-3 das estratégias de SF,
  instrumentação de duty cycle e emissão de métricas no formato CT-003.
