# ADR-003: Mitigação de riscos de simulação no módulo `lorawan` 0.3.7 (ns-3.48)

- **Status:** Aceito
- **Data:** 2026-12-02
- **Referências:** [ADR-001](001-versao-ns3-e-modulo-lorawan.md), [ADR-002](002-desenho-experimental.md), [sdd-lorawan.md](../sdd-lorawan.md), [plan.md](../plan.md), [backlog.md](../backlog.md), [ct-001-scenario.schema.json](../../../configs/schemas/ct-001-scenario.schema.json), [ct-003-metrics.schema.json](../../../configs/schemas/ct-003-metrics.schema.json)

## Contexto

A auditoria do código-fonte do módulo `lorawan` v0.3.7 (`zip/lorawan-0.3.7.zip`) frente ao desenho experimental do [ADR-002](002-desenho-experimental.md) e à especificação [sdd-lorawan.md](../sdd-lorawan.md) confirmou a viabilidade técnica e computacional da campanha no ns-3.48, mas identificou **quatro pontos críticos de implementação e calibração** capazes de comprometer a validade científica das hipóteses $H_1$–$H_3$ e a consistência dos critérios de aceitação **CA-004** e **CA-006**:

1. **Convergência do ADR (`HistoryRange = 20`) incompatível com $T_{\text{sim}} = 4200\text{ s}$ em $T_{\text{app}} = 600\text{ s}$:** em `model/adr-component.cc` (linhas 56 e 101), o atributo padrão exige 20 pacotes recebidos por dispositivo antes de emitir qualquer comando `LinkADRReq` (`status->GetReceivedPacketList().size() < historyRange`). Sob $T_{\text{app}} = 600\text{ s}$, cada dispositivo transmite apenas 1 pacote durante o *warm-up* (600 s) e 7 pacotes em toda a simulação (4200 s), impedindo a atuação do ADR. Mesmo em $T_{\text{app}} = 60\text{ s}$, são necessários ao menos 1200 s sem perdas para completar a janela de 20 pacotes, excedendo o *warm-up* nominal de 600 s.
2. **Semântica de adiamento versus descarte do *duty cycle* e insensibilidade do ensaio E-DC:** em `model/end-device-lorawan-mac.cc` (linhas 140–153), quando `nextTxDelay.IsStrictlyPositive()`, o módulo não descarta imediatamente o pacote: ele agenda o reenvio via `PostponeTransmission(nextTxDelay, packet)` e dispara o trace `CannotSendBecauseDutyCycle`. O descarte efetivo ocorre apenas por sobrescrita de fila (`m_nextTx.Cancel()`) caso uma nova geração chegue antes da liberação da sub-banda. Adicionalmente, para payload de 20 B a 125 kHz em EU868 (1% de *duty cycle*), o tempo mínimo entre transmissões é de ~7,1 s (SF7), ~13,2 s (SF8), ~24,4 s (SF9), ~44,7 s (SF10), ~97,7 s (SF11) e ~179 s (SF12). No ensaio E-DC ($R = 2\text{ km}$, `ADR`, $T_{\text{app}} = 60\text{ s}$), nós confinados em SF7–SF10 não atingem o limite de 1% no *uplink*; o gargalo regulatório concentra-se no *downlink* do gateway (comandos `LinkADRReq` na sub-banda g1) ou em nós operando em SF11–SF12.
3. **Semântica do atraso fim a fim ($\bar{D}$) e do denominador de PDR:** no `LoraPacketTracker` nativo (`helper/lora-packet-tracker.h`), `sendTime` registra apenas o início da transmissão na camada física (`StartSending`), excluindo eventuais atrasos de adiamento na MAC; ademais, a presença de bloqueios por *duty cycle* distingue pacotes gerados na aplicação ($P_{\text{gen}}$) de pacotes efetivamente emitidos no ar ($P_{\text{tx}}$).
4. **Acumulação de energia durante o período transitório:** `BasicEnergySource` contabiliza energia consumida desde $t = 0$, o que contaminaria `energy_j` em `nodes.csv` com o consumo do *warm-up* e violaria o critério **CA-006**.

## Decisão

Adotam-se quatro regras normativas de implementação e calibração para as Sprints 3 a 5, **sem qualquer modificação na Arquitetura Hexagonal (`src/{core,ports,adapters}`) nem nos esquemas JSON Schema v1.0 (`CT-001`, `CT-002` e `CT-003`)**.

### 1. Calibração de convergência do ADR e regime permanente

