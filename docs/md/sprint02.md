# Sprint 2 — Especificação SDD, Contratos JSON Schema e Relatório Parcial (Marco 1)

- **Período:** 30/11/2026 a 07/12/2026
- **Status:** Concluída (tag `v0.2-proposta-parcial`)
- **Marco Atendido:** Marco 1 — Entrega do Relatório Parcial (exatamente 10 páginas SBC) em **08/12/2026**
- **Objetivo:** Publicar a especificação normativa SDD v1.0 com contratos de dados validados em JSON Schema e homologar o Relatório Parcial de 10 páginas no padrão SBC.
- **Insumos Herdados da Sprint 1:** [ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md), [ADR-002](../adr/002-desenho-experimental.md), [main_factorial.yaml](../../configs/campaigns/main_factorial.yaml) e [proposta.tex](../sbc-papers/proposta-parcial/proposta.tex) (Seções 1 e 2).

## 1. Resumo do Backlog e Entregáveis

| Tarefa | Épico | Escopo | Status |
| :--- | :---: | :--- | :---: |
| **2.1** | EP-02 | Publicação do SDD v1.0 e contratos JSON Schema CT-001, CT-002 e CT-003 com testes `pytest` | Concluída |
| **2.2** | EP-03 | Redação da Seção 3 de `proposta.tex` (estado da arte: 13 artigos IEEE e matriz comparativa) | Concluída |
| **2.3** | EP-03 | Redação da Seção 4 de `proposta.tex` (metodologia de Raj Jain, ADR-002 e equações) | Concluída |
| **2.4** | EP-03 | Diagramação vetorial TikZ das Figuras 1 (`topologia.tex`) e 2 (`arquitetura-hexagonal.tex`) | Concluída |
| **2.5** | EP-03 | Auditoria técnica/bibliográfica, calibração de exatamente 10 páginas e tag `v0.2-proposta-parcial` | Concluída |

**Entregáveis consolidados:** [sdd-lorawan.md](sdd-lorawan.md), esquemas JSON Schema CT-001..003 validados por 12 testes no `pytest`, e [relatorio-parcial-2026-12-08.pdf](../sbc-papers/entregas/relatorio-parcial-2026-12-08.pdf) (10 páginas exatas, 20 referências, 2 figuras TikZ).

---

## 2. [EP-02] Tarefa 2.1 — Documento SDD e Contratos de Dados (CT-001, CT-002, CT-003)

### 2.1 Refinamentos de Contrato em Relação ao Planejamento Inicial

A inspeção do módulo `lorawan` 0.3.7 e do [ADR-002](../adr/002-desenho-experimental.md) determinou três refinamentos incorporados aos contratos:

1. **Seis desfechos no CT-003:** `LoraPacketTracker` (`helper/lora-packet-tracker.h`) classifica recepções em cinco estados PHY (`RECEIVED`, `INTERFERED`, `UNDER_SENSITIVITY`, `NO_MORE_RECEIVERS`, `LOST_BECAUSE_TX`), aos quais se soma o desfecho MAC `DUTY_CYCLE_BLOCKED` (trace `CannotSendBecauseDutyCycle`, com `gateway_id = -1`).
2. **Granularidade por pacote e por nó:** o CT-003 divide-se em `packets.csv` (11 colunas, incluindo `packet_id`, `distance_m` e `tx_power_dbm`) e `nodes.csv` (6 colunas, incluindo `packets_generated` e `energy_j`) para viabilizar atraso, energia por pacote e JFI estratificado por distância.
3. **Alinhamento da campanha ao CT-001:** [main_factorial.yaml](../../configs/campaigns/main_factorial.yaml) foi reestruturado com `base_scenario` compatível com o CT-001 v1.0 e mapeamento explícito `path` de cada fator.

### 2.2 Artefatos Versionados

- Especificação normativa: [docs/md/sdd-lorawan.md](sdd-lorawan.md) (RF-001..009, RNF-001..007, DOM-01..04, CT-001..003, CA-001..007 e matriz de rastreabilidade).
- Esquemas JSON Schema (draft 2020-12):
  - [configs/schemas/ct-001-scenario.schema.json](../../configs/schemas/ct-001-scenario.schema.json)
  - [configs/schemas/ct-002-metadata.schema.json](../../configs/schemas/ct-002-metadata.schema.json)
  - [configs/schemas/ct-003-metrics.schema.json](../../configs/schemas/ct-003-metrics.schema.json)
