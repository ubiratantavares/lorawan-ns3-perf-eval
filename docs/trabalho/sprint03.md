# Sprint 3 (08/12/2026 a 14/12/2026) — Núcleo de Simulação C++ no ns-3.48 com Suporte da Antigravity CLI

A Sprint 3 inaugura a fase de implementação experimental do projeto após a entrega do Relatório Parcial em 08/12/2026. O objetivo central desta semana é construir o núcleo de simulação em C++ 
sobre o simulador `ns-3.48` e o módulo `lorawan` 0.3.7, desacoplando as políticas de alocação de *Spreading Factor* (SF), o controle regulatório de *duty cycle* e a exportação de métricas 
brutas em CSV, com apoio direto da **Antigravity CLI (`agy`)** para planejamento guiado por especificação, edição controlada e validação automatizada.

## 1. Visão Geral, Backlog da Sprint e Insumos Herdados

O backlog da Sprint 3 pertence integralmente ao épico **EP-04 (Arquitetura Hexagonal & Engenharia C++/Python)** e concentra-se na camada de simulação C++ (`sim-ns3/`). Ao final da sprint, 
o projeto deve entregar um binário executável compilado no perfil `optimized` que receba os parâmetros do contrato **CT-001** via linha de comando (`ns3::CommandLine`) e grave os 
arquivos `packets.csv` e `nodes.csv` em estrita conformidade com o contrato **CT-003**.

A tabela a seguir sintetiza a rastreabilidade entre as tarefas da Sprint 3, os requisitos do documento normativo `docs/sdd-lorawan.md` e os critérios de aceitação aplicáveis.

| Tarefa | Escopo Técnico | Requisitos SDD | Critérios de Aceitação |
| :--- | :--- | :--- | :--- |
| **[EP-04] - Tarefa 3.1** | Contexto SDD na `agy` e inspeção de APIs do `lorawan` 0.3.7 | `RNF-004`, `RNF-005`, `RNF-006` | Estrutura `sim-ns3/model/`, `helper/` e `scenarios/` isolada do núcleo |
| **[EP-04] - Tarefa 3.2** | `ISpreadingFactorAllocationStrategy`, `LoraMacProtocolDecorator` e `DutyCycleEnforcer` | `RF-006`, `RF-007`, `RNF-004` | Alternância de 4 estratégias e chaveamento de *duty cycle* (1%) |
| **[EP-04] - Tarefa 3.3** | `MetricsTracker` (CT-003) e cenário CLI `lorawan-eval-scenario` (CT-001) | `RF-001`, `RF-002`, `RF-003`, `RF-004` | Mapeamento dos 6 desfechos e controle via `RngSeed`/`RngRun` |
| **[EP-04] - Tarefa 3.4** | Build otimizado, testes de fumaça, auditoria `agy -p` e versionamento | `RNF-001`, `RNF-004`, `RNF-006` | `CA-002` (SHA-256 idêntico) e `CA-004` (conservação de pacotes) |

Para iniciar a Sprint 3 sem retrabalho, a execução apoia-se integralmente nos artefatos homologados e versionados ao longo das Sprints 1 e 2.

* **Documento normativo central:** `docs/sdd-lorawan.md` (versão 1.0), contendo requisitos (`RF-001` a `RF-009`, `RNF-001` a `RNF-007`), modelo de domínio e matriz de rastreabilidade.

* **Esquemas de contratos de dados:** `configs/schemas/ct-001-scenario.schema.json`, `configs/schemas/ct-002-metadata.schema.json` e `configs/schemas/ct-003-metrics.schema.json` 
(JSON Schema draft 2020-12).

* **Instâncias e amostras de referência:** `configs/default_scenario.yaml`, `configs/campaigns/main_factorial.yaml` e `tests/fixtures/ct003_packets_sample.csv`.

* **Motor de simulação compilado:** árvore `sim-ns3/ns-3.48` com o módulo `src/lorawan` v0.3.7 validado no perfil `optimized` (decisão arquitetural `ADR-001`).