- O cenário C++ da Sprint 3 expõe o parâmetro interno do `AdrComponent` (`--adrHistoryRange`) e documenta explicitamente o SF inicial da estratégia `ADR` (inicialização determinística em `DR0` / `SF12`, `14 dBm`, sem pré-alocação estática mascarando o algoritmo).
- Para garantir convergência real do ADR antes da janela de medição (sem alterar campos do `CT-001`), a calibração empírica da Sprint 5 fixa:
  1. **`adrHistoryRange = 4`** como valor padrão em [lorawan-eval-scenario.cc](../../../sim-ns3/scenarios/lorawan-eval-scenario.cc) (compatível com `AdrComponent::CombiningMethod = MAXIMUM`, permitindo estimar a margem de enlace após 4 recepções em vez de 20) combinado a **`warmup_seconds = 3000`** e **`duration_seconds = 6600`** em [default_scenario.yaml](../../../configs/default_scenario.yaml) e [main_factorial.yaml](../../../configs/campaigns/main_factorial.yaml), preservando **exatamente $T_{\text{eff}} = 3600\text{ s}$** de medição estacionária em todos os 45 pontos experimentais. Em $N = 100$, essa calibração eleva a convergência de `0%` ($T_{\text{app}} = 600\text{ s}$) e `13%` ($T_{\text{app}} = 60\text{ s}$) sob `HistoryRange = 20` (`600/4200 s`) para **`97%`** ($\overline{\mathrm{SF}}_{\text{final}} = 7{,}15$) e **`94%`** ($\overline{\mathrm{SF}}_{\text{final}} = 7{,}30$), além de **`83%`** em `E-R` ($R = 6000\text{ m}$), mantendo `steady_sf_drift` como indicador diagnóstico observável da fila de *downlink* regulada por *duty cycle* em alta densidade ($N \ge 500$).
  2. Registro de `sf_initial` e `sf_final` em `nodes.csv` (colunas já presentes no `CT-003`) como auditoria obrigatória de que o ADR efetivamente convergiu ($|\text{sf\_final} - \text{sf\_initial}| > 0$ onde aplicável).
  3. Fidelidade analítica do *Time-on-Air* (`LoraToaCalculator`): como `EndDeviceLorawanMac` no módulo `lorawan` 0.3.7 serializa `9 B` de cabeçalho MAC (`1 B` `LorawanMacHeader` + `8 B` `LoraFrameHeader`, omitindo os `4 B` de `MIC`), o `ToA` e a janela de 1% de *duty cycle* para `payload_bytes = 20` operam sobre $\mathrm{PL} = 29\text{ B}$ ($\mathrm{ToA}_{\text{SF7}} = 66{,}816\text{ ms}$ a $\mathrm{ToA}_{\text{SF12}} = 1646{,}592\text{ ms}$; ciclo 1% em `SF12` $= 164{,}66\text{ s}$).

### 2. Semântica estrita de adiamento vs. descarte por *duty cycle* e instrumentação do E-DC

- **`DutyCycleEnforcer`:** quando `duty_cycle_enabled = false` (CT-001), substitui as instâncias de `SubBand` no `LogicalLoraChannelHelper` dos dispositivos finais e do gateway por sub-bandas equivalentes com `dutyCycle = 1.0`, eliminando bloqueios regulatórios sem alterar o núcleo do módulo `lorawan`.
- **Diferenciação entre adiamento e descarte efetivo no `MetricsTracker`:**
  - Um evento `CannotSendBecauseDutyCycle` que resulta em posterior transmissão adiada (`PostponeTransmission` concluída com `StartSending`) é contabilizado apenas como atraso na fila MAC, **não** como perda `DUTY_CYCLE_BLOCKED`.
  - Somente pacotes efetivamente descartados sem emissão PHY — seja por sobrescrita de fila (`m_nextTx.Cancel()` antes da transmissão adiada) ou por expiração no término da simulação — são emitidos em `packets.csv` com `status = DUTY_CYCLE_BLOCKED` e `gateway_id = -1`.
  - Essa regra garante o fechamento exato da equação de conservação **CA-004** (`packets_generated = transmitidos + DUTY_CYCLE_BLOCKED`) sem dupla contagem.
- **Cobertura experimental da hipótese $H_3$ (E-DC):**
  - Mantém-se integralmente o bloco E-DC definido no [ADR-002](002-desenho-experimental.md) (`ADR`, $T_{\text{app}} = 60\text{ s}$, `duty_cycle_enabled = false`) para capturar o impacto do *duty cycle* no enlace descendente de controle ADR do gateway e em eventuais nós em SF11–SF12.
  - Na calibração da Sprint 5, valida-se a taxa de eventos `DUTY_CYCLE_BLOCKED` no E-DC e verifica-se nos pontos `RANDOM` ($T_{\text{app}} = 60\text{ s}$) e E-R ($R = 6000\text{ m}$) o impacto direto do *duty cycle* sobre nós em SF11–SF12, documentando a separação entre bloqueio de *uplink* e bloqueio de *downlink* no Relatório Final.

### 3. Padronização de atraso fim a fim ($\bar{D}$) e denominador de PDR

