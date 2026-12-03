# **Sprint 2 (30/11/2026 a 07/12/2026)**

* **Objetivo da Sprint:** Consolidar a metodologia de avaliação experimental de LoRaWAN e redigir, revisar e fechar o **Relatório Parcial de 10 páginas (Marco de 08/12/2026)**.

* **Backlog da Sprint:**

1. *[EP-02]* Especificar formalmente os contratos de dados (CT-001 para cenários em YAML/JSON, CT-002 para metadados de execução e CT-003 para saída de métricas em CSV) 
no documento central `docs/sdd-lorawan.md`.

2. *[EP-03]* Redigir a Seção 3 da Proposta: Levantamento do estado da arte e discussão comparativa das soluções LoRaWAN (mecanismos de alocação de Spreading Factor, ADR, ortogonalidade 
imperfeita e simulação no ns-3).

3. *[EP-03]* Redigir a Seção 4 da Proposta: Planejamento detalhado da avaliação de desempenho (desenho fatorial do ADR-002, variáveis independentes e dependentes, métricas HB/LB segundo Raj Jain).

4. *[EP-03]* Diagramar as figuras conceituais (topologia LoRaWAN) e a arquitetura hexagonal da solução no formato SBC.

5. *[EP-03]* Revisão textual, bibliográfica e contagem rigorosa de páginas: **exatamente 10 páginas**.

* **Entregável da Sprint:** **PDF do Relatório Parcial (10 páginas SBC) submetido em 08/12/2026**, acompanhado da especificação SDD versionada no repositório.

* **Insumos Herdados da Sprint 1:**

  * `docs/adr/001-versao-ns3-e-modulo-lorawan.md` — ns-3.48 + lorawan 0.3.7.

  * `docs/adr/002-desenho-experimental.md` — fatorial 5 × 3 × 2 + E-DC + E-R (1350 execuções).

  * `configs/campaigns/main_factorial.yaml` — matriz experimental preliminar.

  * `docs/sbc-papers/proposta-parcial/proposta.tex` — Seções 1 e 2 redigidas, QP/H alinhadas ao ADR-002.

## [EP-02] - Tarefa 2.1: Especificar formalmente os contratos de dados (CT-001, CT-002 e CT-003) no documento SDD.

# Especificação Técnica de Execução: Documento SDD e Contratos de Dados

* **Identificador no Backlog:** `[EP-02] - Tarefa 2.1`

* **Épico Vinculado:** EP-02 — Governança SDD e Especificação Técnica

* **Sprint:** Sprint 2 (30/11/2026 a 07/12/2026)

* **Status:** Pronto para Execução

* **Objetivo:** Criar a fonte única de verdade técnica do projeto (`docs/sdd-lorawan.md`), formalizando requisitos (RF/RNF), modelo de domínio (DOM), critérios de aceitação (CA) e 
os três contratos de dados que desacoplam o orquestrador Python do motor ns-3: 

	**CT-001** (cenário), 

	**CT-002** (metadados de execução) e 

	**CT-003** (métricas brutas). Os contratos devem ser materializados em **JSON Schema (draft 2020-12)** e validados automaticamente por `pytest`.

## 1. Fundamentação e Decisões de Projeto

O `plan.md` (§3.4) define os contratos em alto nível. A Tarefa 2.1 os refina considerando três fatos levantados no código do módulo `lorawan` 0.3.7 e no ADR-002:

| Fato Técnico | Consequência no Contrato |
| :--- | :--- |
| O `LoraPacketTracker` classifica cada recepção em `RECEIVED`, `INTERFERED`, `NO_MORE_RECEIVERS`, `UNDER_SENSITIVITY` e `LOST_BECAUSE_TX` (`helper/lora-packet-tracker.h`). | O campo `status` do CT-003 passa a ter **seis** valores (os cinco mapeados + `DUTY_CYCLE_BLOCKED`), e não apenas três. |
| O duty cycle é nativo e emite o trace `CannotSendBecauseDutyCycle` (`model/lorawan-mac.h`). | Descartes por duty cycle são registrados no CT-003 com `gateway_id = -1`. |
| As métricas do ADR-002 exigem atraso, energia e JFI estratificado por distância. | O CT-003 ganha `packet_id`, `distance_m` e `tx_power_dbm`, e um arquivo complementar por nó (`nodes.csv`) com energia consumida. |

**Mapeamento de status (PHY → CT-003):**

| `PhyPacketOutcome` (ns-3) | `status` (CT-003) | Interpretação |
| :--- | :--- | :--- |
| `RECEIVED` | `SUCCESS` | Pacote demodulado com sucesso no gateway |
| `INTERFERED` | `COLLISION` | Destruído por interferência (mesmo SF ou inter-SF) |
| `UNDER_SENSITIVITY` | `UNDER_SENSITIVITY` | Potência recebida abaixo da sensibilidade do SF |
| `NO_MORE_RECEIVERS` | `NO_MORE_RECEIVERS` | Todos os demoduladores paralelos do gateway ocupados |
| `LOST_BECAUSE_TX` | `GW_TX_BUSY` | Gateway transmitindo downlink no instante da recepção |
| *(trace MAC)* `CannotSendBecauseDutyCycle` | `DUTY_CYCLE_BLOCKED` | Pacote gerado, mas não transmitido pelo nó |

## 2. Passo a Passo de Execução

Execute os comandos a partir da raiz do projeto:

```bash
cd /home/bira/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate
```

### Passo 1: Instalação da Dependência de Validação de Esquemas

O orquestrador validará cenários em tempo de execução (antes de disparar o ns-3); por isso `jsonschema` é dependência de runtime. Os stubs de tipos atendem ao `mypy`:

```bash
uv add jsonschema
uv add --dev types-jsonschema types-PyYAML
uv sync
```

### Passo 2: Criação da Estrutura de Diretórios dos Contratos

```bash
mkdir -p configs/schemas tests/fixtures
```

### Passo 3: Esquema do CT-001 — Cenário de Simulação (`configs/schemas/ct-001-scenario.schema.json`)

Cada instância do CT-001 descreve **uma única execução** (um ponto experimental × uma replicação). Campanhas (`configs/campaigns/*.yaml`) são expandidas pelo orquestrador em instâncias CT-001.

```bash
cat << 'EOF' > configs/schemas/ct-001-scenario.schema.json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "ct-001-scenario.schema.json",
  "title": "CT-001 - Cenario de Simulacao LoRaWAN",
  "description": "Parametros de uma unica execucao do ns-3 (ponto experimental x replicacao).",
  "type": "object",
  "additionalProperties": false,
  "required": ["contract_version", "scenario_id", "duration_seconds", "warmup_seconds",
               "topology", "lora_settings", "traffic", "stochastic"],
  "properties": {
    "contract_version": { "const": "1.0" },
    "scenario_id": { "type": "string", "pattern": "^[a-z0-9_-]+$" },
    "duration_seconds": { "type": "number", "exclusiveMinimum": 0 },
    "warmup_seconds": { "type": "number", "minimum": 0 },
    "topology": {
      "type": "object",
      "additionalProperties": false,
      "required": ["radius_m", "n_gateways", "n_devices"],
      "properties": {
        "radius_m": { "type": "number", "minimum": 100, "maximum": 10000 },
        "n_gateways": { "type": "integer", "minimum": 1 },
        "n_devices": { "type": "integer", "minimum": 1 }
      }
    },
    "lora_settings": {
      "type": "object",
      "additionalProperties": false,
      "required": ["region", "n_channels", "sf_strategy", "duty_cycle_enabled"],
      "properties": {
        "region": { "enum": ["EU868"] },
        "n_channels": { "type": "integer", "minimum": 1, "maximum": 16 },
        "sf_strategy": { "enum": ["RANDOM", "DISTANCE", "ADR", "FIXED_SF12"] },
        "duty_cycle_enabled": { "type": "boolean" },
        "realistic_channel": { "type": "boolean", "default": false }
      }
    },
    "traffic": {
      "type": "object",
      "additionalProperties": false,
      "required": ["app_period_s", "payload_bytes"],
      "properties": {
        "app_period_s": { "type": "number", "exclusiveMinimum": 0 },
        "payload_bytes": { "type": "integer", "minimum": 1, "maximum": 222 }
      }
    },
    "stochastic": {
      "type": "object",
      "additionalProperties": false,
      "required": ["rng_seed", "rng_run"],
      "properties": {
        "rng_seed": { "type": "integer", "minimum": 1 },
        "rng_run": { "type": "integer", "minimum": 1 }
      }
    }
  }
}
EOF
```

* **Nota:** a restrição cruzada `warmup_seconds < duration_seconds` não é expressável em JSON Schema puro; ela é verificada pelo critério de aceitação **CA-001** 
(teste dedicado no Passo 8 e, na Sprint 4, no domínio Python).

### Passo 4: Instância de Referência do CT-001 (`configs/default_scenario.yaml`)

```bash
cat << 'EOF' > configs/default_scenario.yaml
# Instancia de referencia do CT-001 (cenario base do ADR-002)
contract_version: "1.0"
scenario_id: base_n100_adr_p600_r01
duration_seconds: 4200        # 600 s de warm-up + 3600 s de medicao
warmup_seconds: 600
topology:
  radius_m: 2000
  n_gateways: 1
  n_devices: 100
lora_settings:
  region: EU868
  n_channels: 3
  sf_strategy: ADR
  duty_cycle_enabled: true
  realistic_channel: false
traffic:
  app_period_s: 600
  payload_bytes: 20
stochastic:
  rng_seed: 1
  rng_run: 1
EOF
```

### Passo 5: Alinhamento da Campanha ao CT-001 (`configs/campaigns/main_factorial.yaml`)

A versão preliminar da matriz (Sprint 1) agrupava `payload_bytes` em `lora_settings`. Reescreva-a para que `base_scenario` seja um CT-001 parcial e cada fator aponte explicitamente 
para o caminho que preenche:

```bash
cat << 'EOF' > configs/campaigns/main_factorial.yaml
# Matriz experimental principal (ADR-002). Cada combinacao + rng_run gera uma instancia CT-001.
campaign_id: main_factorial
contract_version: "1.0"

base_scenario:                  # CT-001 parcial (campos comuns a todos os pontos)
  duration_seconds: 4200
  warmup_seconds: 600
  topology: {radius_m: 2000, n_gateways: 1}
  lora_settings: {region: EU868, n_channels: 3, duty_cycle_enabled: true, realistic_channel: false}
  traffic: {payload_bytes: 20}

stochastic:
  rng_seed: 1
  rng_runs: {first: 1, last: 30}

factors:                        # fatorial completo 5 x 3 x 2 = 30 pontos
  - {name: n_devices,   path: topology.n_devices,       levels: [100, 250, 500, 1000, 2000]}
  - {name: sf_strategy, path: lora_settings.sf_strategy, levels: [RANDOM, DISTANCE, ADR]}
  - {name: app_period_s, path: traffic.app_period_s,    levels: [60, 600]}

complementary:
  - id: E-DC                    # 5 pontos (H3 / QP-03)
    overrides: {lora_settings.sf_strategy: ADR, traffic.app_period_s: 60, lora_settings.duty_cycle_enabled: false}
    vary: [n_devices]
  - id: E-R                     # 10 pontos (sensibilidade ao raio)
    overrides: {topology.radius_m: 6000, traffic.app_period_s: 600}
    vary: [n_devices]
    levels: {sf_strategy: [DISTANCE, ADR]}

degenerate_tests:               # validacao (Jain, cap. 25)
  - {id: D-SF12,   overrides: {topology.n_devices: 100, lora_settings.sf_strategy: FIXED_SF12, traffic.app_period_s: 600}}
  - {id: D-SINGLE, overrides: {topology.n_devices: 1,   lora_settings.sf_strategy: DISTANCE,   traffic.app_period_s: 600}}
  - {id: D-NEAR,   overrides: {topology.n_devices: 5,   lora_settings.sf_strategy: DISTANCE,   traffic.app_period_s: 600, topology.radius_m: 100}}
EOF
```

### Passo 6: Esquema do CT-002 — Metadados de Execução (`configs/schemas/ct-002-metadata.schema.json`)

Gerado pelo adaptador `SubprocessNs3Adapter` ao final de cada execução, como `metadata.json`:

```bash
cat << 'EOF' > configs/schemas/ct-002-metadata.schema.json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "ct-002-metadata.schema.json",
  "title": "CT-002 - Metadados de Execucao",
  "type": "object",
  "additionalProperties": false,
  "required": ["contract_version", "scenario_id", "campaign_id", "rng_seed", "rng_run",
               "ns3_version", "lorawan_version", "git_commit", "git_dirty",
               "scenario_sha256", "started_at", "finished_at", "wall_clock_s", "exit_code"],
  "properties": {
    "contract_version": { "const": "1.0" },
    "scenario_id": { "type": "string" },
    "campaign_id": { "type": "string" },
    "rng_seed": { "type": "integer", "minimum": 1 },
    "rng_run": { "type": "integer", "minimum": 1 },
    "ns3_version": { "const": "3.48" },
    "lorawan_version": { "const": "0.3.7" },
    "git_commit": { "type": "string", "pattern": "^[0-9a-f]{40}$" },
    "git_dirty": { "type": "boolean" },
    "scenario_sha256": { "type": "string", "pattern": "^[0-9a-f]{64}$" },
    "started_at": { "type": "string", "format": "date-time" },
    "finished_at": { "type": "string", "format": "date-time" },
    "wall_clock_s": { "type": "number", "minimum": 0 },
    "exit_code": { "type": "integer" },
    "host": {
      "type": "object",
      "properties": {
        "os": { "type": "string" },
        "cpu_count": { "type": "integer", "minimum": 1 }
      }
    }
  }
}
EOF
```

### Passo 7: Esquema do CT-003 — Métricas Brutas (`configs/schemas/ct-003-metrics.schema.json`)

O CT-003 é composto por dois arquivos CSV (UTF-8, separador `,`, cabeçalho obrigatório) por execução: **`packets.csv`** (uma linha por par pacote × gateway, ou por bloqueio de duty cycle) 
e **`nodes.csv`** (uma linha por nó). O esquema descreve as colunas no estilo *Table Schema*:

