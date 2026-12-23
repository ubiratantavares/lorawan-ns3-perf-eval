# SDD — Avaliação de Desempenho de Redes LoRaWAN no ns-3

- **Versão:** 1.0 (Sprint 2, 2026-12)
- **Fontes:** [plan.md](plan.md), [backlog.md](backlog.md), [ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md), [ADR-002](../adr/002-desenho-experimental.md), [ADR-003](../adr/003-mitigacao-riscos-simulacao-lorawan.md), [ADR-004](../adr/004-ambiente-build-cmake-e-ponte-scratch.md)
- **Convenções:** `RF` (Requisito Funcional), `RNF` (Requisito Não Funcional), `DOM` (Elemento de Domínio), `CT` (Contrato de Dados), `CA` (Critério de Aceitação), `ADR` (Decisão Arquitetural)

## 1. Escopo

Avaliar, por simulação de eventos discretos no **ns-3.48** com o módulo **`lorawan` 0.3.7**, o impacto da densidade de dispositivos, da estratégia de alocação de *Spreading Factor* (SF), da carga oferecida e do *duty cycle* regulatório sobre PDR, vazão útil, atraso, consumo energético por pacote entregue, taxa de colisão co-canal, descartes por *duty cycle* e equidade (JFI) em uma célula LoRaWAN Classe A (banda EU868).

Operação em Classes B/C e topologias com múltiplos gateways estão fora do escopo das campanhas experimentais.

## 2. Requisitos Funcionais

