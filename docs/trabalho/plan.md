# Planejamento Estratégico e Arquitetural: Avaliação de Desempenho de Redes LoRaWAN no ns-3

Este documento estabelece o planejamento estratégico, metodológico e de engenharia de software do projeto prático da disciplina **Redes de Computadores Sem Fio** (2026/2, Prof. Marcelo Rubinstein), do Programa de Pós-Graduação em Engenharia Eletrônica (PEL/DETEL/FEN) da Universidade do Estado do Rio de Janeiro (UERJ).

O projeto avalia o desempenho e a escalabilidade de redes LoRaWAN Classe A integrando simulação de eventos discretos em C++ (ns-3.48), plataforma orquestradora e analítica em Python (Arquitetura Hexagonal), governança por especificação (*Specification-Driven Development* — SDD) e análise estatística segundo Raj Jain.

## 1. Requisitos Normativos da Disciplina (`trcsf26-2v1.pdf`)

A análise das diretrizes formais estabelece as seguintes restrições obrigatórias:

- **Modalidade:** trabalho individual obrigatório.
- **Escopo temático:** avaliação de desempenho por simulação em ns-2 ou ns-3, enquadrado na categoria autorizada "Outros" com foco em redes LPWAN (LoRaWAN).
- **Marco 1 — Proposta / Relatório Parcial (08/12/2026):**
  - Extensão obrigatória: **exatamente 10 páginas** no padrão da Sociedade Brasileira de Computação (SBC).
  - Conteúdo: introdução contextualizada, problema de pesquisa, levantamento e discussão das soluções, metodologia proposta de avaliação de desempenho e referências bibliográficas.
- **Marco 2 — Relatório Final (25/01/2027):**
  - Extensão obrigatória: **exatamente 14 páginas** no padrão SBC.
  - Conteúdo: elementos consolidados da proposta acrescidos da avaliação experimental efetivamente executada (gráficos, tabelas e análise estatística) e conclusão técnica.

## 2. Alinhamento Tecnológico: LoRaWAN e ns-3

O protocolo LoRaWAN opera em faixas ISM sub-GHz (868 MHz na Europa; 915 MHz nas Américas), combinando modulação *Chirp Spread Spectrum* (CSS) na camada física com topologia estrela-de-estrelas na camada MAC. Dispositivos finais (*End Devices*) comunicam-se em salto único com *gateways*, que encaminham os quadros brutos ao *Network Server* central.

### 2.1 Capacidades Nativas do Módulo `lorawan` 0.3.7 no ns-3.48

Conforme fixado pelo [ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md), utiliza-se o módulo aberto `lorawan` v0.3.7 (SignetLab/DEI, Universidade de Pádua) sobre o ns-3.48, que provê nativamente:

- Camada física LoRa com receptores multicanal, matriz de sensibilidade por SF (SF7 a SF12), interferência co-canal, quase-ortogonalidade inter-SF e efeito de captura.
- Modelos de propagação log-distância e sombreamento correlacionado para cenários urbanos e suburbanos.
- Camada MAC Classe A com janelas de recepção RX1 e RX2 e controle regulatório de *duty cycle* por sub-banda (`SubBand`).
- Helpers de alocação de SF (`SetSpreadingFactorsGivenDistribution`, `SetSpreadingFactorsUp`) e adaptação dinâmica (`AdrComponent`).

### 2.2 Componentes Implementados pelo Projeto

Conforme especificado no [ADR-002](../adr/002-desenho-experimental.md) e no [sdd-lorawan.md](sdd-lorawan.md), o projeto desenvolve:

1. **Polimorfismo de alocação de SF:** encapsulamento das políticas `RANDOM`, `DISTANCE`, `ADR` e `FIXED_SF12` sob a interface `ISpreadingFactorAllocationStrategy`, distinguindo explicitamente alocação estática por orçamento de enlace (`DISTANCE`) de ADR dinâmico (`ADR`).
2. **Instrumentação do *duty cycle* regulatório:** camada `DutyCycleEnforcer` para configurar a ativação/desativação do limite de 1% (experimento E-DC) e distinguir adiamentos na MAC de descartes efetivos `DUTY_CYCLE_BLOCKED` ([ADR-003](../adr/003-mitigacao-riscos-simulacao-lorawan.md)).
3. **Instrumentação desacoplada de métricas (`MetricsTracker`):** captura via callbacks PHY/MAC e exportação padronizada em CSV (`packets.csv` e `nodes.csv`, contrato CT-003).
4. **Plataforma Python hexagonal:** orquestração paralela de campanhas, validação de contratos JSON Schema, descarte de *warm-up*, inferência estatística e geração de figuras SBC.

*Nota de escopo:* modelagem de Classes B/C e múltiplos gateways permanecem fora do escopo das campanhas experimentais (trabalhos futuros).

## 3. Governança por Especificação (SDD)

A referência técnica normativa do projeto reside em [sdd-lorawan.md](sdd-lorawan.md), estabelecendo requisitos, domínio, contratos e critérios de aceitação antes da implementação de código.

### 3.1 Convenções de Rastreabilidade

- `RF`: Requisito Funcional.
- `RNF`: Requisito Não Funcional.
- `DOM`: Elemento do Modelo de Domínio.
- `CT`: Contrato de Dados e Integração.
- `CA`: Critério de Aceitação.
- `ADR`: *Architecture Decision Record*.

### 3.2 Requisitos Funcionais Centrais