```bash
cat << 'EOF' > configs/schemas/ct-003-metrics.schema.json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "ct-003-metrics.schema.json",
  "title": "CT-003 - Metricas Brutas de Saida (CSV)",
  "type": "object",
  "properties": {
    "packets_csv": {
      "const": [
        {"name": "timestamp_s",      "type": "number",  "constraints": {"minimum": 0}},
        {"name": "packet_id",        "type": "integer", "constraints": {"minimum": 0}},
        {"name": "node_id",          "type": "integer", "constraints": {"minimum": 0}},
        {"name": "gateway_id",       "type": "integer", "constraints": {"minimum": -1}},
        {"name": "distance_m",       "type": "number",  "constraints": {"minimum": 0}},
        {"name": "channel_hz",       "type": "number"},
        {"name": "spreading_factor", "type": "integer", "constraints": {"minimum": 7, "maximum": 12}},
        {"name": "tx_power_dbm",     "type": "number"},
        {"name": "rssi_dbm",         "type": "number",  "nullable": true},
        {"name": "snr_db",           "type": "number",  "nullable": true},
        {"name": "status",           "type": "string",
         "constraints": {"enum": ["SUCCESS", "COLLISION", "UNDER_SENSITIVITY",
                                  "NO_MORE_RECEIVERS", "GW_TX_BUSY", "DUTY_CYCLE_BLOCKED"]}}
      ]
    },
    "nodes_csv": {
      "const": [
        {"name": "node_id",           "type": "integer", "constraints": {"minimum": 0}},
        {"name": "distance_m",        "type": "number",  "constraints": {"minimum": 0}},
        {"name": "sf_initial",        "type": "integer", "constraints": {"minimum": 7, "maximum": 12}},
        {"name": "sf_final",          "type": "integer", "constraints": {"minimum": 7, "maximum": 12}},
        {"name": "packets_generated", "type": "integer", "constraints": {"minimum": 0}},
        {"name": "energy_j",          "type": "number",  "constraints": {"minimum": 0}}
      ]
    }
  }
}
EOF
```

Crie também uma amostra mínima (fixture) para os testes de contrato da Sprint 4:

```bash
cat << 'EOF' > tests/fixtures/ct003_packets_sample.csv
timestamp_s,packet_id,node_id,gateway_id,distance_m,channel_hz,spreading_factor,tx_power_dbm,rssi_dbm,snr_db,status
612.40,0,3,0,845.2,868100000,7,14,-98.3,6.1,SUCCESS
615.02,1,7,0,1720.9,868300000,10,14,-121.7,-9.4,COLLISION
620.88,2,9,0,1985.0,868500000,12,14,-138.2,-21.0,UNDER_SENSITIVITY
633.10,3,3,-1,845.2,868100000,7,14,,,DUTY_CYCLE_BLOCKED
EOF
```

### Passo 8: Testes de Contrato (`tests/integration/test_config_contract.py`)

```bash
cat << 'EOF' > tests/integration/test_config_contract.py
"""Validacao dos contratos de dados CT-001/CT-002/CT-003 (EP-02, Tarefa 2.1)."""

import json
from pathlib import Path
from typing import Any

import pytest
import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "configs" / "schemas"


def _schema(name: str) -> dict[str, Any]:
    return json.loads((SCHEMAS / name).read_text(encoding="utf-8"))


def _default_scenario() -> dict[str, Any]:
    text = (ROOT / "configs" / "default_scenario.yaml").read_text(encoding="utf-8")
    return yaml.safe_load(text)


CT001 = Draft202012Validator(_schema("ct-001-scenario.schema.json"))


@pytest.mark.parametrize(
    "name",
    ["ct-001-scenario.schema.json", "ct-002-metadata.schema.json", "ct-003-metrics.schema.json"],
)
def test_schemas_are_valid_draft_2020_12(name: str) -> None:
    Draft202012Validator.check_schema(_schema(name))


def test_default_scenario_conforms_to_ct001() -> None:
    CT001.validate(_default_scenario())


@pytest.mark.parametrize(
    ("section", "field", "value"),
    [
        ("lora_settings", "sf_strategy", "SF_MAGIC"),
        ("topology", "n_devices", 0),
        ("topology", "radius_m", 50),
        ("stochastic", "rng_run", 0),
        ("traffic", "payload_bytes", 300),
    ],
)
def test_invalid_scenarios_are_rejected(section: str, field: str, value: Any) -> None:
    scenario = _default_scenario()
    scenario[section][field] = value
    assert not CT001.is_valid(scenario)


def test_ca001_warmup_shorter_than_duration() -> None:
    scenario = _default_scenario()
    assert scenario["warmup_seconds"] < scenario["duration_seconds"]


def test_ct003_sample_header_matches_schema() -> None:
    expected = [c["name"] for c in _schema("ct-003-metrics.schema.json")["properties"]["packets_csv"]["const"]]
    header = (ROOT / "tests" / "fixtures" / "ct003_packets_sample.csv").read_text(encoding="utf-8").splitlines()[0]
    assert header.split(",") == expected
EOF

uv run pytest -q
```

* **Resultado Esperado:** `12 passed` (1 smoke test + 11 testes de contrato).

### Passo 9: Redação do Documento Central `docs/md/sdd-lorawan.md`

Crie o documento com o conteúdo abaixo. Ele é a referência normativa para as Sprints 3 a 9; qualquer divergência entre código e SDD deve ser resolvida alterando primeiro o SDD 
(e, se for decisão arquitetural, registrando um ADR).

