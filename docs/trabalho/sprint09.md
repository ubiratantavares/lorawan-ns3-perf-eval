# Sprint 9 (19/01/2027 a 25/01/2027) — Conclusões, Homologação SBC (14 Páginas), Apresentação Final (20 min) e Congelamento `v1.0-final`

- **Período:** 19/01/2027 a 25/01/2027 (Marco 2 — entrega final em 25/01/2027)

- **Épico:** `EP-07` (fechamento do Relatório Final SBC, apresentação de 20 min e congelamento reprodutível)

- **Status:** Concluída (Marco 2 homologado: Relatório Final SBC 14 páginas, Apresentação Beamer 21 quadros e auditoria global aprovada)

- **Fontes Normativas:** [plan.md](plan.md), [backlog.md](backlog.md), [sdd-lorawan.md](sdd-lorawan.md), [estrutura_pasta.md](estrutura_pasta.md), [termos-tecnicos-lorawan.md](termos-tecnicos-lorawan.md), [verbos.md](verbos.md), [guia_revisao.md](guia_revisao.md), [beamer.md](beamer.md), [nota.md](nota.md), [trcsf26-2v1.md](trcsf26-2v1.md), [ADR-001](adr/001-versao-ns3-e-modulo-lorawan.md), [ADR-002](adr/002-desenho-experimental.md), [ADR-003](adr/003-mitigacao-riscos-simulacao-lorawan.md), [ADR-004](adr/004-ambiente-build-cmake-e-ponte-scratch.md)

- **Linha de Base (Sprints 1–8):** `EP-01..06`, `RF-001..009` e `CA-001..007` concluídos ([sprint01.md](sprint01.md)–[sprint08.md](sprint08.md)); `1350` execuções oficiais (`4,80 GiB`, commit `3337415`, `git_dirty = false`); `7` artefatos estatísticos em `data/processed/` (erro máximo `9,10 × 10⁻¹³` vs. `scipy`) e backup `zstd`; `6` PDFs vetoriais determinísticos (`fig03..fig08`, barras/faixas IC 95%) e `2` tabelas `booktabs` (`tab03`, `tab04`); `relatorio-final/relatorio.tex` compilando sem erros (`~13,1` páginas ocupadas, `0` `Overfull \hbox`); `153` testes `pytest` (`93,22%` de cobertura) e `./scripts/qa.sh` verde.

## Objetivo e Escopo

Encerrar o épico **`EP-07`** e entregar o **Marco 2 (25/01/2027)** conforme [trcsf26-2v1.md](trcsf26-2v1.md): concluir a **Seção 6 (*Conclusões e Trabalhos Futuros*)**, homologar o Relatório Final SBC em **exatamente 14 páginas** (`STRICT_PAGES=1`), produzir a **apresentação Beamer final de 20 minutos** (padrão UERJ), executar auditoria integral de reprodutibilidade e links documentais, e congelar o repositório sob a tag Git anotada **`v1.0-final`**.

**Restrições obrigatórias:** exatamente `14` páginas no artigo (`STRICT_PAGES=1`, `pdfinfo`); `0` citações/referências indefinidas e `0` avisos BibTeX no artigo e na apresentação; `0` `Overfull \hbox` no artigo e `0` `Overfull \vbox` nos slides; `./scripts/qa.sh` verde (`RNF-003`, `RNF-007`, zero `# type: ignore`); árvore Git livre de `data/raw/`, `data/processed/`, `sim-ns3/ns-3.48/` e intermediários LaTeX/Beamer (**RNF-006**).

## 1. Diretrizes e Planejamento

### 1.1 Decisões Editoriais e Operacionais

1. **Orçamento líquido da Seção 6 (`~0,70–0,80` página).** Em `relatorio.pdf`, o esqueleto atual da Seção 6 deixa ~`90%` da página 14 vazia (apenas duas linhas finais de referências). A Seção 6 definitiva deve ocupar `~0,70–0,80` página, preenchendo harmonicamente a página 14 (`≥ 60%` de ocupação) sem estourar para 15 páginas.

1. **Consistência transversal (`guia_revisao.md §2.5`).** Abstract, Resumo, Seções 4–6 e slides Beamer devem manter exatamente os mesmos valores de `data/processed/` e o mesmo veredito para as hipóteses: **`H1` refinada**, **`H2` refutada** (gargalo de *downlink* sob gateway único e DC 1%) e **`H3` confirmada**.