| ID | Requisito | Origem |
| :--- | :--- | :--- |
| **RF-001** | Configurar 1..*M* gateways e *N* dispositivos finais distribuídos uniformemente em disco de raio entre 0,1 e 10 km. | [plan.md §3.2](plan.md#32-requisitos-funcionais-centrais) |
| **RF-002** | Parametrizar a camada física LoRa: SF7–SF12, largura de banda 125 kHz (v1.0), 3 canais EU868 e potência de transmissão. | [plan.md §3.2](plan.md#32-requisitos-funcionais-centrais) |
| **RF-003** | Executar simulações com `RngSeed` e `RngRun` explícitos, garantindo reprodutibilidade estocástica. | [plan.md §3.2](plan.md#32-requisitos-funcionais-centrais) |
| **RF-004** | Registrar transmissões e os seis desfechos: `SUCCESS`, `COLLISION`, `UNDER_SENSITIVITY`, `NO_MORE_RECEIVERS`, `GW_TX_BUSY` e `DUTY_CYCLE_BLOCKED`. | [plan.md §3.2](plan.md#32-requisitos-funcionais-centrais), [sprint02.md](sprint02.md) |
| **RF-005** | Exportar cada execução para `data/raw/<campaign_id>/<scenario_id>/` com `metadata.json` (CT-002), `packets.csv` e `nodes.csv` (CT-003). | [plan.md §3.2](plan.md#32-requisitos-funcionais-centrais) |
| **RF-006** | Suportar as estratégias de SF `RANDOM`, `DISTANCE`, `ADR` e `FIXED_SF12` sob a interface `ISpreadingFactorAllocationStrategy`. | [ADR-002](../adr/002-desenho-experimental.md) |
| **RF-007** | Habilitar ou desabilitar o *duty cycle* regulatório (1% por sub-banda) por cenário. | [ADR-002](../adr/002-desenho-experimental.md) |
| **RF-008** | Expandir arquivos de campanha (`configs/campaigns/*.yaml`) em instâncias CT-001 e executá-las em paralelo com despacho LPT (*Longest Processing Time first*) e dimensionamento ciente de núcleos físicos (`--workers 0`). | [backlog.md](backlog.md) (S4/S6), [nota.md](nota.md) |
| **RF-009** | Descartar o período de *warm-up* calibrado (`warmup_seconds = 3000`, `duration_seconds = 6600`, $T_{\text{eff}} = 3600\text{ s}$ com `adrHistoryRange = 4`), computar métricas por execução, intervalos de confiança de 95% por ponto e testes *t* pareados. | [ADR-002](../adr/002-desenho-experimental.md), [ADR-003](../adr/003-mitigacao-riscos-simulacao-lorawan.md) |

## 3. Requisitos Não Funcionais

| ID | Categoria | Requisito |
| :--- | :--- | :--- |
| **RNF-001** | Reprodutibilidade | Mesmo CT-001 (incluindo `rng_seed`/`rng_run`) e mesmo commit Git produzem `packets.csv` byte-idêntico, independentemente de `--workers` ou de escalonamento entre P-cores e E-cores (`x86_64`). |
| **RNF-002** | Desempenho | A campanha completa (1350 execuções) deve ser paralelizável em processos independentes com memória $O(\text{max\_workers})$, despacho LPT anti-*straggler* e dimensionamento por núcleos físicos ([nota.md](nota.md)); `wall_clock_s` (`CT-002`) é aferido empiricamente na Sprint 5. |
| **RNF-003** | Qualidade Python | `ruff check`, `ruff format --check` e `mypy --strict` sem erros em `src/`; cobertura >= 80% via `pytest` (`scripts/qa.sh`). |
| **RNF-004** | Qualidade C++ | Compilação sem warnings no perfil `optimized`, estilo `.clang-format` do ns-3 e funções concisas (< 20 linhas). |
| **RNF-005** | Portabilidade | Ubuntu 22.04/24.04 LTS, ns-3.48, `lorawan` 0.3.7 e Python >= 3.14 ([ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md)). |
| **RNF-006** | Rastreabilidade | Artefatos e commits referenciam explicitamente IDs `RF`, `RNF`, `DOM`, `CT`, `CA` e `ADR`. |
| **RNF-007** | Isolamento | O núcleo de domínio (`src/core`) não importa `os`, `subprocess` nem bibliotecas de E/S. |

## 4. Modelo de Domínio

| ID | Categoria | Elementos |
| :--- | :--- | :--- |
| **DOM-01** | Entidades | `EndDeviceNode` (id, coordenadas, SF inicial/final, energia), `GatewayNode` (id, coordenadas, demoduladores), `NetworkServer` (deduplicação, ADR), `SimulationRun` (CT-001 + CT-002 + CT-003). |
| **DOM-02** | Objetos de Valor | `LoraCoordinates`, `SpreadingFactor` (SF7..SF12), `BandwidthHz`, `TransmissionPowerDbm`, `PacketStatus` (6 valores), `SfStrategy` (4 valores), `ConfidenceInterval`. |
| **DOM-03** | Agregado | `LoraCellAggregate` (gateways e dispositivos finais pertencentes a uma célula). |
| **DOM-04** | Serviços de Domínio | `WarmupFilter` (projeção estacionária CA-006), `LoraToaCalculator` (modelo analítico CSS `PL = app_payload + 9 B`), `CalibrationAuditor` (CA-003, convergência ADR), `MetricsCalculator` (PDR, vazão útil, atraso, energia por pacote, colisão, descartes de *duty cycle*, JFI) e `StatisticalEngine` (média, variância, IC 95% *t*-Student, teste *t* pareado). |

## 5. Contratos de Dados

| ID | Artefato | Esquema (JSON Schema draft 2020-12) | Produtor → Consumidor |
| :--- | :--- | :--- | :--- |
| **CT-001** | Cenário (YAML/JSON) | [ct-001-scenario.schema.json](../../configs/schemas/ct-001-scenario.schema.json) | Orquestrador Python → ns-3 (via CLI) |
| **CT-002** | `metadata.json` | [ct-002-metadata.schema.json](../../configs/schemas/ct-002-metadata.schema.json) | `SubprocessNs3Adapter` → Repositório |
| **CT-003** | `packets.csv`, `nodes.csv` | [ct-003-metrics.schema.json](../../configs/schemas/ct-003-metrics.schema.json) | ns-3 (`MetricsTracker`) → Domínio analítico |

Instâncias de referência versionadas: [default_scenario.yaml](../../configs/default_scenario.yaml) e [main_factorial.yaml](../../configs/campaigns/main_factorial.yaml).

### Mapeamento de Desfechos (`PhyPacketOutcome` / MAC → `status` do CT-003)

| Origem no módulo `lorawan` 0.3.7 | Valor `status` (CT-003) | Semântica |
| :--- | :--- | :--- |
| `RECEIVED` | `SUCCESS` | Quadro demodulado com sucesso no gateway |
| `INTERFERED` | `COLLISION` | Quadro perdido por interferência co-canal ou inter-SF |
| `UNDER_SENSITIVITY` | `UNDER_SENSITIVITY` | Potência recebida inferior à sensibilidade do SF |
| `NO_MORE_RECEIVERS` | `NO_MORE_RECEIVERS` | Todos os demoduladores paralelos do gateway ocupados |
| `LOST_BECAUSE_TX` | `GW_TX_BUSY` | Gateway em transmissão *downlink* durante a chegada |
| Trace `CannotSendBecauseDutyCycle` | `DUTY_CYCLE_BLOCKED` | Pacote efetivamente descartado sem emissão PHY por limite de 1% (`gateway_id = -1`; adiamentos concluídos não geram descarte — ver [ADR-003](../adr/003-mitigacao-riscos-simulacao-lorawan.md)) |

## 6. Critérios de Aceitação

| ID | Critério | Verificação |
| :--- | :--- | :--- |
| **CA-001** | Cenário que viola o CT-001 ou satisfaz `warmup_seconds >= duration_seconds` é rejeitado antes de invocar o ns-3. | `pytest` (integração — implementado em `test_config_contract.py`) |
| **CA-002** | Duas execuções idênticas do mesmo CT-001 geram `packets.csv` com hash SHA-256 idêntico. | `pytest` (integração — Sprint 4) |
| **CA-003** | Teste degenerado `D-SINGLE` resulta em `PDR >= 0,99`. | Validação de cenário (Sprint 5) |
| **CA-004** | Conservação de pacotes: `packets_generated = transmitidos + DUTY_CYCLE_BLOCKED` e, por gateway, `transmitidos = soma dos desfechos PHY`. | `pytest` (unitário — Sprint 4) |
| **CA-005** | Diretório de saída existente nunca é sobrescrito; falha com erro explícito. | `pytest` (unitário — Sprint 4) |
| **CA-006** | Registros com `timestamp_s < warmup_seconds` são excluídos das métricas e `energy_j` reflete apenas o intervalo $[T_{\text{warmup}}, T_{\text{sim}}]$ ([ADR-003](../adr/003-mitigacao-riscos-simulacao-lorawan.md)). | `pytest` (unitário — Sprint 5) |
| **CA-007** | IC 95% computado pelo `StatisticalEngine` coincide com `scipy.stats.t.interval` (tolerância `1e-9`). | `pytest` (unitário — Sprint 7) |

## 7. Matriz de Rastreabilidade

| Requisitos | Domínio | Contratos | Critérios de Aceitação | Sprints |
| :--- | :--- | :--- | :--- | :--- |
| RF-001, RF-002, RF-006, RF-007 | DOM-01, DOM-02, DOM-03 | CT-001 | CA-001 | S2 (spec), S3 (C++) |
| RF-003 | DOM-01 | CT-001, CT-002 | CA-002 | S3, S4 |
| RF-004 | DOM-02 | CT-003 | CA-004 | S3 |
| RF-005 | DOM-01 | CT-002, CT-003 | CA-005 | S4 |
| RF-008 | DOM-01 | CT-001 | CA-001 | S4, S6 |
| RF-009 | DOM-02, DOM-04 | CT-003 | CA-006, CA-007 | S5, S7 |