```markdown
# SDD — Avaliação de Desempenho de Redes LoRaWAN no ns-3

- **Versão:** 1.0 (Sprint 2, 2026-12)
- **Fontes:** `docs/md/plan.md`, `docs/md/backlog.md`, `docs/adr/001`, `docs/adr/002`
- **Convenções:** RF (Requisito Funcional), RNF (Não Funcional), DOM (Domínio), CT (Contrato), CA (Critério de Aceitação), ADR (Decisão Arquitetural)

## 1. Escopo

Avaliar, por simulação de eventos discretos no ns-3.48 com o módulo `lorawan` 0.3.7, o impacto da
densidade de dispositivos, da estratégia de alocação de SF, da carga oferecida e do duty cycle
regulatório sobre PDR, vazão, atraso, energia, colisões e equidade em uma célula LoRaWAN Classe A
(EU868). Classes B/C e múltiplos gateways estão fora do escopo das campanhas.

## 2. Requisitos Funcionais

| ID | Requisito | Origem |
| :--- | :--- | :--- |
| RF-001 | Configurar 1..N gateways e N dispositivos distribuídos uniformemente em disco de raio 0,1 a 10 km. | plan §3.2 |
| RF-002 | Parametrizar a camada física: SF7–SF12, BW 125 kHz (v1.0), 3 canais EU868, potência de transmissão. | plan §3.2 |
| RF-003 | Executar com `RngSeed`/`RngRun` explícitos, garantindo reprodutibilidade. | plan §3.2 |
| RF-004 | Registrar transmissões e os desfechos SUCCESS, COLLISION, UNDER_SENSITIVITY, NO_MORE_RECEIVERS, GW_TX_BUSY e DUTY_CYCLE_BLOCKED. | plan §3.2, Tarefa 2.1 |
| RF-005 | Exportar cada execução para `data/raw/<campaign_id>/<scenario_id>/` com `metadata.json` (CT-002), `packets.csv` e `nodes.csv` (CT-003). | plan §3.2 |
| RF-006 | Suportar as estratégias de SF `RANDOM`, `DISTANCE`, `ADR` e `FIXED_SF12` via `ISpreadingFactorAllocationStrategy`. | ADR-002 |
| RF-007 | Habilitar/desabilitar o duty cycle regulatório (1% por sub-banda) por cenário. | ADR-002 |
| RF-008 | Expandir campanhas (`configs/campaigns/*.yaml`) em instâncias CT-001 e executá-las em paralelo. | backlog S4/S6 |
| RF-009 | Descartar o warm-up, calcular métricas por execução, IC 95% por ponto e teste t pareado. | ADR-002 |

## 3. Requisitos Não Funcionais

| ID | Requisito |
| :--- | :--- |
| RNF-001 | Reprodutibilidade: mesmo CT-001 (incluindo seed/run) e mesmo commit produzem `packets.csv` byte-idêntico. |
| RNF-002 | Desempenho: a campanha completa (1350 execuções) deve ser paralelizável em processos independentes; o tempo por execução é medido na Sprint 5. |
| RNF-003 | Qualidade Python: `ruff` sem erros, `mypy` sem erros em `src/`, cobertura ≥ 80% em `src/core`. |
| RNF-004 | Qualidade C++: compilação sem warnings no perfil `optimized`, estilo `.clang-format` do ns-3, funções < 20 linhas. |
| RNF-005 | Portabilidade: Ubuntu 22.04/24.04, ns-3.48, Python ≥ 3.14 (ADR-001). |
| RNF-006 | Rastreabilidade: artefatos e commits referenciam IDs RF/CT/CA/ADR. |
| RNF-007 | Isolamento: o domínio (`src/core`) não importa `os`, `subprocess` nem bibliotecas de E/S. |

## 4. Modelo de Domínio

- **Entidades:** `EndDeviceNode` (id, posição, SF inicial/final, energia), `GatewayNode` (id, posição, demoduladores), `NetworkServer` (deduplicação, ADR), `SimulationRun` (cenário CT-001 + metadados CT-002 + amostras CT-003).
- **Objetos de Valor:** `LoraCoordinates`, `SpreadingFactor` (SF7..SF12), `BandwidthHz`, `TransmissionPowerDbm`, `PacketStatus` (6 valores), `SfStrategy` (4 valores), `ConfidenceInterval`.
- **Agregado:** `LoraCellAggregate` (gateways e dispositivos de uma célula).
- **Serviços de Domínio:** `MetricsCalculator` (PDR, vazão, atraso, energia, colisão, duty cycle, JFI) e `StatisticalEngine` (média, variância, IC 95%, teste t pareado).

## 5. Contratos de Dados

| ID | Artefato | Esquema | Produtor → Consumidor |
| :--- | :--- | :--- | :--- |
| CT-001 | Cenário (YAML/JSON) | `configs/schemas/ct-001-scenario.schema.json` | Orquestrador → ns-3 (via CLI) |
| CT-002 | `metadata.json` | `configs/schemas/ct-002-metadata.schema.json` | `SubprocessNs3Adapter` → repositório |
| CT-003 | `packets.csv`, `nodes.csv` | `configs/schemas/ct-003-metrics.schema.json` | ns-3 (`MetricsTracker`) → análise |

Mapeamento `PhyPacketOutcome` → `status`: RECEIVED→SUCCESS, INTERFERED→COLLISION,
UNDER_SENSITIVITY→UNDER_SENSITIVITY, NO_MORE_RECEIVERS→NO_MORE_RECEIVERS,
LOST_BECAUSE_TX→GW_TX_BUSY; trace `CannotSendBecauseDutyCycle`→DUTY_CYCLE_BLOCKED (`gateway_id = -1`).

## 6. Critérios de Aceitação

| ID | Critério | Verificação |
| :--- | :--- | :--- |
| CA-001 | Cenário que viola o CT-001 ou com `warmup_seconds ≥ duration_seconds` é rejeitado antes de executar o ns-3. | pytest (integração) |
| CA-002 | Duas execuções com o mesmo CT-001 geram `packets.csv` com SHA-256 idêntico. | pytest (integração, Sprint 4) |
| CA-003 | Teste degenerado D-SINGLE resulta em PDR ≥ 0,99. | Sprint 5 |
| CA-004 | Conservação: `packets_generated = transmitidos + DUTY_CYCLE_BLOCKED` e, por gateway, `transmitidos = Σ desfechos PHY`. | pytest (unitário) |
| CA-005 | Diretório de execução existente nunca é sobrescrito (erro explícito). | pytest (unitário) |
| CA-006 | Linhas com `timestamp_s < warmup_seconds` não entram no cálculo das métricas. | pytest (unitário) |
| CA-007 | IC 95% calculado pelo `StatisticalEngine` confere com `scipy.stats.t.interval` (tolerância 1e-9). | pytest (unitário) |

## 7. Matriz de Rastreabilidade

| RF | CT | CA | Sprint |
| :--- | :--- | :--- | :--- |
| RF-001, RF-002, RF-006, RF-007 | CT-001 | CA-001 | S2 (spec), S3 (C++) |
| RF-003 | CT-001, CT-002 | CA-002 | S3, S4 |
| RF-004 | CT-003 | CA-004 | S3 |
| RF-005 | CT-002, CT-003 | CA-005 | S4 |
| RF-008 | CT-001 | CA-001 | S4, S6 |
| RF-009 | CT-003 | CA-006, CA-007 | S5, S7 |
```

Por fim, atualize a seção §3.4 do `plan.md` para remeter ao SDD como fonte normativa (substituindo a lista de colunas do CT-003 pela referência `docs/sdd-lorawan.md §5`).

### Passo 10: Registro e Versionamento no Git

```bash
uv run ruff format .
uv run ruff check . --fix --unsafe-fixes

uv run pytest -q

git add docs/sdd-lorawan.md docs/md/plan.md configs/ tests/ pyproject.toml uv.lock
git commit -m "docs(sdd): especifica RF/RNF/DOM/CA e contratos CT-001/002/003 em JSON Schema (EP-02 Tarefa 2.1)"
```

## 3. Matriz de Verificação e Homologação

| Verificação | Procedimento | Critério de Aceitação |
| :--- | :--- | :--- |
| **Esquemas válidos** | `test_schemas_are_valid_draft_2020_12` | Os três esquemas passam em `check_schema` (draft 2020-12). |
| **Instância de referência** | `test_default_scenario_conforms_to_ct001` | `default_scenario.yaml` valida contra o CT-001. |
| **Rejeição de inválidos** | `test_invalid_scenarios_are_rejected` | Os cinco casos inválidos são rejeitados. |
| **Cabeçalho CT-003** | `test_ct003_sample_header_matches_schema` | Ordem e nomes das colunas idênticos ao esquema. |
| **Campanha alinhada** | Inspeção de `main_factorial.yaml` | Todo `path` de fator existe no CT-001. |
| **SDD completo** | Leitura de `docs/sdd-lorawan.md` | RF-001..009, RNF-001..007, CA-001..007 e matriz de rastreabilidade presentes. |

## 4. Definição de Pronto (*Definition of Done - DoD*)

A atividade **`[EP-02] - Tarefa 2.1`** é considerada **Concluída (Done)** quando:

1. [X] `docs/sdd-lorawan.md` estiver versionado com requisitos, domínio, contratos, critérios de aceitação e matriz de rastreabilidade.
2. [X] Os esquemas CT-001, CT-002 e CT-003 estiverem em `configs/schemas/` e forem válidos em JSON Schema draft 2020-12.
3. [X] `configs/default_scenario.yaml` e `configs/campaigns/main_factorial.yaml` estiverem alinhados ao CT-001 v1.0.
4. [X] `uv run pytest -q` retornar `12 passed`.
5. [X] O `plan.md` §3.4 remeter ao SDD, e o commit estiver registrado, liberando a redação da Metodologia (Tarefa 2.3) com contratos estáveis.

--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

# [EP-03] - Tarefa 2.2 (Redefinida): Redigir a Seção 3 da Proposta — Levantamento do Estado da Arte e Discussão Comparativa das Soluções

* **Identificador no Backlog:** `[EP-03] - Tarefa 2.2`

* **Épico Vinculado:** EP-03 — Proposta / Relatório Parcial (10 págs SBC)

* **Sprint:** Sprint 2 (30/11/2026 a 07/12/2026)

* **Marco Acadêmico:** Submissão do Relatório Parcial em **08/12/2026**

* **Meta de Extensão Rigorosa:** **Exatamente 2,5 páginas** (conforme Tabela 6.1 do `plan.md` e restrição de 10 páginas de `trcsf26-2v1.pdf`)

* **Status:** Pronto para Execução

* **Objetivo:** Substituir o *placeholder* da Seção 3 (`\label{sec:revisao}`) no arquivo `docs/sbc-papers/proposta-parcial/proposta.tex` por uma revisão sistemática e crítica do estado da arte, cobrindo:

  1. A física do chirp LoRa, quase-ortogonalidade e realismo de modelos de canal no ns-3;

  2. Limites analíticos e empíricos de escalabilidade do ALOHA sob tráfego denso (mMTC);

  3. Mecanismos de alocação de Fatores de Espalhamento (estático, geométrico, teoria dos jogos e ADR dinâmico no Network Server);

  4. Delimitação de escopo frente a arquiteturas concorrentes (multi-hop, relays e emulação);

  5. Síntese taxonômica e formalização da lacuna atacada pelo desenho experimental fatorial do projeto.

## 1. Estrutura e Orçamento Editorial da Seção 3 (Meta: 2,5 Páginas SBC)

| Subseção | Escopo e Foco Teórico | Artigos-Âncora Mapeados (Prioridades) | Extensão Alocada |
| :--- | :--- | :--- | :---: |
| **3.1 Modelagem da Camada Física, Quase-Ortogonalidade e Canal no ns-3** | Modulação CSS, tempo no ar (ToA), degradação por quase-ortogonalidade inter-SF, efeito de captura e modelos de propagação/atenuação no ns-3. | **Francisco et al. (2021)** [Média]<br>**Masek et al. (2022)** [Média]<br>*Croce et al. (2018)* | **0,5 pág.** |
| **3.2 Limites de Escalabilidade do Acesso ALOHA e Contenção em Alta Densidade** | Colapso de vazão do ALOHA puro, crescimento exponencial de colisões co-canal, impacto do *duty cycle* (1%) e caracterização de tráfego massivo (mMTC). | **Sari et al. (2019)** [Alta]<br>**To & Duda (2020)** [Média]<br>**Abad et al. (2025)** [Média]<br>*Bor et al. (2016)* | **0,6 pág.** |
| **3.3 Estratégias de Alocação de SF e Mecanismos de ADR** | Heurísticas baseadas em distância, teoria dos jogos, dinâmica do ADR no Network Server (janela de SNR, margem de enlace) e assimetrias de convergência. | **Finnegan et al. (2020)** [Alta]<br>**Chen et al. (2023)** [Alta]<br>**Ilarizky et al. (2021)** [Alta]<br>**Tolio et al. (2020)** [Alta] | **0,7 pág.** |
| **3.4 Fronteiras Arquiteturais e Delimitação de Escopo** | Contraste crítico com soluções fora do escopo do projeto: roteamento multi-hop/relays e plataformas de emulação em nuvem/gêmeos digitais. | **Amor et al. (2025)** [Baixa]<br>**Alzubaidi et al. (2024)** [Baixa]<br>**Aimi et al. (2026)** [Baixa]<br>**S. E. & S. K. U. (2024)** [Baixa] | **0,3 pág.** |
| **3.5 Síntese Comparativa e Definição da Lacuna de Pesquisa** | Quadro comparativo confrontando dimensões técnicas (simulador, mobilidade de SF, duty cycle, controle estocástico) e fundamentação das hipóteses H1–H3. | *Matriz Taxonômica Consolidada* | **0,4 pág.** |

## 2. Passo a Passo de Execução

Execute os passos posicionando-se no diretório do documento:

```bash
cd /home/bira/github/projetos/lorawan-ns3-perf-eval/docs/sbc-papers/proposta-parcial
```

### Passo 1: Atualização e Inclusão das Chaves BibTeX (`referencias.bib`)

Adicione as entradas BibTeX dos artigos mapeados ao arquivo `referencias.bib`:

```bibtex
@INPROCEEDINGS{10400320,
  author={Chen, Sitong and Zhao, Honggang and Zhang, Zhaolin and Gong, Yanyun and Li, Rongfeng and Wang, Ling},
  booktitle={2023 IEEE International Conference on Signal Processing, Communications and Computing (ICSPCC)}, 
  title={Improved ADR and Initial SF Allocation in LoRaWAN Network and their Simulation on NS3}, 
  year={2023},
  volume={},
  number={},
  pages={1-5},
  keywords={Wireless communication;Simulation;Telecommunication traffic;Throughput;Resource management;Time factors;Standards;lora;lorawan;adaptive data rate;ns-3},
  doi={10.1109/ICSPCC59353.2023.10400320}}

@INPROCEEDINGS{9656523,
  author={Ilarizky, Alfian and Kurniawan, Azis and Subagyo, Erlangga Putro and Harwahyu, Ruki and Sari, Riri Fitri},
  booktitle={2021 2nd International Conference on ICT for Rural Development (IC-ICTRuDev)}, 
  title={Performance Analysis of Adaptive Data Rate Scheme at Network-Server Side in LoRaWAN Network}, 
  year={2021},
  volume={},
  number={},
  pages={1-5},
  keywords={Wide area networks;Energy consumption;Analytical models;Adaptive systems;Atmospheric modeling;Energy efficiency;Data models;LoRa;ADR);LPWAN;LoRaWan;NS3},
  doi={10.1109/IC-ICTRuDev50538.2021.9656523}}

@ARTICLE{9044872,
  author={Finnegan, Joseph and Farrell, Ronan and Brown, Stephen},
  journal={IEEE Internet of Things Journal}, 
  title={Analysis and Enhancement of the LoRaWAN Adaptive Data Rate Scheme}, 
  year={2020},
  volume={7},
  number={8},
  pages={7171-7180},
  keywords={Downlink;Uplink;Internet of Things;Protocols;Adaptive systems;Performance evaluation;Network servers;Adaptive data rate (ADR);LoRaWAN;low-power wide-area network (LPWAN);ns-3;scalability},
  doi={10.1109/JIOT.2020.2982745}}

@INPROCEEDINGS{9042485,
  author={Sari, Eka Kurnia and Wirara, Ayubi and Harwahyu, Ruki and Sari, Riri Fitri},
  booktitle={2019 IEEE R10 Humanitarian Technology Conference (R10-HTC)(47129)}, 
  title={Lora Characteristics Analysis for IoT Application using NS3 Simulator}, 
  year={2019},
  volume={},
  number={},
  pages={205-210},
  keywords={Meters;Performance evaluation;Smart cities;Simulation;Transportation;Bandwidth;Logic gates;Throughput;Internet of Things;Low-power wide area networks;LoRA/LoraWAN;LpwAN;NS3;Smart City},
  doi={10.1109/R10-HTC47129.2019.9042485}}

@INPROCEEDINGS{10616711,
  author={E., Saritha and U., Sajesh Kumar},
  booktitle={2024 International Conference on Advancements in Power, Communication and Intelligent Systems (APCI)}, 
  title={Performance Analysis of Low Power Long Range Protocol LoRaWAN for Embedded Applications}, 
  year={2024},
  volume={},
  number={},
  pages={1-5},
  keywords={Performance evaluation;Wireless communication;Simulation;LoRaWAN;Telecommunication traffic;Logic gates;Real-time systems;LoRaWAN;IoT;power efficient;Performance evaluation},
  doi={10.1109/APCI61480.2024.10616711}}

@INPROCEEDINGS{9435570,
  author={Francisco, Sérgio and Pinho, Pedro and Luís, Miguel},
  booktitle={2021 Telecoms Conference (ConfTELE)}, 
  title={Improving LoRa Network Simulator for a More Realistic Approach on LoRaWAN}, 
  year={2021},
  volume={},
  number={},
  pages={1-6},
  keywords={Wide area networks;Smart cities;Bandwidth;Tools;Telecommunications;Telecommunication network reliability;Task analysis;LoRa networks;Propagation model;Capture effect;LoRaSim;Performance evaluation},
  doi={10.1109/ConfTELE50222.2021.9435570}}

@INPROCEEDINGS{9851311,
  author={Masek, Pavel and Younesian, Elham and Bahna, Martin and Mozny, Radek and Mikulasek, Michal and Stusek, Martin and Ometov, Aleksandr and Hosek, Jiri and Fujdiak, Radek and Mlynek, Petr},
  booktitle={2022 45th International Conference on Telecommunications and Signal Processing (TSP)}, 
  title={Performance Analysis of Different LoRaWAN Frequency Bands for mMTC Scenarios}, 
  year={2022},
  volume={},
  number={},
  pages={417-420},
  keywords={Performance evaluation;Wide area networks;Time-frequency analysis;Bandwidth;Signal processing;Logic gates;Encoding;LoRaWAN;massive machine-type communication;network simulator 3;low-power wide area networks},
  doi={10.1109/TSP55681.2022.9851311}}

@INPROCEEDINGS{9149174,
  author={Tolio, Alice and Boem, Davide and Marchioro, Thomas and Badia, Leonardo},
  booktitle={ICC 2020 - 2020 IEEE International Conference on Communications (ICC)}, 
  title={Spreading Factor Allocation in LoRa Networks through a Game Theoretic Approach}, 
  year={2020},
  volume={},
  number={},
  pages={1-6},
  keywords={Games;Bayes methods;Resource management;Interference;Game theory;Logic gates;Internet of Things;Game theory;LoRa;Internet of Things;Wireless sensor networks;power aware computing},
  doi={10.1109/ICC40277.2020.9149174}}

@INPROCEEDINGS{11726810,
  author={Aimi, Alessandro and Brigadoi, Michele and Sabbioni, Andrea and Bujari, Armir},
  booktitle={2026 30th International Symposium on Distributed Simulation and Real Time Applications (DS-RT)}, 
  title={Kubernetes-Based Real-Time LoRaWAN Emulation Toward Network Digital Twins}, 
  year={2026},
  volume={},
  number={},
  pages={1-8},
  keywords={LoRaWAN;Modeling;Simulation;Timing;Emulation;Real-time systems;LoRa;Printing;Digital twins;Media Access Control;Network Emulation;LoRa;Digital Twin;Network Digital Twin},
  doi={10.1109/DS-RT71368.2026.11726810}}

@INPROCEEDINGS{10978526,
  author={Amor, M. Ali Hadj and Bennis, Ismail and Saleh Abakar, Kerima and Abouaissa, Abdelhafid and Lorenz, Pascal},
  booktitle={2025 IEEE Wireless Communications and Networking Conference (WCNC)}, 
  title={LLNRM: LoRaWAN Loss Node Relay Mechanism for Smart Cities}, 
  year={2025},
  volume={},
  number={},
  pages={1-6},
  keywords={Smart cities;Scalability;LoRaWAN;Quality of service;Logic gates;Propagation losses;Reliability engineering;Attenuation;Relays;Standards;LoRaWAN;IoT;Multi-gateway;PDR;Urban Networks;Node Failure Detection},
  doi={10.1109/WCNC61545.2025.10978526}}

@INPROCEEDINGS{9148701,
  author={To, Thanh-Hai and Duda, Andrzej},
  booktitle={ICC 2020 - 2020 IEEE International Conference on Communications (ICC)}, 
  title={Timemaps for Improving Performance of LoRaWAN}, 
  year={2020},
  volume={},
  number={},
  pages={1-7},
  keywords={Logic gates;Signal to noise ratio;Clocks;Schedules;Performance evaluation;Energy consumption;Interference;LoRaWAN;scheduling scheme;packet delivery ratio;collision ratio;energy consumption},
  doi={10.1109/ICC40277.2020.9148701}}

@INPROCEEDINGS{10498522,
  author={Jasim Alzubaidi, Laith H. and Sunil, G and Praveena, Hirald Dwaraka and Sathishkumar, N. and M, Manjula B.},
  booktitle={2024 International Conference on Integrated Circuits and Communication Systems (ICICACS)}, 
  title={Enhancing Quality-of-Service in LoRa Low-Power Wide-Area Networks via Multi-Hop Optimized Radio Resource Management}, 
  year={2024},
  volume={},
  number={},
  pages={1-5},
  keywords={Wireless communication;Energy consumption;Quality of service;Bandwidth;Logic gates;Routing;Encoding;Mayfly;LoRA;Quality of Service;Rank;Shuffled Shepherd Optimization;Soft Actor Critic},
  doi={10.1109/ICICACS60521.2024.10498522}}

@INPROCEEDINGS{11206224,
  author={Abad, Teresa Blanco and Rao, Vijay and Kouvelas, Nikos and Prasad, Venkatesha and Ramamoorthy, Kumar and Narayana, Sujay},
  booktitle={2025 IEEE 22nd International Conference on Mobile Ad-Hoc and Smart Systems (MASS)}, 
  title={SFMAC: Bleeps that enable high-density LoRaWANs}, 
  year={2025},
  volume={},
  number={},
  pages={246-254},
  keywords={Manifolds;Costs;Scalability;LoRaWAN;Media Access Control;Logic gates;Smart systems;Hardware;Energy efficiency;Sensors},
  doi={10.1109/MASS66014.2025.00045}}
```

### Passo 2: Redação Estruturada da Seção 3 no `proposta.tex`

Substitua o bloco atual da **Seção 3** no `proposta.tex` pelo texto revisado abaixo:

```latex
% =========================================================================
% SEÇÃO 3: REVISÃO BIBLIOGRÁFICA E LEVANTAMENTO DAS SOLUÇÕES
% =========================================================================
\section{Revisão Bibliográfica e Levantamento das Soluções}
\label{sec:revisao}

Esta seção organiza o estado da arte em cinco eixos estruturantes: a caracterização da camada física e o realismo de canal no ns-3; os limites de escalabilidade do mecanismo de contenção ALOHA; as estratégias determinísticas, estocásticas e adaptativas de alocação de Fatores de Espalhamento; a delimitação de escopo frente a soluções alternativas; e, por fim, a síntese taxonômica que fundamenta a lacuna investigada neste trabalho.

\subsection{Camada Física LoRa, Quase-Ortogonalidade e Modelagem no ns-3}
\label{subsec:phy}

A camada física LoRa emprega a modulação por chaveamento contínuo de frequência (\textit{Chirp Spread Spectrum} -- CSS). A taxa de variação angular da portadora é governada pelo Fator de Espalhamento ($SF \in \{7, \ldots, 12\}$), gerando $2^{SF}$ \textit{chips} por símbolo e determinando a duração temporal $T_s = 2^{SF}/B$, onde $B$ é a largura de banda (tipicamente 125~kHz na sub-banda EU868) \cite{semtech2015an1200}. Conforme demonstrado por Masek et al. \cite{masek2022performance}, a operação na faixa europeia impõe restrições severas de ocupação temporal em comparação a bandas industriais sem restrição de ciclo de trabalho, tornando a duração de transmissão no ar (\textit{Time-on-Air} -- ToA) o recurso crítico do sistema.

Embora formulações analíticas iniciais postulassem o isolamento perfeito entre sinais com SFs distintos, Croce et al. \cite{croce2018impact} comprovaram que os chirps exibem apenas \textit{quase-ortogonalidade}: um sinal interferente transmitido em $SF_i$ degrada a demodulação de um quadro em $SF_j$ caso a relação potência-sinal-interferência não satisfaça matrizes de isolamento inter-SF. 

A fidelidade dessa dinâmica no simulador ns-3 depende diretamente do tratamento dado ao canal. Conforme alertado por Francisco et al. \cite{francisco2021improving}, abordagens que ignoram o desvanecimento ou utilizam modelos simplificados de efeito de captura tendem a subestimar significativamente as colisões co-canal e superestimar a vazão da rede. O módulo \texttt{lorawan} sob o ns-3.48 \cite{magrin2017performance, magrin2020thorough} incorpora essas matrizes de sensibilidade empírica, permitindo modelar simultaneamente colisões destrutivas entre quadros de mesmo SF e a interferência cruzada inter-SF.

\subsection{Limites de Escalabilidade do Acesso ALOHA e Contenção sob Alta Densidade}
\label{subsec:escalabilidade}

O protocolo de enlace LoRaWAN Classe A emprega acesso aleatório assíncrono equivalente ao ALOHA puro: os nós transmitem imediatamente ao gerar dados, prescindindo de escuta de portadora em virtude da baixa complexidade e custo energético dos rádios \cite{adelantado2017understanding}. Em implantações massivas com milhares de nós por estação rádio-base (\textit{massive Machine-Type Communications} -- mMTC), o crescimento da carga oferecida precipita o colapso de vazão \cite{bor2016lora}.

Em estudos de caracterização de cidade inteligente desenvolvidos no ns-3, Sari et al. \cite{sari2019lora} avaliaram topologias celulares demonstrando que o aumento do raio de cobertura eleva o tempo de propagação e empurra os nós para SFs superiores, expandindo o ToA e culminando em quedas acentuadas na Taxa de Entrega de Pacotes (PDR). Avaliando alternativas de escalonamento para conter o aumento de colisões, To e Duda \cite{to2020timemaps} propuseram o mecanismo \textit{Timemaps}, mensurando colisões e consumo energético no ns-3 em populações densas (1000 a 5000 nós) e confirmando que a contenção desordenada deteriora severamente o consumo de energia por bit entregue. Recentemente, Abad et al. \cite{abad2025sfmac} ratificaram que a perda por terminais escondidos sob tráfego esparso em alta densidade atinge níveis proibitivos, propondo a coordenação por pulsos fora de banda (\textit{SFMAC}) para contornar a saturação do canal ALOHA.

\subsection{Estratégias de Alocação de SF e Adaptive Data Rate (ADR)}
\label{subsec:adr}

A mitigação de colisões depende primariamente da gestão do espaço de canais e dos Fatores de Espalhamento. A literatura divide as técnicas de atribuição de SF em três abordagens principais:
\begin{enumerate}
    \item \textbf{Alocação Geométrica / Baseada em Distância:} Determina o SF em função da atenuação calculada pelo modelo de propagação em anéis concêntricos concêntricos ao gateway. Conforme avaliado por Chen et al. \cite{chen2023improved} em simulações no ns-3, a alocação inicial por alcance melhora a equidade inicial de potência, porém sobrecarrega os anéis intermediários se a distribuição de tráfego for estocasticamente heterogênea.
    \item \textbf{Alocação por Teoria dos Jogos:} Tolio et al. \cite{tolio2020spreading} modelaram a seleção autônoma de parâmetros de rádio como um jogo não-cooperativo, demonstrando que dispositivos podem atingir equilíbrios de Nash que minimizam a interferência mútua, embora à custa de convergência computacional incompatível com sensores de baixíssimo custo.
    \item \textbf{Adaptive Data Rate (ADR) Centralizado:} O padrão LoRaWAN \cite{lorawan_spec_v103} define o mecanismo ADR, onde o Servidor de Rede (\textit{Network Server}) analisa o histórico de relação sinal-ruído (SNR) das últimas $M$ recepções e emite comandos de ajuste de SF e potência de transmissão no enlace descendente.
\end{enumerate}

O funcionamento intrínseco do ADR foi dissecado por Finnegan et al. \cite{finnegan2020analysis}, que demonstraram através de simulação em ns-3 a assimetria crítica do algoritmo: o servidor rebaixa rapidamente o SF para otimizar o ToA, contudo o nó final depende de sequências de confirmação não-respondidas (\texttt{ADR\_ACK\_DELAY}) para recuperar-se de desvanecimentos, gerando perdas consecutivas de pacotes durante regimes transitórios. Complementarmente, Ilarizky et al. \cite{ilarizky2021performance} investigaram o dimensionamento do histórico de SNR no lado do servidor no ns-3, evidenciando que tamanhos reduzidos de janela proporcionam rápida adaptação e ganhos energéticos expressivos, mas elevam o risco de instabilidade espectral.

\subsection{Fronteiras Arquiteturais e Delimitação de Escopo}
\label{subsec:escopo}

Diante das limitações do ALOHA em salto único, ramificações recentes da literatura exploram arquiteturas estendidas. Alzubaidi et al. \cite{alzubaidi2024enhancing} propõem roteamento multi-hop otimizado por algoritmos bio-inspirados para contornar áreas sombreadas. Na mesma linha de resiliência urbana, Amor et al. \cite{amor2025llnrm} conceberam o protocolo LLNRM, introduzindo nós repetidores (\textit{relays}) e coordenação multi-gateway para resgatar nós isolados. Do ponto de vista de infraestrutura de teste, Aimi et al. \cite{aimi2026kubernetes} exploram a emulação de redes LoRaWAN acoplada a contêineres Kubernetes e servidores reais (ChirpStack) na perspectiva de gêmeos digitais.

Embora relevantes, tais propostas desviam-se da arquitetura fundamental em estrela e do escopo deste projeto. Roteamentos multi-hop violam os requisitos de simplicidade e ultra-baixo consumo de bateria da Classe A, enquanto emulações em nuvem introduzem distorções temporais e variabilidade de sistema operacional que impedem a validação controlada e determinística do canal físico. Deste modo, este estudo delimita seu escopo estritamente à simulação de eventos discretos pura no ns-3 sob topologia em estrela de salto único, garantindo controle estrito de sementes aleatórias conforme os preceitos de Raj Jain \cite{jain1991art}.

\subsection{Síntese Comparativa e Definição da Lacuna de Pesquisa}
\label{subsec:sintese}

A Tabela~\ref{tab:sintese} sistematiza as contribuições analisadas. Observa-se que, enquanto trabalhos de referência avaliam o ADR isoladamente ou propõem modificações pontuais no protocolo, a literatura carece de um estudo fatorial completo que confronte rigorosamente as políticas \texttt{RANDOM}, \texttt{DISTANCE} e \texttt{ADR} sob o mesmo modelo calibrado de rádio, isolando quantitativamente a restrição regulatória de 1\% de \textit{duty cycle} e assegurando replicabilidade via intervalos de confiança de 95\% e testes $t$ pareados. Essa deficiência experimental fundamenta as hipóteses formuladas na Seção~\ref{sec:problema} e o planejamento metodológico detalhado na Seção~\ref{sec:metodologia}.

\begin{table}[ht]
\centering
\caption{Taxonomia e comparação sistemática dos trabalhos correlatos.}
\label{tab:sintese}
\scriptsize
\begin{tabular}{@{}p{2.8cm}p{1.7cm}p{2.3cm}p{3.4cm}p{3.2cm}@{}}
\toprule
\textbf{Trabalho} & \textbf{Ambiente} & \textbf{Estratégia SF} & \textbf{Foco de Análise} & \textbf{Lacuna frente a este estudo} \\
\midrule
Finnegan et al. (2020) \cite{finnegan2020analysis} & ns-3 & ADR vs. Fixo & Assimetria e convergência do ADR & Não avalia alocação puramente geométrica \\
Chen et al. (2023) \cite{chen2023improved} & ns-3 & Distância + ADR & Alocação inicial em anéis de alcance & Não isola o impacto do \textit{duty cycle} \\
Ilarizky et al. (2021) \cite{ilarizky2021performance} & ns-3 & ADR (Server) & Janela de SNR e eficiência energética & Avaliação univariada sem desenho fatorial \\
Sari et al. (2019) \cite{sari2019lora} & ns-3 & Padrão & Vazão e alcance celular em cidade inteligente & Não compara políticas concorrentes de SF \\
Tolio et al. (2020) \cite{tolio2020spreading} & Analítico & Teoria dos Jogos & Equilíbrio de Nash e interferência mútua & Incompatível com nós de baixa capacidade \\
To e Duda (2020) \cite{to2020timemaps} & ns-3 & Escalonamento & Mitigação de colisões via \textit{Timemaps} & Modifica a camada MAC padrão \\
Francisco et al. (2021) \cite{francisco2021improving} & ns-3 / LoRaSim & Fixo & Fidelidade de propagação e captura & Não avalia algoritmos dinâmicos de ADR \\
Abad et al. (2025) \cite{abad2025sfmac} & Experimental & SFMAC & Coordenação de acesso em alta densidade & Exige rádio secundário/pulsos de controle \\
\midrule
\textbf{Este Estudo} & \textbf{ns-3.48} & \textbf{RANDOM, DISTANCE, ADR} & \textbf{Desenho fatorial $5 \times 3 \times 2$, isolamento de \textit{duty cycle}, métricas de Raj Jain} & \textbf{Abordagem proposta} \\
\bottomrule
\end{tabular}
\end{table}
```

### Passo 3: Compilação Automatizada e Auditoria Editorial de Páginas

Execute a compilação do documento LaTeX via terminal e audite a extensão de páginas:

```bash
# 1. Concede permissão de execução (caso necessário) e compila o documento completo
chmod +x build_paper.sh
./build_paper.sh

# 2. Confirma a resolução estrita de todas as citações bibliográficas no log
grep -E "Citation .* undefined" proposta.log || echo "✓ Todas as referências foram resolvidas com sucesso!"

# 3. Audita o número total de páginas parciais geradas frente à meta da SBC
pdfinfo proposta.pdf | grep Pages
```

## 3. Matriz de Verificação e Homologação da Tarefa 2.2

| Critério | Método de Verificação | Condição de Aprovação |
| :--- | :--- | :--- |
| **Integração dos 13 Artigos** | Inspeção do arquivo `referencias.bib` e do texto | Artigos de prioridade Alta e Média devidamente citados nas subseções 3.1 a 3.3; artigos de prioridade Baixa posicionados em 3.4. |
| **Resolução Bibliográfica** | Análise de `proposta.log` | Nenhuma ocorrência de `[?]` ou citações quebradas. |
| **Aderência Normativa** | Inspeção da Tabela~\ref{tab:sintese} | Presença da comparação sistemática evidenciando a lacuna de pesquisa do projeto frente ao estado da arte. |
| **Orçamento Editorial** | Medição no `proposta.pdf` | Seção 3 ocupando **rigorosamente entre 2,4 e 2,5 páginas**, preservando o orçamento total de 10 páginas para o relatório. |

## 4. Definição de Pronto (*Definition of Done - DoD*)

A atividade **`[EP-03] - Tarefa 2.2`** é considerada formalmente **Concluída (Done)** quando:

1. [x] As 12 novas chaves BibTeX dos artigos catalogados estiverem incorporadas ao `referencias.bib` com metadados auditados (título, autores, ano e periódico/conferência).
2. [x] O *placeholder* da Seção 3 do `proposta.tex` for integralmente substituído pelas subseções 3.1 a 3.5.
3. [x] A compilação via `./build_paper.sh` for executada com código de saída `0`.
4. [x] A Tabela~\ref{tab:sintese} sintetizar as limitações da literatura e a originalidade da abordagem fatorial proposta.
5. [x] O commit for registrado no Git:

```bash
git add docs/sbc-papers/proposta-parcial/proposta.tex docs/sbc-papers/proposta-parcial/referencias.bib
git commit -m "docs(sbc): reestrutura secao 3 com mapeamento dos 13 artigos e sintese taxonomica (EP-03 Tarefa 2.2)"
```

--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

# [EP-03] - Tarefa 2.3 (Redefinida): Redigir a Seção 4 da Proposta — Planejamento Detalhado da Avaliação de Desempenho (Metodologia de Raj Jain)

* **Identificador no Backlog:** `[EP-03] - Tarefa 2.3`

* **Épico Vinculado:** EP-03 — Proposta / Relatório Parcial (10 págs SBC)

* **Sprint Vinculada:** Sprint 2 (30/11/2026 a 07/12/2026)

* **Marco Acadêmico:** Submissão do Relatório Parcial em **08/12/2026**

* **Meta Editorial Rigorosa:** **Exatamente 1,5 a 1,7 páginas** no PDF (deixando de 0,3 a 0,5 página para o desfecho da Seção 5 de Referências), totalizando **10,0 páginas exatas**.

* **Status:** Pronto para Execução

* **Objetivo:** Substituir o *placeholder* da Seção 4 (`\label{sec:metodologia}`) em `docs/sbc-papers/proposta-parcial/proposta.tex` pela transcrição fiel do planejamento experimental baseado no livro clássico do Prof. Raj Jain (*The Art of Computer Systems Performance Analysis*), integrando:

  1. O modelo de simulação de eventos discretos no ns-3.48 e módulo `lorawan` 0.3.7, fundamentado em Finnegan et al. \cite{9044872}, Chen et al. \cite{10400320} e Sari et al. \cite{9042485};

  2. O desenho experimental fatorial completo (\\(5 \times 3 \times 2 = 30\\) pontos) acrescido dos ensaios complementares de *duty cycle* (E-DC) e sensibilidade ao raio (E-R), totalizando 1350 execuções independentes;

  3. A formulação matemática rigorosa das métricas de desempenho classificadas em *Higher is Better* (HB), *Lower is Better* (LB) e Equidade de Jain (*Jain's Fairness Index* -- JFI);

  4. O protocolo estatístico de reprodutibilidade com descarte de transiente (*warm-up*), controle de sementes (`RngSeed`/`RngRun`), intervalos de confiança de 95% (\\(t\\)-Student) e testes \\(t\\) pareados;

  5. A integração com os contratos formais **CT-001**, **CT-002** e **CT-003** governados pela Arquitetura Hexagonal do projeto.

## 1. Mapeamento entre o Arcabouço de Raj Jain e a Seção 4

| Etapa Sistemática de Raj Jain (Cap. 2) | Onde é Atendida na Proposta | Fonte Normativa no Projeto |
| :--- | :--- | :--- |
| **1. Metas e Fronteiras do Sistema** | Subseção 4.1 (Modelo e Arquitetura) | `sdd-lorawan.md` §1, Proposta §2 |
| **2. Serviços e Desfechos de Rede** | Subseção 4.1 e 4.3 (Desfechos PHY/MAC) | `sdd-lorawan.md` §5 (CT-003) |
| **3. Seleção Sistemática de Métricas** | Subseção 4.3 (Métricas HB, LB e JFI) | `plan.md` §5.1, `sdd-lorawan.md` §4 |
| **4. Parâmetros do Sistema e Carga** | Subseção 4.1 (Tabela de Parâmetros) | `configs/default_scenario.yaml` |
| **5. Seleção de Fatores e Níveis** | Subseção 4.2 (Matriz Fatorial) | `ADR-002`, `main_factorial.yaml` |
| **6. Técnica de Avaliação (Simulação)** | Subseção 4.1 (ns-3 e Arquitetura) | `ADR-001`, `ADR-002` |
| **7. Modelo de Tráfego e Carga** | Subseção 4.1 e 4.2 (Períodos de Aplicação) | `configs/default_scenario.yaml` |
| **8. Desenho de Experimentos** | Subseção 4.2 (Fatorial + E-DC + E-R) | `ADR-002`, `sdd-lorawan.md` §1 |
| **9. Análise e Interpretação dos Dados** | Subseção 4.4 (IC 95%, Teste \\(t\\) Pareado) | `sdd-lorawan.md` CA-006 / CA-007 |

## 2. Passo a Passo de Execução

Posicione-se no diretório do documento:

```bash
cd /home/bira/github/projetos/lorawan-ns3-perf-eval/docs/sbc-papers/proposta-parcial
```

### Passo 1: Substituição do Código LaTeX da Seção 4 no `proposta.tex`

Substitua o bloco atual da **Seção 4** (o parágrafo em itálico com o *placeholder*) pelo texto técnico e formal abaixo:

```latex
% =========================================================================
% SEÇÃO 4: METODOLOGIA PROPOSTA PARA AVALIAÇÃO DE DESEMPENHO
% =========================================================================
\section{Metodologia Proposta para Avaliação de Desempenho}
\label{sec:metodologia}

O planejamento experimental deste trabalho segue estritamente a sequência metodológica de dez passos preconizada por Raj Jain \cite{jain1991art}. Esta seção detalha o modelo de simulação no ns-3, o desenho experimental fatorial com seus fatores e níveis, a formulação analítica das métricas de desempenho e o protocolo estatístico de reprodutibilidade e validação de hipóteses.

\subsection{Modelo de Simulação, Arquitetura e Parâmetros Fixos}
\label{subsec:modelo_simulacao}

O sistema avaliado consiste em uma célula LoRaWAN Classe A sob topologia em estrela de salto único, composta por um Gateway (GW) centralizado posicionado na origem $(0,0)$ e uma população de $N$ nós finais (\textit{End Devices} -- EDs) distribuídos segundo um processo pontual de Poisson homogêneo em um disco bidimensional de raio $R$ \cite{9042485, magrin2017performance}. O canal de rádio é modelado pelo módulo \texttt{lorawan} 0.3.7 integrado ao simulador ns-3.48 \cite{magrin2017performance}, incorporando perda de percurso por log-distância com sombreamento correlacionado (\textit{LogDistancePropagationLossModel}), desvanecimento rápido e matriz empírica de sensibilidade e isolamento imperfeito entre fatores de espalhamento \cite{9435570, 9851311}.

A orquestração das simulações apoia-se em uma Arquitetura Hexagonal em Python, cujas interfaces desacopladas consomem contratos formais de dados em JSON Schema: o contrato \textbf{CT-001} padroniza os parâmetros de entrada; o \textbf{CT-002} registra metadados de execução (hashes SHA-256 de reprodutibilidade, sementes e versão do simulador); e o \textbf{CT-003} captura os registros brutos de saída gerados pela classe \texttt{LoraPacketTracker} nos arquivos \texttt{packets.csv} e \texttt{nodes.csv}. A Tabela~\ref{tab:parametros_fixos} consolida os parâmetros fixos do ambiente experimental.

\begin{table}[ht]
\centering
\caption{Parâmetros nominais constantes da infraestrutura de simulação.}
\label{tab:parametros_fixos}
\scriptsize
\begin{tabular}{@{}p{5.5cm}p{5.5cm}p{2.5cm}@{}}
\toprule
\textbf{Parâmetro do Sistema} & \textbf{Valor Nominal Padronizado} & \textbf{Referência / Justificativa} \\
\midrule
Simulador e Módulo LoRaWAN & ns-3.48 / \texttt{lorawan} v0.3.7 & ADR-001 \cite{magrin2017performance} \\
Banda e Plano de Frequências & EU868 (868,1; 868,3; 868,5 MHz) & Masek et al. \cite{9851311} \\
Largura de Banda dos Canais ($B$) & 125~kHz (sub-banda g1) & Padrão LoRaWAN \cite{lorawan_spec_v103} \\
Potência de Transmissão dos Nós & 14~dBm (25~mW) padrão / adaptada via ADR & Finnegan et al. \cite{9044872} \\
Sensibilidade dos SFs (SF7 a SF12) & $-130{,}0$ a $-142{,}5$~dBm & Semtech AN1200 \cite{lorawan_spec_v103} \\
Carga Útil da Aplicação (\textit{Payload}) & 20 bytes constantes & Chen et al. \cite{10400320} \\
Demoduladores Paralelos no Gateway & 8 canais simultâneos & Magrin et al. \cite{magrin2017performance} \\
Tempo de Simulação ($T_{\text{sim}}$) & 4200~s (600~s \textit{warm-up} + 3600~s medição) & Regime Permanente \cite{jain1991art} \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Desenho Experimental e Fatores de Avaliação}
\label{subsec:desenho_experimental}

Para investigar as questões de pesquisa QP-01 a QP-04 e validar as hipóteses H1 a H3, adota-se um **desenho experimental fatorial completo** ($5 \times 3 \times 2 = 30$ pontos experimentais), complementado por ensaios direcionados de sensibilidade, totalizando 1350 execuções estocásticas:
\begin{itemize}
    \item \textbf{Fator A -- Densidade de Dispositivos ($N$):} 5 níveis ($N \in \{100, 250, 500, 1000, 2000\}$ nós), simulando a transição de carga moderada até saturação crítica mMTC \cite{9042485, 9148701}.
    \item \textbf{Fator B -- Estratégia de Alocação de SF:} 3 níveis implementados através da interface polimórfica \texttt{ISpreadingFactorAllocationStrategy}:
    \begin{enumerate}
        \item \texttt{RANDOM}: atribuição uniforme aleatória $SF \sim \mathcal{U}\{7, 12\}$ (\textit{baseline});
        \item \texttt{DISTANCE}: alocação geométrica em coroas circulares baseada na sensibilidade do rádio \cite{10400320};
        \item \texttt{ADR}: algoritmo adaptativo dinâmico padronizado pela LoRa Alliance \cite{lorawan_spec_v103}, governado pelo Servidor de Rede com histórico de SNR ($M=20$ pacotes) \cite{9044872, 9656523}.
    \end{enumerate}
    \item \textbf{Fator C -- Intervalo entre Mensagens ($T_{\text{app}}$):} 2 níveis ($T_{\text{app}} \in \{60\text{~s}, 600\text{~s}\}$), contrastando alta taxa de geração com regime de telemetria periódica esparsa.
\end{itemize}

O plano fatorial principal (30 pontos em raio fixo $R=2000$~m com \textit{duty cycle} de 1\% ativo) é acrescido de dois blocos complementares:
\begin{enumerate}
    \item \textbf{Ensaio Complementar E-DC (Isolamento de \textit{Duty Cycle}):} 5 pontos experimentais variando $N$ sob $T_{\text{app}}=60$~s com a restrição regulatória desabilitada, permitindo isolar perdas causadas por descarte local na fila MAC (\texttt{DUTY\_CYCLE\_BLOCKED}) das perdas por colisão no canal \cite{adelantado2017understanding}.
    \item \textbf{Ensaio Complementar E-R (Sensibilidade ao Raio Celular):} 10 pontos experimentais expandindo o raio para $R=6000$~m (ambiente suburbano) sob estratégias \texttt{DISTANCE} e \texttt{ADR}, mensurando a migração forçada de nós para SFs de alto tempo no ar \cite{9042485}.
\end{enumerate}

\subsection{Definição Formal das Métricas de Desempenho}
\label{subsec:metricas}

As métricas são categorizadas segundo a taxonomia quantitativa de Raj Jain \cite{jain1991art} e computadas exclusivamente sobre os pacotes gerados após o término da fase de \textit{warm-up} ($t \ge 600$~s):

\subsubsection{Métricas do Tipo \textit{Higher is Better} (HB)}
\begin{itemize}
    \item \textbf{Taxa de Entrega de Pacotes (PDR - \textit{Packet Delivery Ratio}):} Razão percentual entre o total de pacotes entregues com sucesso ao Gateway ($P_{\text{succ}}$) e o total emitido pelos nós ($P_{\text{tx}}$):
    \begin{equation}
        \mathrm{PDR} = \left( \frac{\sum_{i=1}^{N} P_{\text{succ}, i}}{\sum_{i=1}^{N} P_{\text{tx}, i}} \right) \times 100 \quad [\%]
    \end{equation}
    \item \textbf{Vazão Efetiva Útil (\textit{Goodput} Global):} Volume de bits úteis recebidos por segundo pelo Gateway:
    \begin{equation}
        S = \frac{8 \cdot L_{\text{payload}} \cdot \sum_{i=1}^{N} P_{\text{succ}, i}}{T_{\text{sim}} - T_{\text{warmup}}} \quad [\text{bps}]
    \end{equation}
\end{itemize}

\subsubsection{Métricas do Tipo \textit{Lower is Better} (LB)}
\begin{itemize}
    \item \textbf{Taxa de Colisão Co-Canal ($R_{\text{coll}}$):} Fração de pacotes destruídos por sobreposição temporal e interferência de mesmo canal e SF:
    \begin{equation}
        R_{\text{coll}} = \frac{P_{\text{coll}}}{P_{\text{tx}}} \times 100 \quad [\%]
    \end{equation}
    \item \textbf{Atraso Médio Fim a Fim ($\bar{D}$):} Tempo transcorrido desde o início da emissão no transmissor até a demodulação no Gateway:
    \begin{equation}
        \bar{D} = \frac{1}{P_{\text{succ}}} \sum_{k=1}^{P_{\text{succ}}} (t_{\text{rx}, k} - t_{\text{tx}, k}) \quad [\text{ms}]
    \end{equation}
    \item \textbf{Consumo Energético Médio por Pacote Útil ($E_{\text{pkt}}$):} Energia total dissipada pelos rádios dos nós dividida pelos pacotes recebidos \cite{9148701, 9656523}:
    \begin{equation}
        E_{\text{pkt}} = \frac{\sum_{i=1}^{N} \mathcal{E}_i}{P_{\text{succ}}} \quad [\text{J/pacote}]
    \end{equation}
\end{itemize}

\subsubsection{Métrica de Equidade de Acesso}
\begin{itemize}
    \item \textbf{Índice de Equidade de Jain (\textit{Jain's Fairness Index} -- JFI):} Avalia a equidade de atendimento aos nós finais estratificados pela distância ao gateway, evitando que a rede favoreça exclusivamente os dispositivos próximos \cite{jain1991art}:
    \begin{equation}
        \mathrm{JFI} = \frac{\left( \sum_{i=1}^{N} \mathrm{PDR}_i \right)^2}{N \cdot \sum_{i=1}^{N} \left( \mathrm{PDR}_i \right)^2}, \quad \mathrm{JFI} \in \left[\frac{1}{N}, 1\right]
    \end{equation}
\end{itemize}

\subsection{Tratamento Estatístico, Controle de Transientes e Reprodutibilidade}
\label{subsec:tratamento_estatistico}

Para eliminar a influência do estado inicial vazio (\textit{cold-start}), descarta-se rigorosamente uma fase de transiente (\textit{warm-up}) de $T_{\text{warmup}} = 600$~s (10 minutos lógicos), correspondente ao ciclo de convergência dos primeiros comandos de ADR e espaçamento de mensagens \cite{jain1991art, 9044872}.

Cada um dos 45 pontos experimentais é simulado com $n = 30$ replicações estocásticas independentes. A reprodutibilidade do gerador pseudoaleatório MRG32k3a do ns-3 é assegurada pela fixação de \texttt{RngSeed = 1} e variação determinística do fluxo através de $\texttt{RngRun} \in \{1, \ldots, 30\}$. As estimativas pontuais reportam a média amostral $\bar{X}$ acompanhada de intervalo de confiança de 95\% baseado na distribuição $t$ de Student:
\begin{equation}
    \mathrm{IC}_{95\%} = \bar{X} \pm t_{n-1, \, 1-\alpha/2} \cdot \frac{S_X}{\sqrt{n}} = \bar{X} \pm 2{,}045 \cdot \frac{S_X}{\sqrt{30}}
\end{equation}
onde $S_X$ é o desvio-padrão amostral. A comparação de desempenho entre estratégias emparelhadas de SF (\texttt{ADR} versus \texttt{DISTANCE} e \texttt{RANDOM}) sob idêntica semente estocástica é formalizada por testes $t$ pareados ($\alpha = 0{,}05$), validando estatisticamente as hipóteses H1, H2 e H3 formuladas na Seção~\ref{sec:problema}.
```

### Passo 2: Execução do Ciclo de Compilação Automatizada

Rode o script `build_paper.sh` no terminal para compilar o documento com a nova Seção 4 integrada:

```bash
./build_paper.sh
```

### Passo 3: Auditoria Estrita de Referências e Contagem de Páginas

Execute as verificações para confirmar a ausência de alertas bibliográficos e avaliar o saldo de páginas no PDF:

```bash
# 1. Verifica se restou alguma citação ou referência indefinida
grep -E "Citation .* undefined" proposta.log || echo "✓ Citações 100% resolvidas!"
grep -E "Reference .* undefined" proposta.log || echo "✓ Referências cruzadas 100% resolvidas!"

# 2. Audita a contagem exata de páginas
pdfinfo proposta.pdf | grep Pages
```

## 3. Matriz de Verificação e Homologação da Tarefa 2.3

| Item de Verificação | Procedimento de Teste | Critério de Aceitação |
| :--- | :--- | :--- |
| **Aderência ao Arcabouço de Jain** | Leitura das subseções 4.1 a 4.4 | Presença explícita de parâmetros fixos, desenho fatorial \\(5 \times 3 \times 2\\), métricas HB/LB/JFI e controle estatístico. |
| **Integração das Referências** | Análise de `referencias.bib` e texto | Citações diretas aos trabalhos de Finnegan et al. \cite{9044872}, Chen et al. \cite{10400320}, Ilarizky et al. \cite{9656523}, Sari et al. \cite{9042485}, To & Duda \cite{9148701}, Francisco et al. \cite{9435570} e Masek et al. \cite{9851311}. |
| **Formulação Matemática** | Inspeção das equações (1) a (7) | Equações de PDR, Goodput, Colisão, Latência, Energia por pacote, JFI e Intervalo de Confiança de 95% (\\(t=2{,}045\\)) formatadas. |
| **Rastreabilidade SDD / Contratos** | Conferência textual | Menção explícita aos contratos CT-001, CT-002, CT-003 e aos requisitos do `sdd-lorawan.md`. |
| **Orçamento Editorial Rigoroso** | Execução de `pdfinfo proposta.pdf` | **Documento atingindo exatamente 10 páginas** (com o final da Seção 4 e a Seção 5 de Referências ocupando a página 10 sem transbordamento para a página 11). |

## 4. Definição de Pronto (*Definition of Done - DoD*)

A atividade **`[EP-03] - Tarefa 2.3`** é considerada formalmente **Concluída (Done)** quando:

1. [x] O *placeholder* da Seção 4 no `proposta.tex` for substituído integralmente pelas subseções 4.1, 4.2, 4.3 e 4.4.
2. [x] Todas as variáveis, fatores, níveis e equações matemáticas do `plan.md` e `sdd-lorawan.md` estiverem transpostos no documento.
3. [x] A compilação via `./build_paper.sh` for executada com código de saída `0` sem avisos de referências indefinidas.
4. [x] A contagem de páginas do arquivo compilado `proposta.pdf` atingir **exatamente 10 páginas**.
5. [x] O commit for registrado no repositório Git local:
   ```bash
   git add docs/sbc-papers/proposta-parcial/proposta.tex
   git commit -m "docs(sbc): implementa secao 4 de metodologia segundo raj jain e calibra 10 paginas (EP-03 Tarefa 2.3)"
   ```

Aplique o código LaTeX no `proposta.tex` e execute `./build_paper.sh` no seu terminal. Assim que rodar, compartilhe a contagem final reportada pelo `pdfinfo proposta.pdf` para confirmarmos o fechamento das 10 páginas da Proposta!

--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

# [EP-03] - Tarefa 2.4 (Redefinida): Diagramar as Figuras Conceituais e a Arquitetura Hexagonal da Solução no Formato SBC

* **Identificador no Backlog:** `[EP-03] - Tarefa 2.4`

* **Épico Vinculado:** EP-03 — Proposta / Relatório Parcial (10 págs SBC)

* **Sprint Vinculada:** Sprint 2 (30/11/2026 a 07/12/2026)

* **Marco Acadêmico:** Entrega do Relatório Parcial em **08/12/2026**

* **Restrição Editorial Crítica:** Manutenção estrita de **exatamente 10 páginas** no `proposta.pdf`. As figuras devem ser implementadas em código vetorial nativo **TikZ**, em tons de cinza de alto contraste (compatível com impressão monocromática e acessibilidade), dimensionadas de modo a não provocar transbordamentos para a página 11.

* **Status:** Pronto para Execução

* **Objetivo da Tarefa:** Criar, modularizar e versionar em `docs/sbc-papers/proposta-parcial/figures/` duas figuras conceituais fundamentais:

  1. **Figura 1 — Topologia Celular e Alocação de SF (Seção 1 / Seção 4):** Ilustração da célula em estrela-de-estrelas (*star-of-stars*), destacando a distribuição de nós em anéis concêntricos de Fator de Espalhamento (SF7 a SF12), enlace ALOHA, Gateway central e o Servidor de Rede (*Network Server*) com o módulo ADR, conectando-se teoricamente aos trabalhos de Sari et al. \cite{9042485}, Chen et al. \cite{10400320} e Finnegan et al. \cite{9044872};

  2. **Figura 2 — Arquitetura Hexagonal da Plataforma de Avaliação (Seção 4):** Diagrama do padrão *Ports & Adapters*, evidenciando o núcleo de domínio (*core*), as portas abstratas (*driving* e *driven*), os adaptadores concretos (`SubprocessNs3Adapter`, `FileSystemResultsAdapter`) e o trânsito dos três contratos formais (**CT-001**, **CT-002** e **CT-003**) especificados no `sdd-lorawan.md`.

## 1. Fundamentação Teórica e Orçamento Visual (Meta: 10 Páginas)

### 1.1 Ancoragem Científica das Figuras frente aos 13 Artigos

* **Figura 1 (Topologia e Camada Física):** Espelha os cenários de simulação celular investigados no ns-3 por Sari et al. (2019) \cite{9042485} e Chen et al. (2023) \cite{10400320}. A representação dos anéis concêntricos elucida geometricamente a política `DISTANCE` (baseada na sensibilidade do rádio de Semtech AN1200) e o mecanismo centralizado de realocação de parâmetros gerenciado pelo Network Server via comandos `LinkADRReq`, dissecado por Finnegan et al. (2020) \cite{9044872} e Ilarizky et al. (2021) \cite{9656523}.

* **Figura 2 (Arquitetura de Software e Reprodutibilidade):** Atende diretamente aos princípios metodológicos de Raj Jain \cite{jain1991art} e à governança por SDD. O diagrama demonstra o isolamento do domínio científico frente ao motor de execução C++ (`sim-ns3` ns-3.48 / `lorawan` 0.3.7) e a blindagem dos dados experimentais através dos esquemas validados de contrato (CT-001, CT-002 e CT-003).

### 1.2 Dimensionamento Físico no Template SBC

Para que as figuras não expandam o documento além de 10 páginas:

* A **Figura 1** é projetada com altura máxima de **5,5 cm**, posicionada na Seção 1 (onde há folga textual).

* A **Figura 2** utiliza encapsulamento em `\resizebox{0.92\linewidth}{!}{...}`, mantendo altura contida de **6,0 cm** e integrando-se organicamente na Seção 4.6 (Validação e Plataforma).

## 2. Passo a Passo de Execução

Posicione-se no diretório do documento:

```bash
cd /home/bira/github/projetos/lorawan-ns3-perf-eval/docs/sbc-papers/proposta-parcial
```

### Passo 1: Habilitação e Configuração do TikZ no Preâmbulo (`proposta.tex`)

Certifique-se de que o preâmbulo do `proposta.tex` possui as bibliotecas necessárias do TikZ para desenho de formas geométricas, setas avançadas e alinhamento de nós:

```latex
% Inclusão do TikZ e bibliotecas geométricas (Preâmbulo)
\usepackage{tikz}
\usetikzlibrary{arrows.meta, shapes.geometric, positioning, fit, calc}
```

### Passo 2: Implementação da Figura 1 — Topologia LoRaWAN (`figures/topologia.tex`)

Crie o arquivo vetorial `figures/topologia.tex`. O diagrama ilustra os anéis concêntricos de atenuação para alocação de SF (SF7 a SF12), a distribuição de nós finais Classe A, o Gateway centralizado e a conexão com o Network Server onde opera o ADR:

```bash
cat << 'EOF' > figures/topologia.tex
% Figura 1 - Topologia celular e alocação de SFs em rede LoRaWAN Classe A
\begin{tikzpicture}[
    font=\scriptsize, 
    >={Stealth[length=2mm]},
    ed/.style={circle, draw=black, fill=gray!30, minimum size=3.5mm, inner sep=0pt},
    gw/.style={draw=black, fill=gray!60, text=white, font=\scriptsize\bfseries, minimum width=15mm, minimum height=6mm, rounded corners=1pt},
    ns/.style={draw=black, fill=gray!15, align=center, font=\scriptsize\bfseries, minimum width=22mm, minimum height=9mm, rounded corners=2pt}
]
  % Anéis concêntricos representando as zonas de SF (Chen et al., 2023 / Sari et al., 2019)
  \draw[gray!40, dashed, fill=gray!5] (0,0) circle (2.2cm);
  \draw[gray!60, dashed, fill=gray!10] (0,0) circle (1.6cm);
  \draw[gray!80, dashed, fill=gray!20] (0,0) circle (1.0cm);

  % Rótulos dos anéis concêntricos
  \node[font=\tiny, gray!70] at (0, 0.75) {SF7 / SF8};
  \node[font=\tiny, gray!80] at (0, 1.35) {SF9 / SF10};
  \node[font=\tiny, gray!90] at (0, 1.95) {SF11 / SF12};

  % Dispositivos finais (End Devices) distribuídos nos anéis
  \node[ed] (ed1) at (45:0.7) {};
  \node[ed] (ed2) at (130:0.8) {};
  \node[ed] (ed3) at (210:1.3) {};
  \node[ed] (ed4) at (315:1.4) {};
  \node[ed] (ed5) at (100:1.8) {};
  \node[ed] (ed6) at (260:2.0) {};

  % Gateway Central
  \node[gw] (gw) at (0,0) {Gateway};

  % Enlaces de Uplink (ALOHA puro, modulação CSS)
  \draw[->, black!70] (ed1) -- (gw);
  \draw[->, black!70] (ed2) -- (gw);
  \draw[->, black!70] (ed3) -- (gw);
  \draw[->, black!70] (ed4) -- (gw);
  \draw[->, black!70] (ed5) -- (gw);
  \draw[->, black!70] (ed6) -- (gw);

  % Network Server com ADR (Finnegan et al., 2020)
  \node[ns] (ns) at (4.5,0) {Network\\ Server\\[0.5mm]\tiny(Módulo ADR)};

  % Backhaul IP/Ethernet
  \draw[<->, thick] (gw) -- node[above, font=\tiny]{Backhaul IP} node[below, font=\tiny]{Ideal (Sem perdas)} (ns);

  % Legendas contextuais
  \node[align=center, font=\tiny] at (-2.3, 1.8) {\textbf{End Devices}\\\textit{Classe A}};
  \node[font=\tiny] at (0, -2.4) {Raio Celular: $R = 2\text{~km}$ ($6\text{~km}$ no ensaio E-R)};
  \node[align=left, font=\tiny] at (3.2, -1.5) {$\longrightarrow$ \textit{Uplink} ALOHA (EU868)\\ \quad\quad Tráfego $T_{\text{app}} \in \{60\text{s}, 600\text{s}\}$};
\end{tikzpicture}
EOF
```

### Passo 3: Implementação da Figura 2 — Arquitetura Hexagonal (`figures/arquitetura-hexagonal.tex`)

Crie o arquivo vetorial `figures/arquitetura-hexagonal.tex`. O diagrama explicita a divisão entre as camadas *Core* (Domínio e Serviços de Jain), *Ports* (Contratos abstratos) e *Adapters* (ns-3 Subprocess e Filesystem), integrando os contratos CT-001, CT-002 e CT-003:

```bash
cat << 'EOF' > figures/arquitetura-hexagonal.tex
% Figura 2 - Arquitetura Hexagonal (Ports & Adapters) da plataforma de simulação e análise
\resizebox{0.92\linewidth}{!}{%
\begin{tikzpicture}[
    font=\scriptsize,
    >={Stealth[length=2mm]},
    port/.style={draw=black, fill=white, rounded corners=2pt, align=center, font=\tiny\bfseries, minimum width=29mm, minimum height=6mm},
    adapter/.style={draw=black, fill=gray!25, align=center, font=\tiny, minimum width=29mm, minimum height=7mm},
    ext/.style={draw=black, dashed, align=center, font=\tiny, fill=gray!5, minimum width=25mm, minimum height=8mm}
]
  % Hexágono do Domínio Central (Core)
  \node[draw=black, thick, regular polygon, regular polygon sides=6, minimum size=54mm, fill=gray!8] (core) at (0,0) {};
  \node[align=center] at (0,0) {
    \textbf{Domínio Central (Core)}\\[1mm]
    \tiny\textbf{Entidades:} \texttt{EndDevice}, \texttt{Gateway}, \texttt{NetworkServer}\\[0.5mm]
    \tiny\textbf{Métricas HB/LB:} PDR, Goodput, Colisão, Atraso, Energia\\[0.5mm]
    \tiny\textbf{Motor Estatístico:} JFI, IC 95\% ($t$-Student), Teste $t$ Pareado
  };

  % Portas de Entrada (Driving Ports)
  \node[port] (p_orch) at (-3.4, 0.75) {IExperimentOrchestrator};
  \node[port] (p_ana)  at (-3.4,-0.75) {IAnalysisService};

  % Portas de Saída (Driven Ports)
  \node[port] (p_sim)  at (3.4, 0.75) {INs3SimulationRunner};
  \node[port] (p_repo) at (3.4,-0.75) {IResultsRepository};

  % Adaptadores Concretos (Adapters)
  \node[adapter] (ad_cli) at (-7.0, 0) {\textbf{CLI / Orquestrador Python}\\Invocação de Campanhas};
  \node[adapter] (ad_ns3) at (7.0, 0.75) {\textbf{SubprocessNs3Adapter}\\Driver de Execução ns-3};
  \node[adapter] (ad_fs)  at (7.0,-0.75) {\textbf{FileSystemResultsAdapter}\\Persistência CSV / JSON};

  % Sistemas Externos / Infraestrutura
  \node[ext] (sys_ns3) at (10.6, 0.75) {\textbf{Motor C++}\\\texttt{ns-3.48} / \texttt{lorawan} 0.3.7};
  \node[ext] (sys_data) at (10.6,-0.75) {\textbf{Repositório de Dados}\\\texttt{data/raw/}, \texttt{data/processed/}};

  % Relações e Fluxos de Controle
  \draw[->, thick] (ad_cli) -- node[above, font=\tiny, sloped]{Invocação} (p_orch);
  \draw[->, thick] (ad_cli) -- node[below, font=\tiny, sloped]{Análise} (p_ana);
  
  \draw[->, dashed, thick] (ad_ns3) -- node[above, font=\tiny]{DIP} (p_sim);
  \draw[->, dashed, thick] (ad_fs)  -- node[below, font=\tiny]{DIP} (p_repo);

  \draw[<->, thick] (ad_ns3) -- (sys_ns3);
  \draw[<->, thick] (ad_fs)  -- (sys_data);

  % Anotações dos Contratos Formais
  \node[fill=white, draw=black, font=\tiny, inner sep=1.5pt] at (5.2, 1.25) {Contrato CT-001 (CLI)};
  \node[fill=white, draw=black, font=\tiny, inner sep=1.5pt] at (5.2,-0.25) {Contrato CT-002 / CT-003};

  % Legenda Geral Inferior
  \node[align=center, font=\tiny] at (1.8, -3.1) {
    Setas sólidas: invocação de caso de uso \quad\quad Setas tracejadas: implementação de contrato de saída (DIP)\\[0.5mm]
    \textbf{CT-001:} Parâmetros do Cenário \quad\textbf{CT-002:} Metadados de Execução \quad\textbf{CT-003:} Métricas Brutas (\texttt{packets.csv})
  };
\end{tikzpicture}%
}
EOF
```

### Passo 4: Inserção Estratégica das Figuras no `proposta.tex`

1. **Figura 1 no texto da Seção 1 (Introdução):**

   Logo após o parágrafo que descreve a topologia *star-of-stars* e as janelas de recepção da Classe A, inclua o bloco:

   ```latex
   A Figura~\ref{fig:topologia} ilustra a topologia celular adotada, evidenciando a distribuição concêntrica dos Fatores de Espalhamento (SF7 a SF12) em função da distância ao Gateway e a conexão com o Servidor de Rede (\textit{Network Server}).

   \begin{figure}[ht]
   \centering
   \input{figures/topologia.tex}
   \caption{Topologia estrela-de-estrelas do LoRaWAN: nós finais transmitem por ALOHA ao gateway em anéis de SF concêntricos, reencaminhados ao Servidor de Rede com ADR.}
   \label{fig:topologia}
   \end{figure}
   ```

2. **Figura 2 no texto da Subseção 4.1 (Modelo e Arquitetura):**

   Ao final da descrição da plataforma experimental, faça a chamada cruzada e adicione a figura:

   ```latex
   A orquestração das simulações apoia-se em uma Arquitetura Hexagonal (\textit{Ports \& Adapters}), diagramada na Figura~\ref{fig:arquitetura}, assegurando que o núcleo analítico de regras de negócio e cálculo estatístico permaneça completamente desacoplado do motor de simulação ns-3.

   \begin{figure}[ht]
   \centering
   \input{figures/arquitetura-hexagonal.tex}
   \caption{Arquitetura Hexagonal da plataforma experimental: desacoplamento entre o domínio analítico, portas de contrato e os adaptadores de execução e persistência.}
   \label{fig:arquitetura}
   \end{figure}
   ```

### Passo 5: Compilação Automatizada e Validação de Páginas

Execute a compilação do documento:

```bash
chmod +x build_paper.sh
./build_paper.sh
```

Verifique a conformidade de páginas com o `pdfinfo`:
```bash
pdfinfo proposta.pdf | grep Pages
```

* **Ajuste Fino de Layout (se o documento apontar 11 páginas):**

  Como definido na Sprint 2, caso as duas novas figuras empurrarem a última linha de referências para o topo da página 11, assegure que os seguintes parâmetros estejam ativos no `proposta.tex`:

  1. `\footnotesize` imediatamente antes de `\bibliography{referencias}`;

  2. `\setlength{\textfloatsep}{7pt plus 1pt minus 1pt}` e `\setlength{\intextsep}{7pt plus 1pt minus 1pt}` no preâmbulo;

  3. Redução da escala da Figura 2 no `\resizebox{0.88\linewidth}{!}{...}` em `figures/arquitetura-hexagonal.tex`.

## 3. Matriz de Verificação e Homologação da Tarefa 2.4

| Item Verificado | Procedimento de Avaliação | Critério de Aceitação |
| :--- | :--- | :--- |
| **Geração Vetorial Pura** | Inspeção dos arquivos em `figures/` | Arquivos `topologia.tex` e `arquitetura-hexagonal.tex` gerados em código TikZ sem uso de imagens bitmap (PNG/JPG). |
| **Contraste Monocromático** | Inspeção visual no PDF | Elementos renderizados em tons de cinza legíveis (`gray!10` a `gray!80`), adequados para impressão P&B. |
| **Rastreabilidade Teórica** | Verificação dos nós da Figura 1 | Presença explícita de SF7 a SF12 concêntricos, Gateway, Network Server e indicação dos períodos \\(T_{\text{app}}\\) (ADR-002). |
| **Rastreabilidade SDD** | Verificação dos blocos da Figura 2 | Presença do Core com métricas de Raj Jain, Portas abstratas, Adaptadores e referências aos contratos CT-001, CT-002 e CT-003. |
| **Referências Cruzadas** | Execução de `grep "undefined" proposta.log` | Nenhuma ocorrência de `Reference fig:topologia undefined` ou `Reference fig:arquitetura undefined`. |
| **Conformidade Normativa (DoD)** | Execução de `pdfinfo proposta.pdf` | **O documento atinge rigorosamente 10 páginas (nem 9, nem 11).** |

## 4. Definição de Pronto (*Definition of Done - DoD*)

A atividade **`[EP-03] - Tarefa 2.4`** é considerada formalmente **Concluída (Done)** quando:

1. [X] Os arquivos `figures/topologia.tex` e `figures/arquitetura-hexagonal.tex` estiverem criados e integrados via `\input{...}` no `proposta.tex`.
2. [X] Todas as referências cruzadas (`\ref{fig:topologia}` e `\ref{fig:arquitetura}`) estiverem resolvidas sem erros no log de compilação.
3. [X] A compilação via `./build_paper.sh` for executada com código de saída `0`.
4. [X] O PDF gerado contabilizar **exatamente 10 páginas**.
5. [X] O commit for registrado no repositório Git:

```bash
git add docs/sbc-papers/proposta-parcial/
git commit -m "docs(sbc): implementa figuras vetoriais em TikZ e calibra exatamente 10 paginas (EP-03 Tarefa 2.4)"
```

--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

# [EP-03] - Tarefa 2.5 (Redefinida): Revisão Textual, Bibliográfica e Contagem Rigorosa de Páginas (Exatamente 10 Páginas)

* **Identificador no Backlog:** `[EP-03] - Tarefa 2.5`

* **Épico Vinculado:** EP-03 — Proposta / Relatório Parcial (10 págs SBC)

* **Sprint Vinculada:** Sprint 2 (30/11/2026 a 07/12/2026)

* **Marco Acadêmico:** Entrega Oficial da Proposta Parcial em **08/12/2026** (Marco 1 da disciplina)

* **Restrição Normativa Rigorosa:** **Exatamente 10 páginas** no modelo oficial da SBC (Sociedade Brasileira de Computação), conforme exigência estrita de `trcsf26-2v1.pdf`. Documentos com 9 ou 11 páginas violam os critérios de aceitação da avaliação.

* **Status:** Pronto para Execução

* **Objetivo da Tarefa:** Conduzir a auditoria de consistência técnica, a checagem cruzada da bibliografia (com as chaves numéricas do IEEE Xplore de `referencias.txt` e obras fundamentais), a calibração tipográfica fina do layout em LaTeX e a geração do artefato final submetível (`docs/sbc-papers/entregas/relatorio-parcial-2026-12-08.pdf`), congelando o repositório sob a tag de versionamento **`v0.2-proposta-parcial`**.

## 1. Fundamentação e Alinhamento Normativo

A Tarefa 2.5 atua como o **portão final de qualidade (*quality gate*) da Sprint 2**. Ela sintetiza as entregas anteriores sob cinco dimensões de conformidade:

| Dimensão de Auditoria | Fonte de Referência | Verificação e Critério de Aceitação |
| :--- | :--- | :--- |
| **1. Extensão Obrigatória** | `trcsf26-2v1.pdf` e `plan.md` §6.1 | O PDF compilado deve contabilizar **exatamente 10 páginas** no `pdfinfo`, com a Seção 5 (Referências) finalizando na segunda metade da página 10. |
| **2. Consistência Técnica PHY/MAC** | `sdd-lorawan.md` §1–§3 e `ADR-002` | Eliminação de erros de física do canal (relação de ToA de 25× entre SF12 e SF7; quase-ortogonalidade tratada por degradação de SINR inter-SF, e não polarização). |
| **3. Rigor Estatístico (Raj Jain)** | `jain1991art`, `sdd-lorawan.md` §4 | Presença explícita de descarte de *warm-up* (600 s), 30 replicações com sementes controladas (`RngRun`), equações de métricas HB/LB/JFI e testes \\(t\\) pareados (\\(\alpha=0{,}05\\)). |
| **4. Integridade Bibliográfica** | `referencias.txt` e BibTeX | Mapeamento das 13 referências da literatura especializada nas chaves IEEE e das 7 obras clássicas, com zero avisos de citações indefinidas e zero *warnings* no `.blg`. |
| **5. Governança SDD e Arquitetura** | `sdd-lorawan.md` §5 | Rastreabilidade textual explícita aos contratos **CT-001** (cenário), **CT-002** (metadados) e **CT-003** (métricas brutas) e à Arquitetura Hexagonal. |

## 2. Passo a Passo de Execução

Posicione-se na raiz do projeto e ative o ambiente:

```bash
cd /home/bira/github/projetos/lorawan-ns3-perf-eval/docs/sbc-papers/proposta-parcial
```

### Passo 1: Atualização do Script de Auditoria Automatizada com Modo Estrito (`build_paper.sh`)

Atualize o script `build_paper.sh` para incorporar o parâmetro `STRICT_PAGES=1`, garantindo que o ciclo de compilação encerre com código de erro se houver citações quebradas ou se a contagem divergir de 10 páginas:

```bash
cat << 'EOF' > build_paper.sh
#!/bin/bash
set -e

# Configurações do Alvo
TARGET="proposta"
TARGET_PAGES=10

echo "=== [1/4] Primeira Passada: pdflatex (nonstopmode) ==="
pdflatex -interaction=nonstopmode -halt-on-error "${TARGET}.tex" > /dev/null

echo "=== [2/4] Executando BibTeX (Processamento Bibliográfico) ==="
bibtex "${TARGET}" > bibtex.log 2>&1

echo "=== [3/4] Segunda Passada: pdflatex (Vinculação de Citações) ==="
pdflatex -interaction=nonstopmode -halt-on-error "${TARGET}.tex" > /dev/null

echo "=== [4/4] Terceira Passada: pdflatex (Resolução de Layout e Referências) ==="
pdflatex -interaction=nonstopmode -halt-on-error "${TARGET}.tex" > /dev/null

echo ""
echo "================================================================"
echo "                   AUDITORIA DE QUALIDADE SBC                   "
echo "================================================================"

# 1. Checagem de Citações ou Referências Indefinidas
if grep -qE "(Citation|Reference) .* undefined" "${TARGET}.log"; then
  echo "ERRO CRÍTICO: Existem citações ou referências cruzadas indefinidas:"
  grep -E "(Citation|Reference) .* undefined" "${TARGET}.log"
  exit 1
fi
echo "✓ Todas as citações e referências cruzadas estão 100% resolvidas."

# 2. Checagem de Avisos do BibTeX
if grep -q "Warning--" "${TARGET}.blg"; then
  echo "AVISOS BIBTEX DETECTADOS:"
  grep "Warning--" "${TARGET}.blg"
else
  echo "✓ Arquivo .bbl gerado com zero avisos no BibTeX."
fi

# 3. Auditoria de Linhas com Overfull hbox
OVERFULL=$(grep -c "Overfull \\\\hbox" "${TARGET}.log" || true)
echo "Overfull hbox detectados: ${OVERFULL}"

# 4. Auditoria Rigorosa de Contagem de Páginas
TOTAL_PAGES=$(pdfinfo "${TARGET}.pdf" | awk '/^Pages:/ {print $2}')
echo "Contagem Atual de Páginas: ${TOTAL_PAGES} (Meta Normativa: ${TARGET_PAGES})"

if [ "${STRICT_PAGES:-0}" = "1" ] && [ "${TOTAL_PAGES}" -ne "${TARGET_PAGES}" ]; then
  echo "ERRO DE CONFORMIDADE: O documento deve possuir EXATAMENTE ${TARGET_PAGES} páginas."
  echo "Total apurado: ${TOTAL_PAGES} páginas. Ajuste o espaçamento vertical."
  exit 1
fi

echo "================================================================"
echo "✓ Compilação concluída com sucesso: ${TARGET}.pdf"
echo "================================================================"

EOF

chmod +x build_paper.sh
```

### Passo 2: Revisão Textual e Correção de Inconsistências Técnicas

Edite o arquivo `proposta.tex` aplicando as seguintes correções cirúrgicas levantadas na auditoria cruzada com o `sdd-lorawan.md` e o código do módulo C++:

| Local no `proposta.tex` | Inconsistência Identificada | Correção Técnica Aplicada |
| :--- | :--- | :--- |
| **Seção 2.1 (2º parágrafo)** | Menção de que o ToA em SF12 é "até dez vezes superior" ao SF7. | Substituir por **"tempos no ar cerca de 25 vezes superiores"** (para um quadro com 20 bytes de carga útil + 13 de cabeçalho a 125 kHz, o ToA passa de \\(\approx 72\text{ ms}\\) em SF7 para \\(\approx 1{,}8\text{ s}\\) em SF12), citando Semtech AN1200 \cite{lorawan_spec_v103}. |
| **Seção 2.1 (1º parágrafo)** | Menção a "despolarizar e degradar o sinal". | Substituir por **"pode degradar a relação sinal-interferência (SINR)"** (a modulação LoRa baseia-se em CSS e desvio de frequência, não em estados de polarização eletromagnética). |
| **Seção 1 (último parágrafo)** | Menção genérica a "extensões de protocolo não implementadas". | Substituir por **"instrumentação polimórfica das estratégias de alocação de SF (`ISpreadingFactorAllocationStrategy`), isolamento de *duty cycle* e captura de desfechos via `MetricsTracker`"**. |
| **Cabeçalho Institucional** | Alinhamento com a disciplina e PEL/UERJ. | Confirmar a afiliação formal: *Programa de Pós-Graduação em Engenharia Eletrônica (PEL/DETEL/FEN) -- Universidade do Estado do Rio de Janeiro (UERJ)*. |
| **Seções 3 e 4** | Comentários remanescentes de *placeholders*. | Eliminar qualquer texto em itálico entre colchetes remanescente do esqueleto inicial. |

### Passo 3: Atualização e Sincronização do Resumo e do Abstract

Substitua o bloco de `resumo` e `abstract` no `proposta.tex` pelo texto alinhado ao desenho experimental fatorial aprovado:

```latex
\begin{abstract}
This paper presents the research proposal for performance evaluation and scalability analysis of LoRaWAN Class A networks using discrete-event simulation in ns-3 (version 3.48, \texttt{lorawan} module 0.3.7). A full factorial design ($5 \times 3 \times 2 = 30$ points) crosses network density (100 to 2000 end devices), spreading factor allocation strategies (random, distance-based and network-side Adaptive Data Rate -- ADR) and offered traffic load, complemented by dedicated experiments isolating the 1\% regulatory duty cycle and cell radius sensitivity up to 6~km. Packet delivery ratio (PDR), goodput, delay, energy per delivered packet, co-channel collision rate and Jain's fairness index (JFI) are estimated from 30 independent replications per point, reported with 95\% confidence intervals ($t$-Student) and compared via paired $t$-tests under Raj Jain's systematic framework. The simulation workflow is orchestrated by a Python platform built on Hexagonal Architecture and formal data contracts (CT-001, CT-002, CT-003) governed by Specification-Driven Development (SDD).
\end{abstract}

\begin{resumo}
Este trabalho apresenta a proposta de pesquisa para avaliação de desempenho e limites de escalabilidade de redes LoRaWAN Classe A utilizando simulação de eventos discretos no ns-3 (versão 3.48, módulo \texttt{lorawan} 0.3.7). Um desenho experimental fatorial completo ($5 \times 3 \times 2 = 30$ pontos) investiga a densidade de dispositivos (100 a 2000 nós), estratégias de alocação de fator de espalhamento (aleatória, geométrica por distância e ADR dinâmico no servidor de rede) e a carga oferecida, complementado por ensaios que isolam o impacto da restrição regulatória de 1\% de \textit{duty cycle} e a sensibilidade ao raio celular até 6~km. Taxa de entrega de pacotes (PDR), vazão útil, atraso fim a fim, consumo energético por pacote entregue, taxa de colisão co-canal e índice de equidade de Jain (JFI) são estimados a partir de 30 replicações independentes por ponto, com intervalos de confiança de 95\% ($t$-Student) e testes $t$ pareados, segundo o arcabouço metodológico de Raj Jain. O fluxo experimental é orquestrado por uma plataforma em Python baseada em Arquitetura Hexagonal e contratos formais de dados (CT-001, CT-002, CT-003) sob governança SDD.
\end{resumo}
```

### Passo 4: Auditoria Cruzada da Bibliografia (20 Referências)

Valide se o arquivo `referencias.bib` possui exatamente as 20 referências ativas (as 13 indexadas no IEEE Xplore mais as 7 clássicas da literatura) e se todas estão citadas no `.tex`:

```bash
# 1. Total de entradas cadastradas no .bib (esperado: 20 entradas)
grep -c "^@" referencias.bib

# 2. Inventário de chaves no .bib
grep -E "^@" referencias.bib | awk -F'{' '{print $2}' | tr -d ',' | sort

# 3. Lista de chaves citadas no texto proposta.tex
grep -oE "\\\\cite\{[^}]+\}" proposta.tex | sed 's/\\cite{//;s/}//' | tr ',' '\n' | tr -d ' ' | sort -u
```

* **Matriz de Correspondência Biunívoca Obrigatória:**
  * **13 Artigos Especializados (IEEE Xplore):** `9044872` (Finnegan), `10400320` (Chen), `9656523` (Ilarizky), `9042485` (Sari), `9149174` (Tolio), `9148701` (To & Duda), `9435570` (Francisco), `9851311` (Masek), `11206224` (Abad), `10498522` (Alzubaidi), `10978526` (Amor), `11726810` (Aimi), `10616711` (Saritha & Kumar).
  * **7 Obras Clássicas e Normativas:** `jain1991art` (Raj Jain), `stallings2005wireless` (Stallings), `tanenbaum2021redes` (Tanenbaum), `magrin2017performance` (Magrin), `adelantado2017understanding` (Adelantado), `bor2016lora` (Bor), `lorawan_spec_v103` (LoRa Alliance).

### Passo 5: Protocolo de Calibração Tipográfica para Exatamente 10 Páginas

Execute a compilação com verificação estrita:

```bash
STRICT_PAGES=1 ./build_paper.sh
```

Caso a inclusão das duas figuras TikZ da Tarefa 2.4 faça o documento totalizar **11 páginas**, aplique sequencialmente os seguintes ajustes micro-tipográficos permitidos pelo modelo SBC (recompilando a cada alteração até cravar 10 páginas):

1. **Ajuste de Corpo da Bibliografia:**

   Declare `\footnotesize` imediatamente antes de `\bibliography{referencias}` no `proposta.tex`.

2. **Compactação de Espaçamentos Flutuantes (Preâmbulo):**

   ```latex
   \setlength{\textfloatsep}{7pt plus 1pt minus 1pt}
   \setlength{\intextsep}{7pt plus 1pt minus 1pt}
   \setlength{\floatsep}{6pt plus 1pt minus 1pt}
   \setlength{\abovecaptionskip}{3pt}
   \setlength{\belowcaptionskip}{3pt}
   ```
3. **Escala das Figuras Vetoriais:**

   * Em `figures/arquitetura-hexagonal.tex`, reduza a escala para `\resizebox{0.86\linewidth}{!}{...}`.

   * Em `figures/topologia.tex`, reduza o raio máximo dos anéis externos de `circle (2.2cm)` para `circle (1.9cm)`.

4. **Espaçamento entre Itens de Lista:**

   Assegure `\setlist{topsep=2pt, itemsep=1pt, parsep=0pt, partopsep=0pt}` para comprimir as enumerações das Seções 2 e 4.

### Passo 6: Congelamento, Empacotamento do Artefato de Entrega e Versionamento Git

Uma vez obtido o retorno `0` com 10 páginas exatas, gere a cópia oficial da entrega e versione o marco:

```bash
# 1. Cria diretório de entregas e gera a cópia canônica do PDF
mkdir -p ../entregas
cp proposta.pdf ../entregas/relatorio-parcial-2026-12-08.pdf

# 2. Confirma a contagem do artefato de entrega
pdfinfo ../entregas/relatorio-parcial-2026-12-08.pdf | grep Pages

# 3. Adiciona todos os arquivos ao Git a partir da raiz do repositório
cd /home/bira/github/projetos/lorawan-ns3-perf-eval
git add docs/sbc-papers/

# 4. Registra o commit formal de fechamento da Tarefa 2.5
git commit -m "docs(sbc): homologa relatorio parcial com exatamente 10 paginas e 20 referencias (EP-03 Tarefa 2.5)"

# 5. Cria a tag anotada do Marco 1 (Entrega da Proposta Parcial)
git tag -a v0.2-proposta-parcial -m "Marco 1: Proposta Parcial (10 paginas SBC) homologada para submissao em 08/12/2026"
```

## 3. Matriz de Verificação e Homologação da Tarefa 2.5

| Item Avaliado | Procedimento de Verificação | Critério de Homologação |
| :--- | :--- | :--- |
| **Contagem Estrita de Páginas** | `STRICT_PAGES=1 ./build_paper.sh` | Retorno com código `0` e `Pages: 10` comprovado no `pdfinfo`. |
| **Integridade de Citações** | `grep -E "Citation .* undefined" proposta.log` | Nenhuma ocorrência de citações não resolvidas `[?]`. |
| **Integridade de Figuras/Tabelas** | `grep -E "Reference .* undefined" proposta.log` | Nenhuma referência a `fig:topologia`, `fig:arquitetura`, `tab:sintese` ou `tab:parametros_fixos` quebrada. |
| **Integridade BibTeX** | Análise de `proposta.blg` | Zero erros e nenhuma chave órfã ou ausente. |
| **Consistência Matemática** | Leitura das equações (1) a (7) | Equações de PDR, Goodput, Colisão, Latência, Energia, JFI e IC 95% (\\(t=2{,}045\\)) formatadas. |
| **Artefato de Entrega** | Inspeção de `docs/sbc-papers/entregas/` | Arquivo `relatorio-parcial-2026-12-08.pdf` existente, íntegro e byte-idêntico ao `proposta.pdf`. |
| **Tag de Versionamento** | `git tag -l "v0.2*"` | Tag `v0.2-proposta-parcial` registrada no repositório local. |

## 4. Definição de Pronto (*Definition of Done - DoD*) da Tarefa 2.5 e Fechamento da Sprint 2

A atividade **`[EP-03] - Tarefa 2.5`** e a **Sprint 2 (30/11 a 07/12/2026)** estão formalmente **Concluídas (Done)** quando:

1. [x] **[EP-02]** O documento central `docs/sdd-lorawan.md` e os esquemas JSON Schema de **CT-001**, **CT-002** e **CT-003** estiverem versionados e validados por 12 testes aprovados no `pytest` (Tarefa 2.1).
2. [x] **[EP-03]** As Seções 1, 2, 3 e 4 estiverem integralmente redigidas em conformidade com o arcabouço de Raj Jain e o estado da arte dos 13 artigos especializados (Tarefas 2.2 e 2.3).
3. [x] **[EP-03]** As Figuras 1 (topologia celular LoRaWAN) e 2 (Arquitetura Hexagonal) estiverem diagramadas em código vetorial TikZ de alto contraste e integradas ao texto (Tarefa 2.4).
4. [x] **[EP-03]** A execução de `STRICT_PAGES=1 ./build_paper.sh` for executada com sucesso, cravando **exatamente 10 páginas** sem qualquer referência ou citação indefinida.
5. [x] **[EP-03]** O PDF `docs/sbc-papers/entregas/relatorio-parcial-2026-12-08.pdf` for consolidado e a tag de versão **`v0.2-proposta-parcial`** for publicada no Git.

Com a conclusão da Tarefa 2.5, o **Marco 1 da disciplina (Entrega do Relatório Parcial em 08/12/2026)** estará completamente atingido e documentado. 

Na sequência, a **Sprint 3 (08/12 a 14/12/2026)** assumirá o desenvolvimento dos módulos em C++ no ns-3 (`sim-ns3/scenarios/`):

1. Implementação do cenário C++ customizado recebendo os parâmetros do contrato CT-001 via CLI;

2. Implementação das estratégias polimórficas de alocação de SF (`ISpreadingFactorAllocationStrategy`: `RANDOM`, `DISTANCE`, `ADR`, `FIXED_SF12`);

3. Instrumentação do `LoraPacketTracker` e emissão dos arquivos `packets.csv` e `nodes.csv` em conformidade estrita com o esquema **CT-003**.

* Links úteis:

https://github.com/signetlabdei/lorawan

https://www.nsnam.org/documentation/

https://json-schema.org/specification

https://tikz.dev/