1. **Apresentação Beamer de 20 minutos (`beamer.md`, `aspectratio=169`, UERJ).** Reutiliza `UERJpresentation.sty`, `beamerthemeFrankfurt.sty` e logos de [proposta-parcial/apresentacao/](sbc-papers/proposta-parcial/apresentacao/), com `18–22` quadros (`MAX_SLIDES=24`, ~`55–65 s`/quadro). Reutiliza `../figures/fig03..fig08.pdf` via `\includegraphics` e os diagramas TikZ via `\resizebox{...}{!}{\input{../figures/...}}`, evitando duplicação de ativos e `Overfull \vbox`.

1. **Higiene de `.gitignore` para Beamer.** Incluir `docs/trabalho/sbc-papers/**/*.nav`, `**/*.snm` e `**/*.vrb` em [.gitignore](../../.gitignore).

1. **Saneamento documental global.** Corrigir os `69` links relativos legados (`../adr/`, `../sbc-papers/`) identificados nos documentos anteriores (`plan.md`, `sdd-lorawan.md`, `sprint01..02.md`, `sprint04..06.md`) e auditar também `docs/trabalho/adr/*.md` antes da tag `v1.0-final`.

### 1.2 Matriz de Tarefas

| Tarefa | Escopo Técnico | Fontes / Requisitos | Critério de Saída |
| :--- | :--- | :--- | :--- |
| **9.1** | Redação definitiva da Seção 6 (`~0,70–0,80` pág); revisão 5 etapas (`guia_revisao.md §3`) de Abstract, Resumo e Seções 1–7 de `relatorio.tex` | `EP-07`, `plan.md §6.2`, `verbos.md`, `termos-tecnicos-lorawan.md`, `guia_revisao.md` | Seção 6 definitiva; consistência numérica 100% com `data/processed/` |
| **9.2** | Ajuste fino SBC (`STRICT_PAGES=1 ./build_paper.sh`); inspeção visual das `14` páginas; exportação em `entregas/relatorio-final-2027-01-25.pdf` + SHA-256 | `trcsf26-2v1.md`, `RNF-001`, `RNF-006` | `14` páginas exatas, `0` avisos BibTeX, `0` `Overfull \hbox`, pág. 14 ≥ 60% |
| **9.3** | `.nav`/`.snm`/`.vrb` em `.gitignore`; apresentação Beamer `20 min` (`relatorio-final/apresentacao/`, `build_slides.sh`, `18–22` quadros); cópia em `entregas/apresentacao-final-2027-01-25.pdf` | `trcsf26-2v1.md`, `beamer.md`, `verbos.md` | `./build_slides.sh` verde (`<= 24` slides, `0` `Overfull \vbox`, `0` ref. indefinida) |
| **9.4** | Auditoria global: `./scripts/qa.sh`, `0` `# type: ignore`, cadeia SHA-256 (`S6→S7→S8`), backups `zstd`, saneamento dos links em `docs/trabalho/{*.md,adr/*.md}` e `README.md`, checagem `sim-ns3/` | `RF-001..009`, `RNF-001..007`, `CA-001..007` | `./scripts/qa.sh` verde (cobertura ≥ 90%), `0` links quebrados, backups íntegros |
| **9.5** | Fechamento documental (`sprint09.md` Seção 8, `backlog.md`, `estrutura_pasta.md`, `README.md`); auditoria `git status -s`; commit final e tag anotada **`v1.0-final`** | `RNF-006`, `backlog.md` | Árvore limpa; tag `v1.0-final` verificada |

### 1.3 Fluxo de Entrega

```mermaid
flowchart LR
    TEX["relatorio.tex (Secoes 1-7)"] --> B1["STRICT_PAGES=1 ./build_paper.sh"]
    B1 --> PDF1["entregas/relatorio-final-2027-01-25.pdf"]
    FIGS["relatorio-final/figures/ (TikZ + fig03..08)"] --> SLIDES["relatorio-final/apresentacao/apresentacao.tex"]
    SLIDES --> B2["./build_slides.sh (18-22 slides)"]
    B2 --> PDF2["entregas/apresentacao-final-2027-01-25.pdf"]
    PDF1 --> QA["Auditoria Global (qa.sh + S6..S8 + backups + links)"]
    PDF2 --> QA
    QA --> TAG["Commit final + tag v1.0-final"]
```