- Instâncias e fixtures: [configs/default_scenario.yaml](../../configs/default_scenario.yaml), [configs/campaigns/main_factorial.yaml](../../configs/campaigns/main_factorial.yaml), [tests/fixtures/ct003_packets_sample.csv](../../tests/fixtures/ct003_packets_sample.csv).
- Suíte de testes de contrato: [tests/integration/test_config_contract.py](../../tests/integration/test_config_contract.py) (dependências `jsonschema`, `types-jsonschema` e `types-pyyaml` adicionadas em [pyproject.toml](../../pyproject.toml)).

### 2.3 Verificação e DoD

| Verificação | Procedimento | Resultado |
| :--- | :--- | :--- |
| Validade draft 2020-12 | `test_schemas_are_valid_draft_2020_12` | 3/3 esquemas aprovados |
| Instância de referência | `test_default_scenario_conforms_to_ct001` | Aprovado |
| Rejeição de inválidos | `test_invalid_scenarios_are_rejected` | 5/5 cenários inválidos rejeitados |
| Restrição cruzada CA-001 | `test_ca001_warmup_shorter_than_duration` | Aprovado (`warmup_seconds < duration_seconds`) |
| Cabeçalho CT-003 | `test_ct003_sample_header_matches_schema` | Ordem e nomes idênticos ao esquema |
| Suíte completa | `uv run pytest -q` | `12 passed` (100% de aprovação) |