## 2. [EP-04] - Tarefa 3.1: Preparação do Contexto SDD na Antigravity CLI e Mapeamento de APIs

O módulo `lorawan` 0.3.7 declara compatibilidade nominal com o `ns-3.38` e foi integrado à árvore `sim-ns3/ns-3.48/src/lorawan/`. Por essa razão, gerar código C++ diretamente a partir de 
suposições sobre assinaturas de classes pode provocar falhas de compilação. A primeira etapa com a Antigravity CLI consiste em ancorar o agente na especificação normativa (`docs/sdd-lorawan.md`) 
e inspecionar os arquivos de cabeçalho reais antes de propor qualquer alteração.

### Passo 1: Inicialização da Sessão e Políticas de Segurança

Posicione-se na raiz do repositório e inicie a sessão interativa da Antigravity CLI mantendo o modo de revisão (`request-review`) ou o isolamento em sandbox (`proceed-in-sandbox`), 
garantindo que alterações na árvore oficial `sim-ns3/ns-3.48/src/lorawan/` não ocorram sem aprovação explícita.

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
agy
```

### Passo 2: Mapeamento das APIs Reais via Comando `/plan`

Utilize o comando `/plan` da CLI para produzir um plano revisável (`/artifact`) antes da escrita de código. Envie o prompt abaixo na sessão ativa da `agy`:

> Leia `docs/sdd-lorawan.md`, `configs/schemas/ct-001-scenario.schema.json` e `configs/schemas/ct-003-metrics.schema.json`. Em seguida, inspecione os cabeçalhos e exemplos 
em `sim-ns3/ns-3.48/src/lorawan/` — especificamente `helper/lora-packet-tracker.h`, `model/lorawan-mac.h`, `model/end-device-lorawan-mac.h`, `examples/complete-network-example.cc` 
e `examples/adr-example.cc` — e gere um plano em `/artifact` mapeando as assinaturas exatas da versão 0.3.7 e a organização dos novos arquivos em `sim-ns3/model/`, `sim-ns3/helper/` 
e `sim-ns3/scenarios/`.

Na revisão do artefato gerado, confirme três pontos antes de autorizar a implementação: o isolamento do código novo nas pastas de projeto em `sim-ns3/` sem modificar arquivos 
internos do `ns-3.48`, a conformidade com a regra de funções curtas (menos de 20 linhas, `RNF-004`) e o uso consistente de ponteiros inteligentes (`ns3::Ptr`).

## 3. [EP-04] - Tarefa 3.2: Estratégias de SF (OCP) e Encapsulamento de Duty Cycle (SRP)

O planejamento arquitetural do projeto exige a aplicação rigorosa dos princípios SOLID no código C++. O Princípio Aberto/Fechado (OCP) aplica-se à variação de políticas de alocação 
de *Spreading Factor* (`RF-006`), enquanto o Princípio da Responsabilidade Única (SRP) separa o controle regulatório de tempo no ar (`RF-007`) da lógica central de temporização da camada MAC.

A tabela a seguir detalha as classes de domínio que devem ser criadas em `sim-ns3/model/` e sua correspondência com os parâmetros do contrato **CT-001**.

| Classe / Interface C++ | Princípio SOLID | Responsabilidade no Simulador | Mapeamento no CT-001 |
| :--- | :--- | :--- | :--- |
| `ISpreadingFactorAllocationStrategy` | OCP / DIP | Interface abstrata para atribuição inicial e dinâmica de SF | `lora_settings.sf_strategy` |
| `RandomSfStrategy` | OCP | Atribuição uniforme aleatória entre SF7 e SF12 | `RANDOM` |
| `DistanceSfStrategy` | OCP | Atribuição geométrica em coroas pelo alcance ao gateway | `DISTANCE` |
| `AdrSfStrategy` | OCP | Ativação do ADR no Network Server e nos nós finais | `ADR` |
| `FixedSf12Strategy` | OCP | Fixação de todos os nós em SF12 para o teste `D-SF12` | `FIXED_SF12` |
| `DutyCycleEnforcer` | SRP | Habilitação/desabilitação do limite de 1% por sub-banda | `lora_settings.duty_cycle_enabled` |
| `LoraMacProtocolDecorator` | SRP | Encapsulamento de callbacks do *trace* `CannotSendBecauseDutyCycle` | `DUTY_CYCLE_BLOCKED` |

### Passo 1: Geração da Hierarquia `ISpreadingFactorAllocationStrategy`

Solicite à Antigravity CLI a criação da interface abstrata e das quatro estratégias concretas em `sim-ns3/model/`, utilizando o prompt a seguir:

> `/plan Implemente em sim-ns3/model/ a interface abstrata ISpreadingFactorAllocationStrategy e as quatro implementações concretas RandomSfStrategy, DistanceSfStrategy, AdrSfStrategy 
e FixedSf12Strategy, atendendo aos valores RANDOM, DISTANCE, ADR e FIXED_SF12 do contrato CT-001 (RF-006). Utilize ns3::Ptr, funções com menos de 20 linhas, ausência de raw owning 
pointers e formatação compatível com o .clang-format do ns-3 (RNF-004).`

### Passo 2: Implementação de `DutyCycleEnforcer` e `LoraMacProtocolDecorator`

Com as estratégias estruturadas, instrua o agente a implementar o encapsulamento regulatório da sub-banda EU868 (`RF-007`), garantindo que o bloqueio nativo por *duty cycle* possa 
ser alternado via parâmetro booleano sem efeitos colaterais nos ensaios complementares `E-DC`.

> `/plan Implemente em sim-ns3/model/ as classes DutyCycleEnforcer e LoraMacProtocolDecorator seguindo o princípio SRP. O DutyCycleEnforcer deve aplicar ou desabilitar a restrição regulatória 
de 1% por sub-banda conforme o campo duty_cycle_enabled do CT-001 (RF-007). O LoraMacProtocolDecorator deve conectar o trace CannotSendBecauseDutyCycle da classe LorawanMac ao coletor de 
métricas, preservando funções menores que 20 linhas.`

## 4. [EP-04] - Tarefa 3.3: Instrumentação PHY/MAC (CT-003) e Cenário CLI (CT-001)

A separação entre simulação em C++ e análise estatística em Python depende da integridade do contrato **CT-003**. Conforme especificado na Sprint 2 (`sdd-lorawan.md` §5), a saída bruta de cada 
execução consiste em dois arquivos CSV em UTF-8 separados por vírgula e com cabeçalho obrigatório: `packets.csv` e `nodes.csv`.

O mapeamento entre os desfechos nativos da camada física (`PhyPacketOutcome` em `helper/lora-packet-tracker.h`) e do *trace* MAC (`CannotSendBecauseDutyCycle` em `model/lorawan-mac.h`) 
para o campo `status` de `packets.csv` deve obedecer exatamente à correspondência abaixo.

| Origem no `lorawan` 0.3.7 | Valor `status` no CT-003 | Observação de Registro |
| :--- | :--- | :--- |
| `PhyPacketOutcome::RECEIVED` | `SUCCESS` | Pacote demodulado com sucesso no gateway |
| `PhyPacketOutcome::INTERFERED` | `COLLISION` | Destruído por interferência co-canal ou inter-SF |
| `PhyPacketOutcome::UNDER_SENSITIVITY` | `UNDER_SENSITIVITY` | Potência recebida abaixo da sensibilidade do SF |
| `PhyPacketOutcome::NO_MORE_RECEIVERS` | `NO_MORE_RECEIVERS` | Todos os demoduladores paralelos do gateway ocupados |
| `PhyPacketOutcome::LOST_BECAUSE_TX` | `GW_TX_BUSY` | Gateway transmitindo *downlink* no instante da recepção |
| Trace `CannotSendBecauseDutyCycle` | `DUTY_CYCLE_BLOCKED` | Gerado na MAC e bloqueado; `gateway_id = -1`, `rssi_dbm` e `snr_db` vazios |

### Passo 1: Implementação do `MetricsTracker`

Envie o prompt abaixo na CLI para gerar o rastreador desacoplado de eventos PHY e MAC em `sim-ns3/helper/`:

> `/plan Implemente a classe MetricsTracker em sim-ns3/helper/ para exportar packets.csv e nodes.csv em UTF-8 conforme configs/schemas/ct-003-metrics.schema.json e 
tests/fixtures/ct003_packets_sample.csv. O cabeçalho de packets.csv deve conter exatamente: timestamp_s,packet_id,node_id,gateway_id,distance_m,channel_hz,spreading_factor,
tx_power_dbm,rssi_dbm,snr_db,status. O cabeçalho de nodes.csv deve conter exatamente: node_id,distance_m,sf_initial,sf_final,packets_generated,energy_j. Implemente o mapeamento 
exato dos 6 valores de status (RF-004) e assegure as duas equações de conservação do critério CA-004 (packets_generated = transmitidos + DUTY_CYCLE_BLOCKED e, por gateway, 
transmitidos = soma dos desfechos PHY).`

### Passo 2: Construção do Cenário Principal Parametrizável via CLI

O executável principal (`sim-ns3/scenarios/lorawan-eval-scenario.cc`) deve aceitar todos os campos do **CT-001** por meio de `ns3::CommandLine`, configurar `RngSeedManager::SetSeed` 
e `RngSeedManager::SetRun` (`RF-003`), posicionar `n_gateways` na origem e `n_devices` uniformemente em disco de raio `radius_m` (`RF-001`), parametrizar os 3 canais da sub-banda 
EU868 em 125 kHz (`RF-002`) e orquestrar as classes criadas nas tarefas anteriores.

> `/plan Crie o cenário C++ principal sim-ns3/scenarios/lorawan-eval-scenario.cc e integre sua compilação ao CMakeLists.txt do ns-3.48. O binário deve aceitar via CommandLine: 
--scenarioId, --durationSeconds, --warmupSeconds, --radiusM, --nGateways, --nDevices, --region, --nChannels, --sfStrategy, --dutyCycleEnabled, --realisticChannel, --appPeriodS, 
--payloadBytes, --rngSeed, --rngRun e --outputDir. Valide que warmupSeconds < durationSeconds antes de iniciar o simulador (CA-001), aplique RngSeedManager::SetSeed e SetRun (RF-003), 
acople a estratégia de SF, o DutyCycleEnforcer e o MetricsTracker, e grave packets.csv e nodes.csv em --outputDir.`

## 5. [EP-04] - Tarefa 3.4: Compilação Otimizada, Casos de Teste de Fumaça e Auditoria via `agy -p`

Concluída a implementação dos componentes em C++, esta etapa valida a qualidade sintática, a compilação sem *warnings* no perfil `optimized`, o comportamento funcional por meio de 
três **casos de teste de fumaça (*smoke tests*)** e a reprodutibilidade determinística exigida pelo projeto.

### Passo 1: Formatação e Compilação no Perfil `optimized`

Execute a formatação automática com `clang-format` e dispare o build do novo alvo no `ns-3.48`:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval/sim-ns3/ns-3.48
clang-format -i ../model/*.cc ../model/*.h ../helper/*.cc ../helper/*.h ../scenarios/*.cc
./ns3 build lorawan-eval-scenario
```