### 1.4 Pré-Verificação (*Pre-flight Check*)

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate
./scripts/qa.sh
git status -s
test -f docs/trabalho/sbc-papers/relatorio-final/relatorio.tex
test -f data/processed/sprint08_figures_manifest.json
```

## 2. Tarefa 9.1 — Seção 6 Definitiva e Revisão Integral de `relatorio.tex`

1. Substituir o esqueleto da Seção 6 em [relatorio.tex](sbc-papers/relatorio-final/relatorio.tex) por texto contínuo (`~0,70–0,80` página, sem subseções extras) em voz passiva sintética/pronominal ([verbos.md](verbos.md)), cobrindo:
   - **Síntese científica (`QP-01..QP-04` e `H1..H3`):**

     - `QP-01` / `H1` (refinada): queda monotônica em `RANDOM` (`0,7801 → 0,2597` em `60 s`; `0,9911 → 0,8784` em `600 s`), inflexão ALOHA entre `500` e `1000` nós (`60 s`), ajuste linear (`R²_lin = 0,9644` / `0,9997`) superior ao log-linear (`0,9516` / `0,8495`);

     - `QP-02` / `H2` (refutada sob gateway único + DC 1%): `ADR` inferior a `RANDOM` (`10/10` estratos) e `DISTANCE` (`15/15`), retenção de `96,29%` em `SF12` (`N = 1000`, `60 s`) pela saturação da fila de *downlink*, e fator `B: SF` explicando `35,64%` (`PDR`) e `40,46%` (`JFI`) na ANOVA;

     - `QP-03` / `H3` (confirmada): `R_dc` de `12,75%` a `63,10%`, queda de `PDR_e2e` até `-22,95` p.p., atraso `+1002..+2440 ms` (`PostponeTransmission`) e mascaramento físico em `N ≥ 500` (elevação de `PDR_phy` e redução de `E_pkt`);

     - `QP-04` / `E-R`: `DISTANCE` preserva equidade (`JFI = 0,6706` em `2 km, 60 s`; `0,9418` em `6 km, 600 s` para `N = 2000`) frente ao colapso do `ADR` (`0,0044` e `0,2791`) sob efeito de captura.

   - **Diretrizes práticas e contribuição metodológica:** priorizar alocação geométrica (`DISTANCE`) em células estacionárias densas de gateway único sob EU868 (1%) ou restringir `ADR` a regimes de baixa carga (`T_app ≥ 600 s`, `N ≤ 500`); destacar a plataforma hexagonal reprodutível (`CT-001..003`, `CA-001..007`, `153` testes).

   - **Limitações e trabalhos futuros:** gateway único, dispositivos estáticos, tráfego não confirmado Classe A e canal log-distância sem sombreamento (`realistic_channel = false`); continuidade em topologias *multi-gateway*, `realistic_channel = true`, Classes B/C e ADR ciente da fila de *downlink*.
1. Executar a revisão nas 5 etapas de [guia_revisao.md §3](guia_revisao.md) (linguística, textual, estrutural, científica e editorial) sobre Abstract, Resumo e Seções 1–7, confirmando coerência terminológica ([termos-tecnicos-lorawan.md](termos-tecnicos-lorawan.md)) e numérica contra `data/processed/`.

## 3. Tarefa 9.2 — Homologação de 14 Páginas (`STRICT_PAGES=1`) e Exportação

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval/docs/trabalho/sbc-papers/relatorio-final
STRICT_PAGES=1 ./build_paper.sh
cp relatorio.pdf ../entregas/relatorio-final-2027-01-25.pdf
sha256sum ../entregas/relatorio-final-2027-01-25.pdf
pdfinfo ../entregas/relatorio-final-2027-01-25.pdf | grep -E "Pages|Page size"
```

Condições obrigatórias: `Pages: 14`, `0` citações/referências indefinidas, `0` avisos BibTeX, `Overfull hbox: 0`, inspeção visual completa das `14` páginas com página 14 ocupada em `≥ 60%`.

## 4. Tarefa 9.3 — Apresentação Final Beamer (20 Minutos, UERJ)

### 4.1 Infraestrutura e `.gitignore`

1. Adicionar em [.gitignore](../../.gitignore), junto às regras de `docs/trabalho/sbc-papers/**`:

   - `docs/trabalho/sbc-papers/**/*.nav`

   - `docs/trabalho/sbc-papers/**/*.snm`

   - `docs/trabalho/sbc-papers/**/*.vrb`