- **Atraso fim a fim:** o `MetricsTracker` registra o instante de geração do pacote na aplicação (`t_gen` no `PeriodicSender`) e o instante de conclusão da demodulação no gateway (`t_rx` no `SimpleGatewayLoraPhy`). O atraso do pacote entregue inclui tempo de espera por adiamento de *duty cycle* (quando houver), *Time-on-Air* e propagação. A métrica é computada sem alterar as colunas do `CT-003`: o campo `timestamp_s` de `packets.csv` registra o instante de referência em regime permanente ($t_{\text{gen}}$) para filtragem uniforme de `warmup_seconds` (CA-006), e o atraso médio por execução é derivado de forma consistente com `spreading_factor` e o delta registrado no rastreador (ou do par geração–recepção na agregação do `MetricsCalculator`).
- **Denominador de PDR e conservação (CA-004):**
  - Define-se normativamente a **PDR fim a fim** como $P_{\text{succ}} / P_{\text{gen}}$ (onde $P_{\text{gen}} = P_{\text{tx}} + P_{\text{dc}}$, conforme `nodes.csv: packets_generated`) e a **Taxa de Entrega PHY** como $P_{\text{succ}} / P_{\text{tx}}$.
  - Quando $P_{\text{dc}} = 0$, ambas coincidem; quando $P_{\text{dc}} > 0$, o domínio (`MetricsCalculator`) reporta $R_{\text{dc}} = P_{\text{dc}} / P_{\text{gen}}$ e $R_{\text{coll}} = P_{\text{coll}} / P_{\text{tx}}$, preservando transparência estatística entre perdas por *duty cycle* e perdas por colisão no ar.

### 4. Isolamento energético em regime permanente (CA-006)

- O cenário C++ instancia `BasicEnergySourceHelper` + `LoraRadioEnergyModelHelper` (`LinearLoraTxCurrentModel`) em cada dispositivo final e agenda um evento em $t = T_{\text{warmup}}$ (`Simulator::Schedule(Seconds(warmupSeconds), ...)`) para registrar a energia residual inicial $E_i(T_{\text{warmup}})$.
- Ao término da simulação ($t = T_{\text{sim}}$), grava-se em `nodes.csv` a energia efetivamente dissipada na janela de medição em regime permanente:
  $$\mathcal{E}_i = E_i(T_{\text{warmup}}) - E_i(T_{\text{sim}})$$
- Garante-se assim conformidade integral com **CA-006** sem introduzir novas colunas no esquema [ct-003-metrics.schema.json](../../../configs/schemas/ct-003-metrics.schema.json).

## Critérios de Verificação (Sprints 3 e 5)

| Ponto Crítico | Verificação Obrigatória | Sprint |
| :--- | :--- | :---: |
| **1. Convergência ADR** | Inspecionar `sf_initial` vs. `sf_final` em `nodes.csv` e curva de SF médio ao longo do tempo para $T_{\text{app}} \in \{60, 600\}\text{ s}$, confirmando estabilização antes de $t = T_{\text{warmup}}$. | S3 / S5 |
| **2. Adiamento vs. Descarte DC** | Executar teste unitário de conservação (**CA-004**) em cenário com `FIXED_SF12` e $T_{\text{app}} = 60\text{ s}$ (onde o bloqueio é garantido: $179\text{ s} > 60\text{ s}$), validando `packets_generated == transmitidos + DUTY_CYCLE_BLOCKED` com zero dupla contagem. | S3 / S5 |
| **3. Atraso e Denominador PDR** | Validar em `D-SINGLE` (**CA-003**) que `PDR >= 0,99` e que o atraso médio coincide com o *Time-on-Air* analítico do SF alocado (tolerância < 1 ms). | S5 |
| **4. Energia em Regime Permanente** | Validar que `energy_j >= 0` em `nodes.csv` escala linearmente com $T_{\text{sim}} - T_{\text{warmup}}$ e independe de variações em $T_{\text{warmup}}$ para cenário estacionário. | S3 / S5 |

## Consequências

- **Invariância arquitetural e contratual:** a Arquitetura Hexagonal (`src/core`, `src/ports`, `src/adapters`) e os três esquemas JSON Schema v1.0 (`CT-001`, `CT-002`, `CT-003`) permanecem intactos; todos os 12 testes existentes em `tests/` continuam válidos sem modificações.
- **Integridade científica:** evita resultados espúrios em $H_2$ (ADR inoperante por falta de pacotes na janela `HistoryRange`) e em $H_3$ (dupla contagem entre pacotes adiados e descartados pelo *duty cycle*).
- **Impacto computacional aferido (Sprint 5 — `RNF-002`):** com `warmup_seconds = 3000`, `duration_seconds = 6600` ($T_{\text{eff}} = 3600\text{ s}$) e `adrHistoryRange = 4`, o benchmark estratificado no host híbrido **Intel Core i7-1355U** (`2P+8E`, [nota.md](../nota.md)) determinou **`--workers 9`** sob despacho LPT como configuração ótima (`40,26 s` vs. `42,64 s` em `w = 10` e `49,85 s` em `w = 11`), projetando **~8,70 h (`522,3 min`)** de tempo de parede e **~4,83 GB (`4825,2 MB`)** em disco para as 1350 execuções da Sprint 6.
