# Product Backlog e Cronograma de Sprints

O cronograma abrange o período de **23/11/2026 a 25/01/2027**, organizado em **9 sprints semanais** alinhadas aos marcos definidos em `trcsf26-2v1.pdf`:

- **Marco 1 — Proposta / Relatório Parcial (10 páginas SBC):** 08/12/2026 (conclusão da Sprint 2 — **homologado na tag `v0.2-proposta-parcial`**).

- **Marco 2 — Relatório Final (14 páginas SBC) e Apresentação (20 min):** 25/01/2027 (conclusão da Sprint 9 — **homologado na tag `v1.0-final`**).

Referências normativas: [sdd-lorawan.md](sdd-lorawan.md), [plan.md](plan.md), [ADR-001](adr/001-versao-ns3-e-modulo-lorawan.md), [ADR-002](adr/002-desenho-experimental.md), 
[ADR-003](adr/003-mitigacao-riscos-simulacao-lorawan.md), [ADR-004](adr/004-ambiente-build-cmake-e-ponte-scratch.md).

## 1. Estrutura Scrum e Definição de Pronto (DoD)

- **Papéis:** o autor acumula os papéis de *Product Owner* (escopo acadêmico e priorização) e *Developer* (engenharia C++/Python e análise); o docente e a ementa atuam como *stakeholders*.

- **Artefatos:** Product Backlog priorizado, registros de Sprint ([sprint01.md](sprint01.md), [sprint02.md](sprint02.md)) e incrementos validados por testes automatizados.

- **Definition of Done (DoD) Geral:**

  - Código C++ compilado sem warnings no ns-3.48 (CMake/Ninja, perfil `optimized`) e validado por testes.

  - Código Python aprovado no pipeline [scripts/qa.sh](../../scripts/qa.sh): `ruff check`, `ruff format --check`, `mypy --strict` em `src/` e `pytest` com cobertura >= 80%.

  - Contratos e metadados experimentais validados por JSON Schema (CT-001, CT-002, CT-003).

  - Documentos acadêmicos compilados localmente em LaTeX no padrão SBC (`sbc-template.sty`, `sbc.bst`, `build_paper.sh`) atendendo à contagem exata de páginas (10 no parcial; 14 no final).

## 2. Product Backlog (Épicos)

| ID | Épico | Descrição |
| :--- | :--- | :--- |
| **EP-01** | Infraestrutura e Ambiente ns-3 | Provisionamento Linux/Ubuntu, compilação do ns-3.48 e integração do módulo `lorawan` 0.3.7. |
| **EP-02** | Governança SDD e Especificação Técnica | Formalização de requisitos (`RF`/`RNF`), modelo de domínio (`DOM`), ADRs e contratos JSON Schema (`CT-001`..`003`). |
| **EP-03** | Proposta / Relatório Parcial (10 págs SBC) | Redação da introdução, problema, estado da arte, metodologia e figuras TikZ para o Marco 1 (08/12/2026). |
| **EP-04** | Arquitetura Hexagonal & Engenharia C++/Python | Implementação das extensões C++ no ns-3 e da plataforma orquestradora/analítica em Python. |
| **EP-05** | Campanhas de Simulação e Controle Estocástico | Calibração, testes degenerados e execução da matriz fatorial com controle de `RngSeed`/`RngRun`. |
| **EP-06** | Processamento Estatístico e Visualização (Raj Jain) | Cálculo de métricas HB/LB/JFI, intervalos de confiança de 95%, testes *t* pareados e gráficos científicos. |
| **EP-07** | Relatório Final SBC (14 págs) e Fechamento | Consolidação do relatório final, conclusões e congelamento reprodutível sob a tag `v1.0-final`. |

## 3. Cronograma das Sprints

```text
[23/11/2026] ── Sprint 1 ── Sprint 2 ──► [Marco 1: 08/12/2026 — Relatório Parcial (10 págs)]
                                              │
[08/12/2026] ── Sprints 3 a 9 ──────────────► [Marco 2: 25/01/2027 — Relatório Final (14 págs)]
```

### Fase 1: Concepção, Ambiente e Relatório Parcial (Concluída)

#### Sprint 1 (23/11/2026 a 29/11/2026) — Concluída

Registro detalhado: [sprint01.md](sprint01.md).

- **Objetivo:** provisionar e validar o ns-3.48 com o módulo `lorawan` 0.3.7, estruturar o repositório em Arquitetura Hexagonal e configurar o template LaTeX da SBC.

