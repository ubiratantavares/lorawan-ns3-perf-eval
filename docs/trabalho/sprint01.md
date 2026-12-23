# Sprint 1 — Infraestrutura, ns-3.48, Arquitetura Hexagonal e Esqueleto SBC

- **Período:** 23/11/2026 a 29/11/2026
- **Status:** Concluída
- **Objetivo:** Provisionar o ambiente de build C++/Python, compilar e validar o **ns-3.48** com o módulo **`lorawan` 0.3.7**, estruturar o repositório em Arquitetura Hexagonal e configurar o esqueleto do Relatório Parcial no padrão SBC.
- **Referências:** [plan.md](plan.md), [backlog.md](backlog.md), [estrutura_pasta.md](estrutura_pasta.md), [ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md), [ADR-002](../adr/002-desenho-experimental.md)

## 1. Resumo do Backlog e Entregáveis

| Tarefa | Épico | Escopo | Status |
| :--- | :---: | :--- | :---: |
| **1.1** | EP-01 | Provisionamento Linux (Ubuntu LTS), toolchain C++17 e ambiente Python (`uv`) | Concluída |
| **1.2** | EP-01 | Instalação, patches de cabeçalho e compilação do ns-3.48 + `lorawan` 0.3.7 | Concluída |
| **1.3** | EP-01 | Execução e validação quantitativa de `complete-network-example.cc` | Concluída |
| **1.4** | EP-02 | Estruturação hexagonal do repositório, `.gitignore`, *smoke test* e ADRs 001/002 | Concluída |
| **1.5** | EP-03 | Configuração do template oficial SBC e redação das Seções 1 e 2 de `proposta.tex` | Concluída |

**Entregáveis consolidados:** simulador ns-3.48 + `lorawan` 0.3.7 compilado e validado; repositório Python hexagonal com QA e testes ativos; ADRs 001 e 002 publicados; template LaTeX SBC compilando com as Seções 1 e 2 redigidas.

---

## 2. [EP-01] Tarefa 1.1 — Provisionamento do Ambiente e Dependências

### 2.1 Ambiente Homologado

| Componente | Especificação Homologada | Requisito Mínimo |
| :--- | :--- | :--- |
| Sistema Operacional | Ubuntu 22.04.5 LTS (`x86_64`) | Ubuntu 22.04 / 24.04 LTS |
| Kernel Linux | `6.8.0-149-generic` | — |
| Compiladores C/C++ | `gcc` / `g++` `11.4.0` (C++17) | >= 11.0 |
| Sistema de Build | `cmake` `3.22.1`, `ninja` `1.10.1`, `ccache` `4.5.1` | CMake >= 3.22, Ninja >= 1.10 |
| Python / Gerenciador | Python `3.14.4` via `uv` | Python >= 3.14 ([pyproject.toml](../../pyproject.toml)) |
| Simulador / Módulo | `ns-3.48` / `lorawan` `0.3.7` (`NS3-VERSION`: ns-3.38) | Fixado no [ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md) |

Hardware mínimo recomendado: 4 vCPUs, 8 GB RAM e 25 GB livres em partição EXT4.

### 2.2 Instalação de Pacotes de Sistema e Ambiente Python

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y ca-certificates curl gnupg lsb-release \
    build-essential gcc g++ cmake ninja-build ccache \
    python3 python3-dev python3-pip python3-venv \
    git pkg-config libsqlite3-dev libxml2-dev gsl-bin libgsl-dev tcpdump
```

Provisionamento do ambiente Python isolado a partir da raiz do repositório:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv venv .venv --python 3.14
uv sync
./scripts/qa.sh
```

### 2.3 Critérios de Aceitação (DoD)

- [x] Pacotes de sistema e toolchain C++17 instalados sem erros (`g++ -std=c++17`, `cmake`, `ninja`).
- [x] Ambiente virtual `.venv` (Python >= 3.14) gerenciado por `uv` e sincronizado via `pyproject.toml`/`uv.lock`.

---

## 3. [EP-01] Tarefa 1.2 — Compilação do ns-3.48 e Integração do Módulo `lorawan`

### 3.1 Provisionamento Local

Conforme [ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md), o módulo `lorawan` 0.3.7 reside em `sim-ns3/ns-3.48/src/lorawan/` (diretório `/sim-ns3/` ignorado no `.gitignore`):

```bash
mkdir -p sim-ns3 && cd sim-ns3
git clone https://gitlab.com/nsnam/ns-3-dev.git ns-3.48
cd ns-3.48
git checkout -b ns-3.48-stable tags/ns-3.48
git clone https://github.com/signetlabdei/lorawan.git src/lorawan
```