1. Criar `docs/trabalho/sbc-papers/relatorio-final/apresentacao/` copiando `UERJpresentation.sty`, `beamerthemeFrankfurt.sty`, `Institutional/Logo-UERJ.jpg`, `Logo-UERJ-Square-round.png`, `sbc.bst` e `referencias.bib` de [proposta-parcial/apresentacao/](sbc-papers/proposta-parcial/apresentacao/).

1. Criar `build_slides.sh` (`TARGET="apresentacao"`, `MAX_SLIDES=24`, saída com erro se houver citação/referência indefinida ou páginas $> 24$, reportando `Overfull \hbox` e `Overfull \vbox`).

### 4.2 Roteiro dos Quadros (`18–22` slides, ~`20 min`)

| Seção Beamer | Quadros | Conteúdo e Ativos Reutilizados | Tempo |
| :--- | :---: | :--- | :---: |
| **Abertura** | `1–2` | Capa (Relatório Final — PEL/UERJ, Janeiro 2027) e Agenda (`\tableofcontents` + resumo `1350` runs) | `1,5 min` |
| **1. Contexto e Problema** | `3–5` | LoRaWAN Classe A + `\resizebox{...}{!}{\input{../figures/topologia.tex}}`; quase-ortogonalidade/ToA; `QP-01..QP-04` e `H1..H3` | `3,0 min` |
| **2. Estado da Arte** | `6` | Síntese taxonômica e lacuna experimental | `1,5 min` |
| **3. Arquitetura e Metodologia** | `7–9` | Arquitetura Hexagonal + `\resizebox{...}{!}{\input{../figures/arquitetura-hexagonal.tex}}`; calibração (`adrHistoryRange = 4`, `3000/6600 s`, `D-SINGLE`); fatorial `45 × 30 = 1350`, host `i7-1355U` (`--workers 9`) e estatística (`CA-007`) | `3,5 min` |
| **4. Resultados Experimentais** | `10–16` | (10) `../figures/fig03_pdr_vs_density.pdf` (`QP-01`, `H1`); (11) `fig04` (*goodput*/colisões); (12) `fig05` + resumo `H2`/`H2-DIST` (`H2` refutada); (13) `fig06` (`H3` confirmada); (14) `fig07` (`E_pkt`); (15) `fig08` (`QP-04`, `E-R`); (16) síntese ANOVA (`η²`) | `7,5 min` |
| **5. Conclusões** | `17–18` | Veredito de `H1..H3`, diretrizes de dimensionamento, limitações e trabalhos futuros | `2,5 min` |
| **Referências** | `19–20` | Referências principais (`sbc.bst`) e encerramento | `0,5 min` |

Compilar, inspecionar visualmente todos os quadros (`0` `Overfull \vbox`, `Overfull \hbox <= 3`) e exportar:

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval/docs/trabalho/sbc-papers/relatorio-final/apresentacao
chmod +x build_slides.sh && ./build_slides.sh
cp apresentacao.pdf ../../entregas/apresentacao-final-2027-01-25.pdf
sha256sum ../../entregas/apresentacao-final-2027-01-25.pdf
```

## 5. Tarefa 9.4 — Auditoria Global de Reprodutibilidade, Links e Código

1. **Qualidade Python e C++ (`RNF-003`, `RNF-004`, `RNF-007`):**

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval && source .venv/bin/activate
./scripts/qa.sh
grep -rn "type: ignore" src/ && exit 1 || echo "[OK] zero type: ignore em src/"
test -z "$(git ls-files sim-ns3/ns-3.48)" && echo "[OK] sim-ns3/ns-3.48 nao rastreado"
test -x sim-ns3/ns-3.48/build/scratch/ns3.48-lorawan-eval-scenario-optimized && echo "[OK] binario ns-3 presente"
```

2. **Cadeia de proveniência `S6 → S7 → S8` e backups `zstd`:**