- **Itens executados:**

  1. `[EP-01]` Provisionamento do ambiente Ubuntu LTS, toolchain C++17 (`gcc`, `g++`, `cmake`, `ninja`, `ccache`) e ambiente Python >= 3.14 via `uv`.

  2. `[EP-01]` Compilação do ns-3.48 integrado ao módulo `lorawan` 0.3.7 com patches de cabeçalho documentados ([ADR-001](adr/001-versao-ns3-e-modulo-lorawan.md)).

  3. `[EP-01]` Validação do cenário canônico `complete-network-example.cc` (`LoraPacketTracker`, PDR de 92,5% em 20 nós).

  4. `[EP-02]` Estruturação do repositório em Arquitetura Hexagonal (`src/{core,ports,adapters}`, `configs/`, `data/`, `tests/`), *smoke test* no `pytest` e criação dos ADRs 001 e 002.

  5. `[EP-03]` Configuração do template SBC (`sbc-template.sty`, `sbc.bst`) e redação das Seções 1 e 2 de `proposta.tex`.

- **Entregável:** ambiente operacional homologado, repositório estruturado e esqueleto SBC compilável.

#### Sprint 2 (30/11/2026 a 07/12/2026) — Concluída (`v0.2-proposta-parcial`)

Registro detalhado: [sprint02.md](sprint02.md).

- **Objetivo:** publicar o SDD v1.0 com contratos JSON Schema validados e fechar o Relatório Parcial de exatamente 10 páginas SBC.

- **Itens executados:**

  1. `[EP-02]` Especificação do [sdd-lorawan.md](sdd-lorawan.md) e dos esquemas JSON Schema `CT-001`, `CT-002` e `CT-003` em `configs/schemas/`, alinhamento de `main_factorial.yaml` e validação por 12 testes no `pytest`.

  2. `[EP-03]` Redação da Seção 3 da proposta (estado da arte com 13 artigos IEEE Xplore e matriz taxonômica comparativa).

  3. `[EP-03]` Redação da Seção 4 da proposta (metodologia de Raj Jain, desenho fatorial do ADR-002, equações HB/LB/JFI e controle estatístico).

  4. `[EP-03]` Diagramação vetorial em TikZ da Figura 1 (`topologia.tex`) e da Figura 2 (`arquitetura-hexagonal.tex`).

  5. `[EP-03]` Revisão técnica, auditoria das 20 referências e homologação com `STRICT_PAGES=1 ./build_paper.sh`.

- **Entregável:** [relatorio-parcial-2026-12-08.pdf](sbc-papers/entregas/relatorio-parcial-2026-12-08.pdf) (exatamente 10 páginas SBC) e especificação SDD versionada.

### Fase 2: Desenvolvimento, Simulação e Relatório Final (Concluída)

#### Sprint 3 (08/12/2026 a 14/12/2026) — Concluída

Registro detalhado: [sprint03.md](sprint03.md). Decisões de ambiente: [ADR-004](adr/004-ambiente-build-cmake-e-ponte-scratch.md).

- **Objetivo:** implementar em C++ no ns-3.48 o cenário CLI customizado, as estratégias de alocação de SF e a instrumentação de métricas no formato CT-003.

- **Backlog:**

  1. `[EP-04]` Implementar `DutyCycleEnforcer` como camada de configuração (`SubBand` com `dutyCycle = 1.0` no E-DC) e instrumentação distinguindo adiamento (`PostponeTransmission`) de descarte efetivo (`DUTY_CYCLE_BLOCKED`), conforme [ADR-003](adr/003-mitigacao-riscos-simulacao-lorawan.md).

  2. `[EP-04]` Implementar `ISpreadingFactorAllocationStrategy` (OCP) com as variantes `RANDOM`, `DISTANCE`, `ADR` e `FIXED_SF12`, encapsulando `SetSpreadingFactorsGivenDistribution`, `SetSpreadingFactorsUp` e `AdrComponent`.

  3. `[EP-04]` Implementar `MetricsTracker` via callbacks PHY/MAC emitindo `packets.csv` e `nodes.csv` em conformidade com o CT-003.

- **Entregável:** executável C++ parametrizável via CLI emitindo arquivos CSV aderentes ao CT-003.

#### Sprint 4 (15/12/2026 a 21/12/2026) — Concluída

Registro detalhado: [sprint04.md](sprint04.md).

- **Objetivo:** implementar a plataforma orquestradora em Python segundo Arquitetura Hexagonal.