- [x] SDD v1.0 e esquemas CT-001/CT-002/CT-003 versionados e validados.
- [x] `default_scenario.yaml` e `main_factorial.yaml` alinhados ao CT-001 v1.0.
- [x] Seção §3.4 do [plan.md](plan.md#34-contratos-de-dados-ct) referenciando normativamente o SDD.

---

## 3. [EP-03] Tarefa 2.2 — Seção 3 da Proposta (Revisão Bibliográfica)

A Seção 3 (`\label{sec:revisao}`) de [proposta.tex](../sbc-papers/proposta-parcial/proposta.tex) foi estruturada em cinco subseções (~2,5 páginas SBC), integrando 13 artigos especializados do IEEE Xplore catalogados em [referencias.bib](../sbc-papers/proposta-parcial/referencias.bib):

| Subseção | Escopo | Chaves BibTeX Integradas |
| :--- | :--- | :--- |
| **3.1** Camada Física e Modelagem no ns-3 | Modulação CSS, ToA, quase-ortogonalidade inter-SF, captura e canal | `9435570`, `9851311`, `magrin2017performance` |
| **3.2** Limites do ALOHA sob Alta Densidade | Saturação mMTC, colisões co-canal e impacto do *duty cycle* (1%) | `9042485`, `9148701`, `11206224`, `bor2016lora`, `adelantado2017understanding` |
| **3.3** Estratégias de Alocação de SF e ADR | Alocação geométrica, teoria dos jogos e dinâmica do ADR no Network Server | `9044872`, `10400320`, `9656523`, `9149174` |
| **3.4** Fronteiras Arquiteturais | Delimitação frente a multi-hop, relays, emulação Kubernetes e embarcados | `10978526`, `10498522`, `11726810`, `10616711` |
| **3.5** Síntese Comparativa e Lacuna | Tabela taxonômica (`tab:sintese`) fundamentando o desenho fatorial | Síntese consolidada |

### Critérios de Aceitação (DoD)

- [x] 13 artigos IEEE Xplore incorporados a `referencias.bib` sob chaves numéricas padronizadas.
- [x] Subseções 3.1 a 3.5 e Tabela comparativa integradas em `proposta.tex` sem citações indefinidas.

---

## 4. [EP-03] Tarefa 2.3 — Seção 4 da Proposta (Metodologia de Raj Jain)

A Seção 4 (`\label{sec:metodologia}`) de [proposta.tex](../sbc-papers/proposta-parcial/proposta.tex) formaliza a metodologia experimental em conformidade com os passos sistemáticos de Raj Jain (`jain1991art`), o [ADR-002](../adr/002-desenho-experimental.md) e o [sdd-lorawan.md](sdd-lorawan.md):

| Subseção | Conteúdo Formalizado | Fonte Normativa |
| :--- | :--- | :--- |
| **4.1** Modelo, Arquitetura e Parâmetros Fixos | Topologia estrela (1 GW, disco de raio *R*), ns-3.48 / `lorawan` 0.3.7, tabela de parâmetros fixos (`tab:parametros_fixos`) e contratos CT-001/002/003 | [ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md), [sdd-lorawan.md](sdd-lorawan.md) |
| **4.2** Desenho Experimental e Fatores | Fatorial 5 × 3 × 2 (30 pontos) + E-DC (5 pontos) + E-R (10 pontos) = 45 pontos; testes degenerados | [ADR-002](../adr/002-desenho-experimental.md), [main_factorial.yaml](../../configs/campaigns/main_factorial.yaml) |
| **4.3** Formulação das Métricas | Equações formais: HB (PDR, *Goodput*), LB (Taxa de Colisão, Atraso Médio, Energia/Pacote, Descartes *Duty Cycle*) e Equidade (JFI) | [plan.md §5.1](plan.md#51-seleção-sistemática-de-métricas), [sdd-lorawan.md §4](sdd-lorawan.md#4-modelo-de-domínio) |
| **4.4** Tratamento Estatístico e Reprodutibilidade | Descarte de *warm-up* (600 s), 30 replicações (`RngSeed = 1`, `RngRun = 1..30`), IC 95% (*t*-Student, $t_{29;\,0{,}975} \approx 2{,}045$) e testes *t* pareados ($\alpha = 0{,}05$) | [sdd-lorawan.md §6](sdd-lorawan.md#6-critérios-de-aceitação) (CA-006, CA-007) |

### Critérios de Aceitação (DoD)

- [x] Subseções 4.1 a 4.4 com tabela de parâmetros fixos e equações de métricas/IC 95% integradas em `proposta.tex`.
- [x] Rastreabilidade explícita a CT-001, CT-002, CT-003 e às hipóteses H1–H3.

---

## 5. [EP-03] Tarefa 2.4 — Figuras Vetoriais em TikZ

Foram criadas e integradas via `\input{...}` duas figuras vetoriais monocromáticas de alto contraste (compatíveis com impressão P&B no padrão SBC):

- **Figura 1 — Topologia LoRaWAN:** [figures/topologia.tex](../sbc-papers/proposta-parcial/figures/topologia.tex) (`\label{fig:topologia}`), inserida na Seção 1. Ilustra a célula estrela-de-estrelas, anéis concêntricos SF7–SF12, enlaces *uplink* ALOHA (EU868), Gateway central e *backhaul* IP até o Network Server com ADR.
- **Figura 2 — Arquitetura Hexagonal:** [figures/arquitetura-hexagonal.tex](../sbc-papers/proposta-parcial/figures/arquitetura-hexagonal.tex) (`\label{fig:arquitetura}`), inserida na Seção 4. Representa o núcleo de domínio (`Core`), portas *driving* e *driven* (DIP), adaptadores concretos (`SubprocessNs3Adapter`, `FileSystemResultsAdapter`), motor ns-3.48 e o fluxo dos contratos CT-001, CT-002 e CT-003.

### Critérios de Aceitação (DoD)

- [x] Figuras implementadas em TikZ vetorial puro (sem bitmaps) com contraste adequado em tons de cinza.
- [x] Referências cruzadas `\ref{fig:topologia}` e `\ref{fig:arquitetura}` resolvidas sem avisos.

---

## 6. [EP-03] Tarefa 2.5 — Revisão Final, Calibração de 10 Páginas e Homologação

### 6.1 Auditoria Técnica e Bibliográfica Aplicada

1. **Correções técnicas PHY/MAC em `proposta.tex`:**
   - Relação de *Time-on-Air* entre SF12 e SF7 corrigida para ~25× (payload 20 B + cabeçalho 13 B a 125 kHz: ~72 ms em SF7 vs. ~1,8 s em SF12).
   - Substituição de menção incorreta a "despolarização" por degradação da relação SINR inter-SF (modulação CSS).
   - Alinhamento da Seção 1 à arquitetura real (`ISpreadingFactorAllocationStrategy`, isolamento de *duty cycle* e `MetricsTracker`) e remoção de todos os *placeholders*.
   - Sincronização de `abstract` e `resumo` ao fatorial completo 5 × 3 × 2 + E-DC + E-R.
2. **Integridade bibliográfica (20 referências biunívocas em `referencias.bib`):**
   - 13 artigos IEEE Xplore: `9044872`, `10400320`, `9656523`, `9042485`, `9149174`, `9148701`, `9435570`, `9851311`, `11206224`, `10498522`, `10978526`, `11726810`, `10616711`.
   - 7 obras clássicas e normativas: `jain1991art`, `stallings2005wireless`, `tanenbaum2021redes`, `magrin2017performance`, `adelantado2017understanding`, `bor2016lora`, `lorawan_spec_v103`.
3. **Automação de auditoria em [build_paper.sh](../sbc-papers/proposta-parcial/build_paper.sh):** validação automática de citações/referências indefinidas, avisos BibTeX, contagem de *overfull hbox* e modo estrito `STRICT_PAGES=1` exigindo exatamente 10 páginas.

### 6.2 Comandos de Homologação e Empacotamento

```bash
cd docs/sbc-papers/proposta-parcial
STRICT_PAGES=1 ./build_paper.sh
pdfinfo ../entregas/relatorio-parcial-2026-12-08.pdf | grep Pages
```

### 6.3 Matriz de Homologação Final e DoD

| Item Verificado | Procedimento | Resultado |
| :--- | :--- | :--- |
| Contagem estrita de páginas | `STRICT_PAGES=1 ./build_paper.sh` | `Pages: 10`, código de saída `0` |
| Citações e referências cruzadas | Verificação automática em `proposta.log` | Zero citações ou referências indefinidas |
| Integridade BibTeX | `grep -c "^@" referencias.bib` e `proposta.blg` | 20 entradas ativas, zero erros |
| Artefato de entrega | `docs/sbc-papers/entregas/relatorio-parcial-2026-12-08.pdf` | Íntegro e byte-idêntico a `proposta.pdf` |
| Versionamento do Marco 1 | `git tag -l "v0.2*"` | Tag anotada `v0.2-proposta-parcial` criada |

- [x] **[EP-02]** SDD v1.0 e esquemas CT-001/002/003 validados por 12 testes no `pytest`.
- [x] **[EP-03]** Seções 1 a 4 redigidas e Figuras 1 e 2 em TikZ integradas.
- [x] **[EP-03]** `STRICT_PAGES=1 ./build_paper.sh` aprovado com exatamente 10 páginas e 20 referências.
- [x] **[EP-03]** Entrega arquivada em [relatorio-parcial-2026-12-08.pdf](../sbc-papers/entregas/relatorio-parcial-2026-12-08.pdf) e congelada na tag `v0.2-proposta-parcial`.

---

## 7. Fechamento da Sprint 2 e Próximos Passos

Com a homologação da tag `v0.2-proposta-parcial`, o **Marco 1 (08/12/2026)** foi concluído. A **Sprint 3 (08/12 a 14/12/2026)** inicia a Fase 2 ([backlog.md](backlog.md)) com o desenvolvimento em C++ no ns-3.48:

1. Cenário CLI parametrizado pelo contrato CT-001.
2. Interface polimórfica `ISpreadingFactorAllocationStrategy` (`RANDOM`, `DISTANCE`, `ADR`, `FIXED_SF12`) e `DutyCycleEnforcer`.
3. `MetricsTracker` emitindo `packets.csv` e `nodes.csv` aderentes ao esquema CT-003.

## Referências Técnicas

- Módulo `lorawan` (ns-3): <https://github.com/signetlabdei/lorawan>
- Documentação ns-3: <https://www.nsnam.org/documentation/>
- Especificação JSON Schema (draft 2020-12): <https://json-schema.org/specification>
- Documentação TikZ / PGF: <https://tikz.dev/>