Caso o compilador emita qualquer aviso (*warning*) ou erro de ligação de bibliotecas no CMake, solicite a correção diretamente na sessão da `agy` até obter saída limpa (`exit code 0`).

### Passo 2: Execução dos Casos de Teste de Fumaça (*Smoke Tests*)

Antes de liberar o binário para o orquestrador Python na Sprint 4, execute três casos de teste de fumaça cobrindo o cenário base, o isolamento de *duty cycle* e a verificação de determinismo.

A tabela a seguir resume os três cenários de validação rápida e os resultados esperados em cada arquivo gerado.

| Caso de Fumaça | Parâmetros-Chave | O que Valida | Critério de Sucesso |
| :--- | :--- | :--- | :--- |
| **Fumaça 1 (Cenário Base `ADR`)** | `nDevices=100`, `sfStrategy=ADR`, `dutyCycleEnabled=true`, `appPeriodS=600`, `rngRun=1` | Pipeline completo CT-001 para CT-003 e cabeçalhos | `packets.csv` e `nodes.csv` não vazios; `CA-004` válido |
| **Fumaça 2 (Carga Alta / Duty Cycle)** | `nDevices=250`, `sfStrategy=FIXED_SF12`, `dutyCycleEnabled=true`, `appPeriodS=60`, `rngRun=1` | Emissão de `DUTY_CYCLE_BLOCKED` e colisões | Presença de `gateway_id=-1` com `rssi_dbm`/`snr_db` vazios |
| **Fumaça 3 (Reprodutibilidade)** | Repetição exata do Fumaça 1 em diretório distinto (`rngSeed=1`, `rngRun=1`) | Determinismo estocástico (`RNF-001` / `CA-002`) | Hash SHA-256 de `packets.csv` byte-idêntico |