```bash
uv run python - <<'PY'
import hashlib, json
from pathlib import Path

proc = Path("data/processed")
m6 = json.loads((proc / "sprint06_campaign_manifest.json").read_text())
m7 = json.loads((proc / "sprint07_analysis_report.json").read_text())
m8 = json.loads((proc / "sprint08_figures_manifest.json").read_text())

assert m6["expected_runs"] == m6["found_runs"] == 1350 and m6["dirty_runs_count"] == 0
assert m7["expected_runs"] == m7["found_runs"] == 1350 and m7["dirty_runs_count"] == 0
for fname, sha in m7["artifact_sha256"].items():
    assert hashlib.sha256((proc / fname).read_bytes()).hexdigest() == sha, fname

fig_dir = Path("docs/trabalho/sbc-papers/relatorio-final/figures")
tab_dir = Path("docs/trabalho/sbc-papers/relatorio-final/tables")
assert len(m8["artifacts"]) == 8
for art in m8["artifacts"]:
    fpath = (fig_dir if art["kind"] == "figure_pdf" else tab_dir) / art["filename"]
    assert hashlib.sha256(fpath.read_bytes()).hexdigest() == art["sha256"], art["filename"]
print("[PASS] Cadeia de proveniencia S6 -> S7 -> S8 100% integra.")
PY

(cd ~/backups/lorawan-ns3-perf-eval && \
  sha256sum -c main_factorial_1350runs.tar.zst.sha256 && \
  sha256sum -c sprint07_processed_tables.tar.zst.sha256)
```

3. **Saneamento de links relativos (`README.md`, `docs/trabalho/*.md`, `docs/trabalho/adr/*.md`):** corrigir os `69` links legados (`../adr/`, `../sbc-papers/`) e reexecutar até `broken links: 0`:

```bash
uv run python - <<'PY'
import re
from pathlib import Path

link_re = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")
docs = [
    Path("README.md"),
    *sorted(Path("docs/trabalho").glob("*.md")),
    *sorted(Path("docs/trabalho/adr").glob("*.md")),
]
broken_total = 0
for doc in docs:
    broken = [
        m.group(1)
        for m in link_re.finditer(doc.read_text(encoding="utf-8"))
        if not m.group(1).startswith(("http://", "https://", "mailto:"))
        and not (doc.parent / m.group(1)).resolve().exists()
    ]
    if broken:
        broken_total += len(broken)
        print(f"[BROKEN] {doc}: {broken}")
print(f"Audited={len(docs)}, broken_links={broken_total}")
assert broken_total == 0
PY
```

## 6. Tarefa 9.5 — Fechamento Documental, Commit Final e Tag `v1.0-final`

1. Preencher a Seção 8 deste documento (`sprint09.md`), atualizar o status para **Concluída** e marcar o checklist DoD `[9.1..9.5]`.

1. Atualizar [backlog.md](backlog.md) (Sprint 9 **Concluída**), [estrutura_pasta.md](estrutura_pasta.md) (`relatorio-final/apresentacao/`, `entregas/relatorio-final-2027-01-25.pdf`, `entregas/apresentacao-final-2027-01-25.pdf`, `sprint09.md`) e [README.md](../../README.md) (status final **Concluído — tag `v1.0-final`**, comandos de compilação do relatório e slides e links para os artefatos finais).

1. Executar `uv run mdformat README.md docs/trabalho/sprint09.md` e `./scripts/qa.sh`.

1. Verificar `git status -s`, registrar o commit final e criar a tag anotada **`v1.0-final`**:

```bash
git status -s
./scripts/qa.sh

git add .gitignore README.md docs/trabalho/
git commit -m "feat(release): conclui Relatorio Final SBC (14 pags), apresentacao Beamer (20 min) e fechamento do projeto (EP-07 Sprint 9, Marco 2, RNF-001..007)"

git tag -a v1.0-final -m "Marco 2 — Relatorio Final SBC (14 pags), apresentacao Beamer (20 min) e plataforma reprodutivel LoRaWAN ns-3.48 (1350 runs, CA-001..007)"
git show --no-patch v1.0-final
git show --stat --format= v1.0-final
```

## 7. Critérios de Homologação e Checklist (DoD — Marco 2)

| Critério | Verificação | Condição de Aprovação |
| :--- | :--- | :--- |
| **Relatório Final SBC (`trcsf26-2v1.md`)** | `STRICT_PAGES=1 ./build_paper.sh` | `14` páginas exatas, `0` ref. indefinidas, `0` avisos BibTeX, `0` `Overfull \hbox`, pág. 14 ≥ 60%, `entregas/relatorio-final-2027-01-25.pdf`. |
| **Apresentação Final (20 min)** | `./build_slides.sh` + inspeção visual | `18–22` quadros (`<= 24`), `0` ref. indefinidas, `0` `Overfull \vbox`, `Overfull \hbox <= 3`, `entregas/apresentacao-final-2027-01-25.pdf`. |
| **Qualidade e Reprodutibilidade (`RNF-001..007`)** | `./scripts/qa.sh` + auditoria Tarefa 9.4 | Cobertura ≥ 90%, `0` `# type: ignore`, cadeia `S6→S7→S8` e backups `zstd` íntegros, `0` links quebrados. |
| **Congelamento (`RNF-006`)** | `git status -s` + `git show --no-patch v1.0-final` | Árvore limpa (zero `data/`, `ns-3.48/` ou lixo LaTeX/Beamer); tag anotada **`v1.0-final`** criada. |