- **Backlog:**

  1. `[EP-04]` Implementar portas (`INs3SimulationRunner`, `IResultsRepository`, `IExperimentOrchestrator`) e adaptadores (`SubprocessNs3Adapter`, `FileSystemResultsAdapter`).

  2. `[EP-04]` Implementar a expansão de campanhas (`configs/campaigns/*.yaml`) em instâncias CT-001 e a geração de `metadata.json` (CT-002) com proteção contra sobrescrita (CA-005).

  3. `[EP-04]` Ampliar a suíte `pytest` cobrindo validação CT-001/CT-002/CT-003, reprodutibilidade SHA-256 (CA-002) e conservação de pacotes (CA-004).

- **Entregável:** orquestrador Python executando simulações ns-3 ponta a ponta com persistência validada.

#### Sprint 5 (22/12/2026 a 28/12/2026) — Concluída

Registro detalhado: [sprint05.md](sprint05.md).

- **Objetivo:** calibrar os cenários experimentais, executar testes degenerados e implementar o descarte de transiente (*warm-up*, Jain cap. 24 e 25).

- **Backlog:**

  1. `[EP-05]` Validar a topologia base (1 gateway, raio 2000 m / 6000 m em E-R, EU868 com 3 canais, payload 20 B).

  2. `[EP-05]` Executar os testes degenerados `D-SF12`, `D-SINGLE` (critério CA-003: PDR >= 0,99) e `D-NEAR`, verificar convergência do ADR, conservação CA-004 e isolamento energético 
  pós-*warm-up* ([ADR-003](adr/003-mitigacao-riscos-simulacao-lorawan.md)), além de aferir o tempo de CPU por execução (RNF-002).

  3. `[EP-05]` Implementar no domínio Python o filtro de descarte dos 600 s iniciais de *warm-up* (CA-006).

- **Entregável:** cenário base calibrado e validado para execução em escala.

#### Sprint 6 (29/12/2026 a 04/01/2027) — Concluída

Registro detalhado: [sprint06.md](sprint06.md).

- **Objetivo:** executar integralmente a matriz experimental definida no [ADR-002](adr/002-desenho-experimental.md) e em [main_factorial.yaml](../../configs/campaigns/main_factorial.yaml).

- **Backlog:**

  1. `[EP-05]` Executar o fatorial principal (5 densidades × 3 estratégias de SF × 2 períodos = 30 pontos) e os blocos complementares E-DC (5 pontos) e E-R (10 pontos).

  2. `[EP-05]` Rodar 30 replicações independentes por ponto (`RngSeed = 1`, `RngRun = 1..30`), totalizando 1350 execuções paralelizáveis.

  3. `[EP-05]` Consolidar e auditar a integridade dos diretórios em `data/raw/` (CT-002 e CT-003 completos).

- **Entregável:** base completa de dados brutos consolidados para todos os 45 pontos experimentais.

#### Sprint 7 (05/01/2027 a 11/01/2027) — Concluída

Registro detalhado: [sprint07.md](sprint07.md).

- **Objetivo:** implementar e executar o motor de cálculo de métricas e inferência estatística (Jain, caps. 12–15 e 22).

- **Backlog:**

  1. `[EP-06]` Implementar `MetricsCalculator` em `src/core/services/` computando PDR, *goodput*, atraso fim a fim, energia por pacote entregue, taxa de colisão, descartes por *duty cycle*, decomposição `SF7..SF12` e JFI global/3 coroas 3D.

  2. `[EP-06]` Implementar `StatisticalEngine` computando média, variância, IC 95% (*t*-Student) validado contra `scipy.stats.t.interval` (CA-007), quantis, ANOVA de três fatores e regressão log-linear de $H_1$.

  3. `[EP-06]` Aplicar testes *t* pareados (mesmo `RngRun`, $\alpha = 0{,}05$) para `ADR` × `RANDOM` (H2), `ADR` × `DISTANCE` (H2-DIST) e *duty cycle* ligado × desligado (H3), via `IAnalysisService` e CLI `analyze-campaign`.

- **Entregável:** `7` artefatos estatísticos consolidados e auditados em `data/processed/` com hashes SHA-256 verificados e backup comprimido `zstd`.

#### Sprint 8 (12/01/2027 a 18/01/2027) — Concluída

Registro detalhado: [sprint08.md](sprint08.md).

- **Objetivo:** produzir os gráficos vetoriais científicos (Jain, cap. 10), tabelas LaTeX programáticas e redigir a Seção 5 do Relatório Final.