Dispare os três casos no terminal a partir de `sim-ns3/ns-3.48`:

```bash
mkdir -p /tmp/s3_smoke1 /tmp/s3_smoke2 /tmp/s3_smoke3

# Fumaça 1: Cenário base (configs/default_scenario.yaml)
./ns3 run "lorawan-eval-scenario --scenarioId=base_n100_adr_p600_r01 --durationSeconds=4200 --warmupSeconds=600 --radiusM=2000 --nGateways=1 --nDevices=100 --region=EU868 --nChannels=3 
--sfStrategy=ADR --dutyCycleEnabled=true --realisticChannel=false --appPeriodS=600 --payloadBytes=20 --rngSeed=1 --rngRun=1 --outputDir=/tmp/s3_smoke1"

# Fumaça 2: Carga intensa em SF12 para forçar bloqueios de duty cycle e colisões
./ns3 run "lorawan-eval-scenario --scenarioId=smoke_sf12_dc_p60_r01 --durationSeconds=1800 --warmupSeconds=300 --radiusM=2000 --nGateways=1 --nDevices=250 --region=EU868 --nChannels=3 
--sfStrategy=FIXED_SF12 --dutyCycleEnabled=true --realisticChannel=false --appPeriodS=60 --payloadBytes=20 --rngSeed=1 --rngRun=1 --outputDir=/tmp/s3_smoke2"

# Fumaça 3: Réplica idêntica do Fumaça 1 para checagem SHA-256 (CA-002)
./ns3 run "lorawan-eval-scenario --scenarioId=base_n100_adr_p600_r01 --durationSeconds=4200 --warmupSeconds=600 --radiusM=2000 --nGateways=1 --nDevices=100 --region=EU868 --nChannels=3 
--sfStrategy=ADR --dutyCycleEnabled=true --realisticChannel=false --appPeriodS=600 --payloadBytes=20 --rngSeed=1 --rngRun=1 --outputDir=/tmp/s3_smoke3"
```