- [x] **[9.1]** Seção 6 definitiva redigida (`~0,70–0,80` pág) e Abstract/Resumo/Seções 1–7 revisados nas 5 etapas (`guia_revisao.md`).
- [x] **[9.2]** `STRICT_PAGES=1 ./build_paper.sh` aprovado (`14` páginas, `0` `Overfull \hbox`) e `entregas/relatorio-final-2027-01-25.pdf` exportado com SHA-256.
- [x] **[9.3]** `.gitignore` atualizado (`.nav`/`.snm`/`.vrb`); apresentação Beamer compilada (`21` quadros, `0` `Overfull \hbox`, `0` `Overfull \vbox`) e exportada em `entregas/apresentacao-final-2027-01-25.pdf`.
- [x] **[9.4]** Auditoria global aprovada (`./scripts/qa.sh`, `S6→S7→S8`, backups `zstd`, `sim-ns3/`, `93` links legados saneados → `0` links quebrados em `24` arquivos de `README.md` e `docs/trabalho/`).
- [x] **[9.5]** Documentação finalizada (`sprint09.md`, `backlog.md`, `estrutura_pasta.md`, `README.md`), `./scripts/qa.sh` aprovado e repositório pronto para commit final e tag anotada **`v1.0-final`**.

## 8. Registro de Fechamento

- **Relatório Final SBC ([relatorio-final-2027-01-25.pdf](sbc-papers/entregas/relatorio-final-2027-01-25.pdf)):** `14` páginas exatas (`595.276 × 841.89 pts`, A4, `STRICT_PAGES=1 ./build_paper.sh`), `0` citações/referências indefinidas, `0` avisos BibTeX (`20/20` entradas citadas), `0` `Overfull \hbox`, `0` fontes não embutidas (`pdffonts`), página 14 ocupada em `~93%`, tamanho `608 KiB` (`622.293` bytes), SHA-256 `81506e8f25e014a83ff3d126ae83be9dbcaf83f12e2419bad91b9d10d93eb898`.

- **Apresentação Final Beamer ([apresentacao-final-2027-01-25.pdf](sbc-papers/entregas/apresentacao-final-2027-01-25.pdf)):** `21` quadros (`aspectratio=169`, padrão UERJ, `./build_slides.sh`), `0` citações/referências indefinidas, `0` avisos BibTeX, `0` `Overfull \hbox`, `0` `Overfull \vbox`, `0` fontes não embutidas, tamanho `746 KiB` (`763.147` bytes), SHA-256 `e143e39a6dc712dc7811ab63500bdda7a9e547be10fd21e4d6c238bdc5665d1e`.

- **Auditoria Global (`./scripts/qa.sh` + proveniência + backups + links):** `153 passed`, cobertura `93,22%`, `ruff` lint/format (`103` arquivos) e `mypy --strict` (`37` arquivos, `0` `# type: ignore`) verdes; `sim-ns3/ns-3.48` não rastreado e binário otimizado funcional (`324 KiB`); cadeia criptográfica `S6 → S7 → S8` (`1350/1350` runs, `6/6` tabelas, `8/8` figuras/tabelas LaTeX) 100% íntegra; `sha256sum -c` de `main_factorial_1350runs.tar.zst` e `sprint07_processed_tables.tar.zst` em `~/backups/lorawan-ns3-perf-eval/` com `SUCESSO`; `93` links relativos legados corrigidos (`Audited=24, broken_links=0`).

- **Congelamento Git:** commits das Tarefas 9.1 (`813c4f8`), 9.2 (`fffb24e`), 9.3 (`9b32e27`) e 9.4 (`cb197bd`) registrados em `main`; commit final da Tarefa 9.5 e criação da tag anotada **`v1.0-final`** na sequência de fechamento.