Resumo dos requisitos base (catálogo completo `RF-001` a `RF-009` em [sdd-lorawan.md §2](sdd-lorawan.md#2-requisitos-funcionais)):

- **RF-001 (Topologia LPWAN):** configurar 1..*M* gateways e *N* dispositivos em disco bidimensional de raio parametrizável entre 0,1 e 10 km.
- **RF-002 (Camada Física LoRa):** parametrizar SF7–SF12, largura de banda 125 kHz (v1.0), 3 canais EU868 e potência de transmissão.
- **RF-003 (Controle Estocástico):** executar com `RngSeed` e `RngRun` explícitos para reprodutibilidade matemática.
- **RF-004 (Instrumentação MAC/PHY):** registrar transmissões e os seis desfechos padronizados (`SUCCESS`, `COLLISION`, `UNDER_SENSITIVITY`, `NO_MORE_RECEIVERS`, `GW_TX_BUSY` e `DUTY_CYCLE_BLOCKED`).
- **RF-005 (Exportação Estruturada):** persistir cada execução em diretório isolado com `metadata.json` (CT-002), `packets.csv` e `nodes.csv` (CT-003).

### 3.3 Modelo de Domínio (DDD)

Conforme [sdd-lorawan.md §4](sdd-lorawan.md#4-modelo-de-domínio):

- **Entidades (`DOM-01`):** `EndDeviceNode`, `GatewayNode`, `NetworkServer` e `SimulationRun`.
- **Objetos de Valor (`DOM-02`):** `LoraCoordinates`, `SpreadingFactor` (SF7..SF12), `BandwidthHz`, `TransmissionPowerDbm`, `PacketStatus` (6 valores), `SfStrategy` (4 valores) e `ConfidenceInterval`.
- **Agregado (`DOM-03`):** `LoraCellAggregate`.
- **Serviços de Domínio (`DOM-04`):** `MetricsCalculator` e `StatisticalEngine`.

### 3.4 Contratos de Dados (CT)

A fronteira entre o orquestrador Python e o motor C++ é regida por três contratos em JSON Schema draft 2020-12 (definição normativa em [sdd-lorawan.md §5](sdd-lorawan.md#5-contratos-de-dados)):

- **CT-001 ([ct-001-scenario.schema.json](../../configs/schemas/ct-001-scenario.schema.json)):** parâmetros de uma execução única (`scenario_id`, `duration_seconds`, `warmup_seconds`, `topology`, `lora_settings`, `traffic`, `stochastic`).
- **CT-002 ([ct-002-metadata.schema.json](../../configs/schemas/ct-002-metadata.schema.json)):** metadados de proveniência (`rng_seed`, `rng_run`, versões ns-3/lorawan, commit Git, `scenario_sha256`, timestamps e `exit_code`).
- **CT-003 ([ct-003-metrics.schema.json](../../configs/schemas/ct-003-metrics.schema.json)):** esquema tabular de `packets.csv` (11 colunas) e `nodes.csv` (6 colunas).

## 4. Arquitetura de Software

A solução divide-se em dois macrocomponentes conectados exclusivamente pelos contratos CT-001, CT-002 e CT-003: o núcleo de simulação em C++ (`sim-ns3/`) e a plataforma Python (`src/`).

### 4.1 Arquitetura Hexagonal na Plataforma Python

- **Domínio Central (`src/core/`):** regras de cálculo de métricas (PDR, vazão útil, atraso, energia por pacote entregue, taxa de colisão, descartes por *duty cycle* e JFI) e inferência estatística (média, variância, IC 95% *t*-Student e teste *t* pareado), sem dependências de sistema operacional ou E/S (RNF-007).
- **Portas de Entrada (`src/ports/driving/`):** `IExperimentOrchestrator` (execução de campanhas) e `IAnalysisService` (análise estatística e geração de figuras SBC).
- **Portas de Saída (`src/ports/driven/`):** `INs3SimulationRunner` (invocação do simulador) e `IResultsRepository` (leitura e persistência imutável de CSV/JSON).
- **Adaptadores (`src/adapters/`):** CLI de entrada, `SubprocessNs3Adapter` (execução desacoplada do binário ns-3), `FileSystemResultsAdapter` (persistência sem sobrescrita) e gerador de figuras SBC (`matplotlib`/`seaborn`).

### 4.2 Diretrizes de SOLID e Clean Code no Núcleo C++

- **SRP:** separação estrita entre configuração de cenário, alocação de SF (`ISpreadingFactorAllocationStrategy`), instrumentação de *duty cycle* (`DutyCycleEnforcer`) e rastreamento de eventos (`MetricsTracker`).
- **OCP:** adição de novas políticas de SF sem alteração do código do cenário principal.
- **DIP:** dependência de abstrações para estratégias de alocação e modelos de propagação do ns-3.
- **Clean Code:** funções curtas (< 20 linhas), gerenciamento de memória via ponteiros inteligentes (`ns3::Ptr` / `std::shared_ptr`), compilação sem warnings no perfil `optimized` e formatação compatível com `.clang-format` do ns-3 (RNF-004).

## 5. Metodologia de Avaliação de Desempenho (Raj Jain)

### 5.1 Seleção Sistemática de Métricas

- **HB (*Higher is Better*):**
  - **Taxa de Entrega de Pacotes (PDR):** razão entre pacotes recebidos com sucesso no gateway e pacotes transmitidos.
  - **Vazão Efetiva Útil (*Goodput*):** taxa agregada de bits úteis entregues por segundo em regime permanente.
- **LB (*Lower is Better*):**
  - **Atraso Médio Fim a Fim:** intervalo entre o início da transmissão no nó e a recepção no gateway.
  - **Consumo de Energia por Pacote Entregue (J/pacote):** energia total dissipada pelos nós dividida pelos pacotes recebidos com sucesso.
  - **Taxa de Colisão Co-canal:** proporção de transmissões perdidas por interferência (`COLLISION`).
  - **Descartes por *Duty Cycle*:** proporção de pacotes bloqueados na MAC pelo limite regulatório de 1% (`DUTY_CYCLE_BLOCKED`).
- **Equidade:**
  - ***Jain's Fairness Index* (JFI):** equidade de PDR entre nós estratificados pela distância ao gateway.

### 5.2 Desenho Experimental e Controle Estatístico ([ADR-002](../adr/002-desenho-experimental.md))

- **Fatorial Completo Principal (5 × 3 × 2 = 30 pontos):**
  - Fator A (Densidade): 100, 250, 500, 1000, 2000 dispositivos.
  - Fator B (Estratégia de SF): `RANDOM`, `DISTANCE`, `ADR`.
  - Fator C (Período de envio): 60 s, 600 s.
  - Fixos: raio 2000 m, 1 gateway, EU868 (3 canais, BW 125 kHz), payload 20 B, *duty cycle* 1% habilitado.
- **Experimentos Complementares (15 pontos):**
  - **E-DC (5 pontos):** *duty cycle* desabilitado, `ADR`, 60 s, para todos os níveis de A.
  - **E-R (10 pontos):** raio 6000 m, `DISTANCE` e `ADR`, 600 s, para todos os níveis de A.
- **Testes Degenerados (Jain, cap. 25):** `D-SF12` (100 nós, `FIXED_SF12`), `D-SINGLE` (1 nó, PDR >= 0,99) e `D-NEAR` (5 nós a 100 m).
- **Transiente e Replicações:** 4200 s totais = 600 s de *warm-up* descartado + 3600 s de medição; `RngSeed = 1`, `RngRun = 1..30` (30 replicações por ponto → **1350 execuções**); IC 95% (*t*-Student) e teste *t* pareado ($\alpha = 0{,}05$) para `ADR` × `RANDOM` (H2) e *duty cycle* ligado × desligado (H3).

## 6. Planejamento Editorial dos Relatórios SBC

### 6.1 Proposta Parcial (10 Páginas — Entregue na Sprint 2)

| Seção do Artigo SBC | Conteúdo Principal | Meta de Páginas |
| :--- | :--- | :---: |
| Cabeçalho & Resumo/Abstract | Título, autor, afiliação UERJ/PEL, resumo e palavras-chave | 0,5 |
| 1. Introdução e Justificativa | Cenário LPWAN/IoT, modulação LoRa, arquitetura e Figura 1 | 1,5 |
| 2. O Problema de Pesquisa | Escalabilidade ALOHA, colisões, quase-ortogonalidade, QPs e hipóteses | 1,5 |
| 3. Revisão Bibliográfica e Soluções | Estado da arte (13 artigos IEEE + clássicos) e síntese taxonômica | 2,5 |
| 4. Metodologia de Avaliação Proposta | Modelo ns-3, fatorial ADR-002, métricas de Jain, Figura 2 e estatística | 2,5 |
| 5. Referências Bibliográficas | 20 referências formatadas estritamente no estilo `sbc.bst` | 1,5 |
| **Total Obrigatório** | — | **10,0** |

### 6.2 Relatório Final (14 Páginas — Entrega em 25/01/2027)

| Seção do Artigo SBC | Conteúdo Principal | Meta de Páginas |
| :--- | :--- | :---: |
| Cabeçalho & Resumo/Abstract | Resumo atualizado com os principais achados quantitativos | 0,5 |
| 1. Introdução | Contextualização consolidada e objetivos | 1,5 |
| 2. O Problema de Pesquisa | Formulação rigorosa e hipóteses experimentais testadas | 1,0 |
| 3. Trabalhos Relacionados | Síntese comparativa da literatura | 2,0 |
| 4. Arquitetura e Modelo Experimental | Modelo ns-3, extensões C++, plataforma Python, ambiente híbrido (`i7-1355U` 2P+8E, [nota.md](nota.md)) e SDD | 2,0 |
| 5. Avaliação de Desempenho e Resultados | Gráficos, tabelas, IC 95%, testes *t* pareados e análise crítica | 4,5 |
| 6. Conclusões e Trabalhos Futuros | Síntese das contribuições, limitações e diretrizes de dimensionamento | 1,0 |
| 7. Referências Bibliográficas | Referências consolidadas no estilo `sbc.bst` | 1,5 |
| **Total Obrigatório** | — | **14,0** |

## 7. Roteiro de Execução (Alinhado às 9 Sprints)

```text
[Etapa 1: Ambiente, ADRs e Esqueleto SBC (Sprint 1)]
                        │
                        ▼
[Etapa 2: SDD, Contratos e Proposta 10 págs (Sprint 2)] ──► Marco 1 (08/12/2026)
                        │
                        ▼
[Etapa 3: Implementação C++ e Python Hexagonal (Sprints 3–4)]
                        │
                        ▼
[Etapa 4: Calibração, Campanhas e Estatística (Sprints 5–7)]
                        │
                        ▼
[Etapa 5: Gráficos e Relatório Final 14 págs (Sprints 8–9)] ──► Marco 2 (25/01/2027)
```

1. **Etapa 1 — Infraestrutura e Base (Sprint 1, concluída):** provisionamento do ambiente Ubuntu/Python (`uv`), compilação e validação do ns-3.48 + `lorawan` 0.3.7, criação da estrutura hexagonal, registro dos ADRs 001 e 002 e esqueleto SBC (`proposta.tex`, `sbc-template.sty`, `sbc.bst`).
2. **Etapa 2 — Especificação SDD e Marco 1 (Sprint 2, concluída — tag `v0.2-proposta-parcial`):** publicação do [sdd-lorawan.md](sdd-lorawan.md), esquemas JSON Schema CT-001/002/003 com 12 testes no `pytest`, figuras TikZ e fechamento do Relatório Parcial de 10 páginas ([relatorio-parcial-2026-12-08.pdf](../sbc-papers/entregas/relatorio-parcial-2026-12-08.pdf)).
3. **Etapa 3 — Engenharia de Software C++ e Python (Sprints 3–4):** implementação das estratégias polimórficas de SF, instrumentação do *duty cycle*, `MetricsTracker` (CT-003), adaptadores Python (`SubprocessNs3Adapter`, `FileSystemResultsAdapter`) e orquestrador de campanhas com validação de contratos.
4. **Etapa 4 — Experimentação e Inferência Estatística (Sprints 5–7):** testes degenerados (`D-SF12`, `D-SINGLE`, `D-NEAR`), validação do *warm-up* de 600 s, execução paralela das 1350 simulações (`main_factorial.yaml`), cálculo de métricas HB/LB/JFI, IC 95% e testes *t* pareados.
5. **Etapa 5 — Visualização e Marco 2 (Sprints 8–9):** geração de figuras vetoriais de publicação, redação da análise experimental e conclusões, auditoria estrita de 14 páginas SBC e congelamento sob a tag `v1.0-final`.

## 8. Matriz de Riscos Técnicos e Mitigações

| Risco Técnico | Impacto | Mitigação | Status |
| :--- | :---: | :--- | :---: |
| Incompatibilidade de API entre módulo `lorawan` e versão do ns-3 | Alto | Fixar ns-3.48 + `lorawan` 0.3.7 com patches documentados e validação via `./test.py -s lorawan` ([ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md)). | Mitigado |
| Tempo elevado de CPU para 1350 execuções (até 2000 nós) em CPU móvel híbrida (2P+8E, 15 W) | Médio | Compilar o ns-3 no perfil `optimized` (`AVX2`/`FMA`), paralelizar processos via `ProcessPoolExecutor` com memória $O(\text{max\_workers})$, despacho LPT anti-*straggler* e *pool* alinhado aos núcleos físicos (`--workers 0`, [nota.md](nota.md)). | Mitigado em código (S4); aferição (S5–S6) |
| Subestimação de colisões ou erro de conservação de pacotes | Alto | Validar o modelo físico com testes degenerados (Jain, cap. 25) e checagem automática de conservação (CA-003, CA-004). | Planejado (S4–S5) |
| Não convergência do ADR (`HistoryRange = 20`) ou dupla contagem de adiamentos do *duty cycle* | Alto | Calibrar janela temporal/ADR, distinguir adiamento de descarte efetivo na MAC e isolar energia pós-*warm-up* conforme [ADR-003](../adr/003-mitigacao-riscos-simulacao-lorawan.md). | Planejado (S3–S5) |
| Desvio de formatação ou estouro do limite de páginas SBC | Médio | Utilizar `sbc-template.sty`/`sbc.bst` desde o início e validar automaticamente com `STRICT_PAGES=1 ./build_paper.sh`. | Mitigado (Marco 1) |
