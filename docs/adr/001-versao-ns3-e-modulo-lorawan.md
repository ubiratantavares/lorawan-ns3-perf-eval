# ADR-001: Versão fixa do ns-3 e compatibilidade com o módulo `lorawan`

- **Status:** Aceito
- **Data:** 2026-11-26
- **Referências:** [plan.md](../md/plan.md#8-matriz-de-riscos-técnicos-e-mitigações), [sdd-lorawan.md](../md/sdd-lorawan.md), [sprint01.md](../md/sprint01.md), [ADR-004](004-ambiente-build-cmake-e-ponte-scratch.md)

## Contexto

O módulo `lorawan` v0.3.7 (SignetLab/DEI) declara em `src/lorawan/NS3-VERSION` compatibilidade nominal com o **ns-3.38**. A compilação do módulo sobre o **ns-3.48** (`sim-ns3/ns-3.48`) requer ajustes locais de cabeçalhos C++:

- Inclusão de `#include "ns3/log.h"` em `src/lorawan/model/logical-lora-channel.cc`.
- Inclusões explícitas de dependências diretas nos arquivos de teste `lorawan-test-suite.cc`, `utilities.cc` e `network-server-test-suite.cc`.

A árvore local `sim-ns3/ns-3.41` constitui instalação legada sem uso documentado.

## Decisão

1. A única combinação suportada do simulador é **ns-3.48** com **`lorawan` 0.3.7**.
2. O módulo reside em `sim-ns3/ns-3.48/src/lorawan` (em vez de `contrib/`).
3. Os patches de cabeçalho listados no contexto devem ser mantidos e documentados para qualquer nova instalação local (diretório `/sim-ns3/` ignorado no `.gitignore`).
4. A árvore `sim-ns3/ns-3.41` é classificada como legada, não deve ser utilizada em campanhas e pode ser removida localmente.

## Consequências

- Mitiga o risco de incompatibilidade de API entre versões do ns-3 registrado em [plan.md](../md/plan.md#8-matriz-de-riscos-técnicos-e-mitigações).
- Garante reprodutibilidade: as constantes `ns3_version = "3.48"` e `lorawan_version = "0.3.7"` são registradas em `metadata.json` conforme o contrato CT-002 ([ct-002-metadata.schema.json](../../configs/schemas/ct-002-metadata.schema.json)).
- O ajuste de CMake para hosts com `cmake` < 3.25, a ponte de build `scratch` e o provisionamento reprodutível (`sim-ns3/scripts/provision.sh`) complementam esta decisão em [ADR-004](004-ambiente-build-cmake-e-ponte-scratch.md).
- Qualquer atualização futura do ns-3 ou do módulo `lorawan` exige novo ADR e reexecução integral de `./test.py -s lorawan`.