### Passo 3: Auditoria Automatizada em Modo *Headless* (`agy -p`)

Utilize a execução não interativa da Antigravity CLI (`agy -p`) para validar automaticamente a conformidade estrutural dos CSVs gerados com os esquemas JSON do repositório, 
a conservação completa de pacotes (**CA-004**) e a igualdade de *hashes* SHA-256 (**CA-002**):

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
agy -p "Audite os arquivos gerados em /tmp/s3_smoke1, /tmp/s3_smoke2 e /tmp/s3_smoke3: (1) confirme que os cabeçalhos e tipos de packets.csv e nodes.csv atendem a 
configs/schemas/ct-003-metrics.schema.json; (2) verifique as duas igualdades de conservação do critério CA-004 (packets_generated == transmitidos + DUTY_CYCLE_BLOCKED e, 
por gateway, transmitidos == soma dos desfechos PHY); (3) confirme que /tmp/s3_smoke2 registrou desfechos DUTY_CYCLE_BLOCKED com gateway_id == -1 e rssi_dbm/snr_db vazios; 
e (4) compare o SHA-256 de /tmp/s3_smoke1/packets.csv e /tmp/s3_smoke3/packets.csv para homologar CA-002."
```

### Passo 4: Limpeza e Versionamento Git

Após a aprovação de todos os testes de fumaça, remova os diretórios temporários e registre o commit referenciando os identificadores do SDD (`RNF-006`):

```bash
rm -rf /tmp/s3_smoke1 /tmp/s3_smoke2 /tmp/s3_smoke3
cd ~/github/projetos/lorawan-ns3-perf-eval
git add sim-ns3/
git commit -m "feat(ns3): implementa estrategias SF, DutyCycleEnforcer, MetricsTracker e cenario CT-001 (EP-04 Sprint 3, RF-001..004, RF-006..007, CA-002, CA-004)"
```

## 6. Matriz de Verificação, Homologação e Definição de Pronto (DoD)

A homologação da Sprint 3 assegura que o motor em C++ está pronto para ser acoplado ao orquestrador Python na Sprint 4 sem alterações estruturais nos contratos. A matriz abaixo resume os 
procedimentos de verificação final.

| Critério Avaliado | Procedimento de Verificação | Condição de Aprovação |
| :--- | :--- | :--- |
| **Qualidade e Estilo C++ (`RNF-004`)** | `clang-format` + `./ns3 build` (`optimized`) | Zero *warnings* de compilação; funções com menos de 20 linhas |
| **Polimorfismo de SF (`RF-006`)** | Execução com `RANDOM`, `DISTANCE`, `ADR`, `FIXED_SF12` | Alternância via `--sfStrategy` sem recompilação |
| **Controle de Duty Cycle (`RF-007`)** | Execução com `dutyCycleEnabled=true` e `false` | Bloqueios presentes quando ativo e zerados quando desabilitado |
| **Contrato CT-003 (`RF-004`)** | Auditoria `agy -p` contra `ct-003-metrics.schema.json` | 11 colunas em `packets.csv`, 6 em `nodes.csv` e 6 valores de `status` |
| **Conservação (`CA-004`)** | Auditoria `agy -p` nos dados de Fumaça 1 e 2 | `packets_generated = transmitidos + DUTY_CYCLE_BLOCKED` e `transmitidos = Σ desfechos PHY` |
| **Determinismo (`CA-002`, `RNF-001`)** | Comparação SHA-256 entre Fumaça 1 e Fumaça 3 | Hashes idênticos para `packets.csv` |

A **Sprint 3 (08/12/2026 a 14/12/2026)** é considerada formalmente **Concluída (Done)** quando todos os itens a seguir forem atendidos:

1. As classes `ISpreadingFactorAllocationStrategy` (e suas 4 implementações), `DutyCycleEnforcer`, `LoraMacProtocolDecorator` e `MetricsTracker` estiverem isoladas em `sim-ns3/model/` 
e `sim-ns3/helper/`, compilando sem *warnings* no perfil `optimized`.

2. O cenário `sim-ns3/scenarios/lorawan-eval-scenario.cc` aceitar todos os parâmetros do contrato **CT-001** via CLI e validar `warmup_seconds < duration_seconds` (`CA-001`).

3. Os três casos de teste de fumaça passarem integralmente na auditoria automatizada via `agy -p`, confirmando os critérios **CA-002** e **CA-004**.

4. O código C++ estiver versionado no repositório Git com referência explícita aos requisitos e critérios do `sdd-lorawan.md` (`RNF-006`).

Com o binário C++ homologado, a **Sprint 4 (15/12/2026 a 21/12/2026)** assumirá a implementação da plataforma em Python sob Arquitetura Hexagonal (`SubprocessNs3Adapter`, `FileSystemResultsAdapter` 
e `ExperimentOrchestrator`), automatizando a geração de metadados **CT-002**, a expansão de `main_factorial.yaml` e os testes de integração em `pytest`.