### 3.2 Patches de Compatibilidade (`lorawan` 0.3.7 no ns-3.48)

Por declarar compatibilidade nominal com o ns-3.38 (`src/lorawan/NS3-VERSION`), a compilação do módulo e de suas suítes de teste no ns-3.48 exigiu inclusões explícitas de cabeçalhos:

- **`src/lorawan/model/logical-lora-channel.cc`:** adicionar `#include "ns3/log.h"`.
- **`src/lorawan/test/lorawan-test-suite.cc`:** adicionar inclusões diretas de `class-a-end-device-lorawan-mac.h`, `end-device-lora-phy.h`, `end-device-lorawan-mac.h`, `logical-lora-channel.h`, `logical-lora-channel-helper.h`, `lora-channel.h`, `lorawan-mac.h`, `lorawan-mac-helper.h`, `propagation-delay-model.h`, `propagation-loss-model.h`, `simple-end-device-lora-phy.h` e `sub-band.h`.
- **`src/lorawan/test/utilities.cc`:** adicionar `lorawan-mac-helper.h`, `propagation-delay-model.h` e `propagation-loss-model.h`.
- **`src/lorawan/test/network-server-test-suite.cc`:** adicionar `#include "ns3/end-device-lorawan-mac.h"`.

### 3.3 Configuração, Compilação e Homologação

```bash
cd sim-ns3/ns-3.48
./ns3 configure --build-profile=optimized --enable-modules=lorawan --enable-tests --enable-examples
./ns3 build -j 4
./ns3 show modules
./ns3 run hello-simulator
./test.py -s lorawan
```

| Verificação | Comando | Critério Aprovado |
| :--- | :--- | :--- |
| Módulo detectado | `./ns3 show modules` | `lorawan` listado entre os módulos compilados |
| Execução básica | `./ns3 run hello-simulator` | Saída `"Hello Simulator"` sem erro |
| Suíte unitária | `./test.py -s lorawan` | 100% dos casos com status `PASS` |
| Bibliotecas | `ls build/lib/libns3*-lorawan*` | Bibliotecas do módulo presentes |

### 3.4 Critérios de Aceitação (DoD)

- [x] `ns-3.48` fixado na tag estável em `sim-ns3/ns-3.48/`.
- [x] Módulo `lorawan` 0.3.7 integrado em `src/lorawan/` com patches aplicados.
- [x] `./ns3 build` e `./test.py -s lorawan` concluídos com código de retorno `0`.

---

## 4. [EP-01] Tarefa 1.3 — Validação do Cenário Canônico (`complete-network-example.cc`)

O exemplo `src/lorawan/examples/complete-network-example.cc` instancia a pilha completa (End Devices Classe A, canal RF com modelo log-distância e interferência co-canal/inter-SF, Gateway central, Network Server e `LoraPacketTracker`).

### 4.1 Parâmetros CLI Relevantes (v0.3.7)

| Parâmetro | Padrão | Uso nas Campanhas ([ADR-002](../adr/002-desenho-experimental.md)) |
| :--- | :---: | :--- |
| `--nDevices` | `200` | Fator A: 100, 250, 500, 1000, 2000 |
| `--radius` | `6400` m | 2000 m (base) e 6000 m (E-R) |
| `--simulationTime` | `600` s | 4200 s (600 s *warm-up* + 3600 s medição) |
| `--appPeriod` | `600` s | Fator C: 60 s e 600 s |
| `--realisticChannel` | `false` | Sombreamento urbano (opcional) |
| `--print` | `true` | Exibição de informações de edifícios |

### 4.2 Execução de Homologação e Resultado

```bash
cd sim-ns3/ns-3.48
./ns3 build complete-network-example
mkdir -p test_traces
./ns3 run "complete-network-example --nDevices=20 --radius=1000 --appPeriod=10 --simulationTime=60" \
    | tee test_traces/complete_run_output.log
```

**Resultado obtido:** `120.000000 111.000000` (120 pacotes enviados, 111 recebidos com sucesso no gateway → **PDR = 92,5%**), satisfazendo a equação de conservação (`Sent >= Received`) e a faixa esperada (75%–98%) para 20 nós em raio de 1 km.

### 4.3 Critérios de Aceitação (DoD)

- [x] Executável compilado e responsivo a `--PrintHelp` e argumentos CLI.
- [x] Execução controlada concluída sem falhas, emitindo contagem válida via `LoraPacketTracker` (PDR = 92,5%).

---

## 5. [EP-02] Tarefa 1.4 — Estruturação Hexagonal do Repositório e Auditoria

