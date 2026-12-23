# ADR-004: Ambiente de build (CMake 3.22), ponte `scratch` e versionamento de `sim-ns3/`

- **Status:** Aceito
- **Data:** 2026-12-11
- **Referências:** [ADR-001](001-versao-ns3-e-modulo-lorawan.md), [ADR-003](003-mitigacao-riscos-simulacao-lorawan.md), [sprint03.md](../md/sprint03.md), [sdd-lorawan.md](../md/sdd-lorawan.md)

## Contexto

Na Sprint 3 o código C++ autoral (`sim-ns3/{model,helper,scenarios}`) foi compilado contra o ns-3.48. Três fatos não cobertos pelo ADR-001 surgiram:

1. O ns-3.48 exige `cmake >= 3.25`, mas o ambiente homologado (Ubuntu 22.04) fornece `cmake 3.22.1`.
2. O ns-3 só compila alvos em `scratch/`, `src/` ou `contrib/`; o código autoral reside fora da árvore do ns-3.
3. O `.gitignore` ignorava `/sim-ns3/` por inteiro, impedindo versionar o código autoral.

## Decisão

1. **CMake:** o mínimo exigido em `sim-ns3/ns-3.48/CMakeLists.txt` é reduzido para `3.22..3.25` (`provision.sh`). Nenhum recurso exclusivo do CMake 3.25 foi necessário; o build `optimized` com `-Wall -Wpedantic -Werror` e `./test.py -s lorawan` foram aprovados. Configurar com `-DNS3_CCACHE=OFF -DNS3_WARNINGS=ON -DNS3_WARNINGS_AS_ERRORS=ON`.
2. **Ponte de build:** `sim-ns3/cmake/scratch-lorawan-eval-CMakeLists.txt` (versionado) é copiado para `ns-3.48/scratch/lorawan-eval/CMakeLists.txt` e compila os fontes de `sim-ns3/{model,helper,scenarios}` como o alvo `lorawan-eval-scenario`, sem editar fontes do ns-3 nem de `src/lorawan/`.
3. **Provisionamento reprodutível:** `sim-ns3/scripts/provision.sh` extrai `zip/ns-3.48.tar.bz2` e `zip/lorawan-0.3.7.zip`, aplica os includes do ADR-001, o ajuste de CMake e instala a ponte.
4. **`.gitignore`:** ignora apenas `/sim-ns3/ns-3.48/`; `sim-ns3/{model,helper,scenarios,cmake,scripts}` são versionados.
5. **Canais:** `n_channels` é limitado a `1..8` no simulador **e no contrato** (`ct-001-scenario.schema.json`, `maximum: 8`; a versão anterior permitia 16). O `GatewayLoraPhy` (SX1301) limita a 8 frequências e o módulo não emite trace para pacotes em frequências não escutadas, o que violaria o CA-004. O contrato permanece na versão `1.0`: a mudança é restritiva e nenhum cenário versionado usa mais de 3 canais.
6. **Falha explícita:** o `MetricsTracker` aborta com `std::runtime_error` se um pacote transmitido não tiver desfecho PHY em algum gateway (proteção do CA-004), em vez de classificá-lo silenciosamente como `COLLISION`.

## Consequências

- Reprodutibilidade: `provision.sh` + `configure` + `build` recriam o ambiente a partir de `zip/`.
- Divergência controlada com o ns-3 upstream (um patch de uma linha no CMake raiz); deve ser reavaliada se o host passar a ter `cmake >= 3.25`.
- Contrato e simulador coerentes (`n_channels` máx. 8); `tests/integration/test_config_contract.py` rejeita 0 e 9 e aceita 8.