- **Backlog:**

  1. `[EP-06]` Implementar `IPlotExporter`/`ITableExporter`, `SbcFigureGenerator` (`matplotlib` OO puro, 6 PDFs vetoriais determinísticos em alto contraste/escala de cinza), `LaTeXTableGenerator` (`tab03`, `tab04` em `booktabs`) e CLI `plot-campaign`.

  2. `[EP-07]` Estruturar `docs/trabalho/sbc-papers/relatorio-final/` (`build_paper.sh` para 14 páginas) integrando Figuras 1–8 e Tabelas 1–4.

  3. `[EP-07]` Atualizar a Seção 4 e redigir integralmente a Seção 5 confrontando evidências empíricas com `QP-01..QP-04` e hipóteses $H_1, H_2, H_3$.

- **Entregável:** `6` PDFs vetoriais determinísticos, `2` tabelas LaTeX e Relatório Final SBC compilando com `0` erros (`14` páginas com esqueleto da Seção 6).

#### Sprint 9 (19/01/2027 a 25/01/2027) — Concluída (`v1.0-final`)

Registro detalhado: [sprint09.md](sprint09.md).

- **Objetivo:** finalizar conclusões, revisar integralmente o artigo, entregar o Relatório Final de 14 páginas SBC, a apresentação Beamer de 20 minutos e congelar o repositório sob `v1.0-final`.

- **Itens executados:**

  1. `[EP-07]` Redação definitiva da Seção 6 (*Conclusões e Trabalhos Futuros*) e revisão nas 5 etapas (`guia_revisao.md`) de Abstract, Resumo e Seções 1–7 de `relatorio.tex`.

  2. `[EP-07]` Homologação em modo estrito (`STRICT_PAGES=1 ./build_paper.sh`): exatamente 14 páginas SBC, `0` citações/referências indefinidas, `0` avisos BibTeX, `0` `Overfull \hbox` e exportação com SHA-256.

  3. `[EP-07]` Construção e compilação da apresentação Beamer final de 20 minutos (`21` quadros, `aspectratio=169`, padrão UERJ, `0` `Overfull \hbox/\vbox`) e atualização do `.gitignore` (`.nav`/`.snm`/`.vrb`).

  4. `[EP-07]` Auditoria global (`./scripts/qa.sh` com `153` testes e `93,22%` de cobertura, cadeia `S6→S7→S8`, backups `zstd`, saneamento de `93` links legados → `0` quebrados), atualização documental e congelamento na tag `v1.0-final`.

- **Entregáveis:** [relatorio-final-2027-01-25.pdf](sbc-papers/entregas/relatorio-final-2027-01-25.pdf) (`14` páginas SBC), [apresentacao-final-2027-01-25.pdf](sbc-papers/entregas/apresentacao-final-2027-01-25.pdf) (`21` quadros) e repositório congelado sob `v1.0-final`.

## 4. Quadro Resumo de Marcos e Rastreabilidade

| Sprint | Período | Status | Foco Principal | Entregável / Marco |
| :---: | :---: | :---: | :--- | :--- |
| **Sprint 1** | 23/11 a 29/11/2026 | Concluída | Ambiente, ns-3.48 + `lorawan` 0.3.7, hexagonal, SBC | Ambiente homologado e esqueleto LaTeX |
| **Sprint 2** | 30/11 a 07/12/2026 | Concluída | SDD v1.0, contratos JSON Schema, proposta SBC | **Marco 1: Relatório Parcial (10 págs) — 08/12/2026** |
| **Sprint 3** | 08/12 a 14/12/2026 | Concluída | Extensões C++ (SOLID) e `MetricsTracker` | Binário ns-3 emitindo CT-003 |
| **Sprint 4** | 15/12 a 21/12/2026 | Concluída | Orquestrador Python hexagonal e testes | Pipeline ponta a ponta com CT-001/002/003 |
| **Sprint 5** | 22/12 a 28/12/2026 | Concluída | Calibração, testes degenerados e *warm-up* | Cenário base validado |
| **Sprint 6** | 29/12 a 04/01/2027 | Concluída | Execução da campanha fatorial (1350 runs) | Dados brutos consolidados (`data/raw/`) |
| **Sprint 7** | 05/01 a 11/01/2027 | Concluída | Estatística de Raj Jain (IC 95%, teste *t*, ANOVA) | `7` artefatos consolidados (`data/processed/`) |
| **Sprint 8** | 12/01 a 18/01/2027 | Concluída | Gráficos vetoriais SBC, tabelas LaTeX e Seção 5 | `6` PDFs + `2` `.tex` + `relatorio.pdf` |
| **Sprint 9** | 19/01 a 25/01/2027 | Concluída | Conclusões, auditoria 14 págs, Beamer 20 min e tag | **Marco 2: Relatório Final (14 págs) + Slides (21 quadros) — `v1.0-final`** |