### 5.1 Estrutura Implementada

Materializada conforme [estrutura_pasta.md](estrutura_pasta.md):

- `src/{core/{domain,services},ports/{driving,driven},adapters/{driving,driven}}` com pacotes Python (`__init__.py`).
- `configs/campaigns/`, `data/{raw,processed}/` (com `.gitkeep`), `tests/{unit,integration}/`.
- *Smoke test* em [tests/unit/test_smoke.py](../../tests/unit/test_smoke.py) validando a importação de `src.core`, `src.ports` e `src.adapters`.

### 5.2 Ajustes Pós-Auditoria (26/11/2026)

1. **Remoção de pacote stub:** exclusão de `src/lorawan_ns3_perf_eval/` gerado pelo `uv init`; empacotamento configurado para `module-name = "src"` em [pyproject.toml](../../pyproject.toml).
2. **Separação de dependências:** bibliotecas científicas (`numpy`, `scipy`, `pandas`, `matplotlib`, `seaborn`, `pyyaml`) em `dependencies`; ferramentas de QA (`mypy`, `ruff`, `pytest`, `pytest-cov`, `mdformat`) em `[dependency-groups].dev`.
3. **Blindagem do `.gitignore`:** exclusão de `/sim-ns3/`, `data/{raw,processed}/*`, caches Python e arquivos intermediários LaTeX.
4. **Decisões arquiteturais e campanha base:** criação de [ADR-001](../adr/001-versao-ns3-e-modulo-lorawan.md), [ADR-002](../adr/002-desenho-experimental.md) e [main_factorial.yaml](../../configs/campaigns/main_factorial.yaml).
5. **Documentação de entrada:** ampliação do [README.md](../../README.md).

### 5.3 Critérios de Aceitação (DoD)

- [x] Hierarquia hexagonal criada em `src/` e validada por `uv run pytest`.
- [x] `.gitignore` isolando `/sim-ns3/`, dados brutos e artefatos temporários.
- [x] Commits estruturais e de auditoria registrados no ramo `main`.

---

## 6. [EP-03] Tarefa 1.5 — Template SBC e Esqueleto do Relatório Parcial

### 6.1 Configuração e Artefatos Produzidos

Diretório: `docs/sbc-papers/proposta-parcial/`.

- **Template oficial SBC:** `sbc-template.sty` e `sbc.bst` extraídos do pacote oficial da SBC (`modelosparapublicaodeartigos.zip`).
- **Documento principal:** [proposta.tex](../sbc-papers/proposta-parcial/proposta.tex) com identificação institucional (Ubiratan da Silva Tavares, UERJ/PEL/DETEL/FEN), `abstract`, `resumo`, **Seção 1 (Introdução e Justificativa)** e **Seção 2 (O Problema de Pesquisa, QP-01..QP-04 e Hipóteses H1..H3)** alinhadas ao [ADR-002](../adr/002-desenho-experimental.md).
- **Bibliografia base:** [referencias.bib](../sbc-papers/proposta-parcial/referencias.bib) inicializado com 7 obras fundamentais (`jain1991art`, `stallings2005wireless`, `tanenbaum2021redes`, `magrin2017performance`, `adelantado2017understanding`, `bor2016lora`, `lorawan_spec_v103`).
- **Automação de build:** [build_paper.sh](../sbc-papers/proposta-parcial/build_paper.sh) compilando via `pdflatex` + `bibtex` e auditando a contagem de páginas via `pdfinfo`.

### 6.2 Critérios de Aceitação (DoD)

- [x] Folhas de estilo `sbc-template.sty` e `sbc.bst` configuradas no diretório da proposta.
- [x] Seções 1 e 2 redigidas com questões de pesquisa QP-01..QP-04 e hipóteses H1..H3.
- [x] Compilação via `./build_paper.sh` com código de retorno `0` e citações resolvidas.

---

## 7. Fechamento da Sprint 1

Todas as cinco tarefas da Sprint 1 foram concluídas e verificadas, habilitando a **Sprint 2** ([sprint02.md](sprint02.md)) para formalização do [sdd-lorawan.md](sdd-lorawan.md), contratos JSON Schema CT-001/CT-002/CT-003 e fechamento das 10 páginas do Relatório Parcial (Marco 1).

## Referências Técnicas

- Repositório do módulo `lorawan`: <https://github.com/signetlabdei/lorawan>
- Release homologada (`v0.3.7`): <https://github.com/signetlabdei/lorawan/releases/tag/v0.3.7>
- Catálogo ns-3 App Store (`lorawan`): <https://apps.nsnam.org/app/lorawan/>
