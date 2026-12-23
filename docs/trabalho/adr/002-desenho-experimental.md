# ADR-002: Desenho experimental unificado

- **Status:** Aceito
- **Data:** 2026-11-26
- **Referências:** [sdd-lorawan.md](../md/sdd-lorawan.md), [plan.md](../md/plan.md), [backlog.md](../md/backlog.md), [proposta.tex](../sbc-papers/proposta-parcial/proposta.tex), [main_factorial.yaml](../../configs/campaigns/main_factorial.yaml)

## Contexto

As versões iniciais do planejamento, do backlog e da proposta divergiam quanto a densidades de dispositivos (50–1000 vs. 100–2000), estratégias de Fator de Espalhamento (SF12 fixo / aleatório / ADR vs. fixo-uniforme / ADR), raio celular (2/6 km vs. 1–6 km), períodos de tráfego (ausente vs. 60/300/600 s) e modelagem do *duty cycle*. A inspeção do módulo `lorawan` 0.3.7 confirmou que o controle de *duty cycle* por sub-banda e as alocações de SF fixa, aleatória, por distância e ADR já são implementados nativamente.

## Decisão

### 1. Fatorial completo principal (5 × 3 × 2 = 30 pontos)

| Fator | Níveis |
| :--- | :--- |
| **A — Densidade de dispositivos (`n_devices`)** | 100, 250, 500, 1000, 2000 |
| **B — Estratégia de SF (`sf_strategy`)** | `RANDOM` (uniforme SF7–SF12), `DISTANCE` (estática por orçamento de enlace), `ADR` (dinâmica no Network Server) |
| **C — Período de envio (`app_period_s`)** | 60 s (carga alta), 600 s (carga baixa) |

**Parâmetros fixos do cenário base:** raio de 2000 m, 1 gateway central, banda EU868 com 3 canais (868,1; 868,3; 868,5 MHz; BW 125 kHz), payload de 20 bytes, *duty cycle* regulatório de 1% habilitado, `realistic_channel = false`.

### 2. Experimentos complementares (15 pontos)

- **E-DC (5 pontos — QP-03 / H3):** *duty cycle* desabilitado (`duty_cycle_enabled = false`), `sf_strategy = ADR`, `app_period_s = 60` s, variando `n_devices` em todos os 5 níveis de A (comparado ao ponto equivalente do fatorial com *duty cycle* ativo).
- **E-R (10 pontos — sensibilidade ao raio):** `radius_m = 6000` m, `sf_strategy` ∈ {`DISTANCE`, `ADR`}, `app_period_s = 600` s, variando `n_devices` em todos os 5 níveis de A.

### 3. Testes degenerados de validação (Jain, cap. 25)

| ID | Configuração | Finalidade |
| :--- | :--- | :--- |
| `D-SF12` | 100 nós, `FIXED_SF12`, 600 s, raio 2000 m | Referência de pior caso de *Time-on-Air* |
| `D-SINGLE` | 1 nó, `DISTANCE`, 600 s, raio 2000 m | Validação sem contenção (critério CA-003: PDR ≥ 0,99) |
| `D-NEAR` | 5 nós, `DISTANCE`, 600 s, raio 100 m | Validação de curto alcance em SF7 |

### 4. Controle estatístico

- **Sementes:** `RngSeed = 1` fixo; `RngRun = 1..30` (30 replicações independentes por ponto).
- **Regime permanente:** duração total de 4200 s = 600 s de *warm-up* descartado + 3600 s de medição efetiva.
- **Inferência:** média amostral com intervalo de confiança de 95% (*t* de Student, $t_{29;\,0{,}975} \approx 2{,}045$); teste *t* pareado (mesmo `RngRun`, $\alpha = 0{,}05$) para `ADR` × `RANDOM` (H2) e *duty cycle* ligado × desligado (H3).

### 5. Métricas de desempenho

- **HB (*Higher is Better*):** Taxa de Entrega de Pacotes (PDR) e Vazão Efetiva Útil (*Goodput*).
- **LB (*Lower is Better*):** Atraso médio fim a fim, Consumo de energia por pacote entregue, Taxa de colisão co-canal e Descartes por *duty cycle* (`DUTY_CYCLE_BLOCKED`).
- **Equidade:** *Jain's Fairness Index* (JFI) do PDR por nó, estratificado por distância ao gateway.

## Consequências

- **Custo computacional:** 45 pontos × 30 replicações = **1350 execuções** independentes (paralelizáveis via `multiprocessing`).
- **Instrumentação de *duty cycle*:** `DutyCycleEnforcer` atua como camada de configuração e instrumentação do trace nativo `CannotSendBecauseDutyCycle`, sem reimplementação da máquina de estados regulatória.
- **Abstração de estratégias de SF:** `ISpreadingFactorAllocationStrategy` encapsula os helpers nativos (`SetSpreadingFactorsGivenDistribution`, `SetSpreadingFactorsUp`, `AdrComponent`).
- **Formulação de hipóteses:** H1 e H2 eliminam limiares numéricos arbitrários sem fonte bibliográfica.
- **Rastreabilidade de campanha:** a matriz executável encontra-se alinhada ao contrato CT-001 v1.0 em [configs/campaigns/main_factorial.yaml](../../configs/campaigns/main_factorial.yaml) ([ct-001-scenario.schema.json](../../configs/schemas/ct-001-scenario.schema.json)).
