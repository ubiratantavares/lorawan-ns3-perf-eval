# Sprint 8 (12/01/2027 a 18/01/2027) — Visualização Científica SBC (Raj Jain Cap. 10), Tabelas LaTeX e Seção 5 do Relatório Final

- **Período:** 12/01/2027 a 18/01/2027

- **Épicos:** `EP-06` (encerramento — visualização científica) e `EP-07` (início — Relatório Final SBC, 14 páginas)

- **Status:** Concluída (homologada com `153` testes, `8` artefatos determinísticos e `relatorio.pdf` compilado sem erros)

- **Fontes Normativas:** [plan.md](plan.md), [backlog.md](backlog.md), [sdd-lorawan.md](sdd-lorawan.md), [estrutura_pasta.md](estrutura_pasta.md),
  [termos-tecnicos-lorawan.md](termos-tecnicos-lorawan.md), [verbos.md](verbos.md), [guia_revisao.md](guia_revisao.md), [nota.md](nota.md), [trcsf26-2v1.md](trcsf26-2v1.md),
  [proposta.tex](sbc-papers/proposta-parcial/proposta.tex), [ADR-001](adr/001-versao-ns3-e-modulo-lorawan.md), [ADR-002](adr/002-desenho-experimental.md),
  [ADR-003](adr/003-mitigacao-riscos-simulacao-lorawan.md), [ADR-004](adr/004-ambiente-build-cmake-e-ponte-scratch.md)

- **Linha de Base Herdada (Sprints 1–7):** `ns-3.48` + `lorawan` 0.3.7 ([sprint01.md](sprint01.md)–[sprint03.md](sprint03.md)); plataforma Python hexagonal ([sprint04.md](sprint04.md));
  calibração `adrHistoryRange = 4`, `3000/6600 s` e `CA-003`/`CA-006` ([sprint05.md](sprint05.md)); `1350` execuções oficiais
  (`4,80 GiB`, `git_commit = 33374154c4a7b613e5fed12df6ffa35421396c0e`, `git_dirty = false`, [sprint06.md](sprint06.md)); `RF-001..009` e `CA-001..007` homologados,
  `7` artefatos estatísticos em `data/processed/` (erro máximo $9{,}10 \\times 10^{-13}$ vs. `scipy`), `147` testes (`92,35%` de cobertura) e
  backup `~/backups/lorawan-ns3-perf-eval/sprint07_processed_tables.tar.zst` ([sprint07.md](sprint07.md)).

## Objetivo e Escopo

Converter os `7` artefatos estatísticos de `data/processed/` em `6` figuras PDF vetoriais e `2` tabelas LaTeX geradas programaticamente, estruturar o projeto LaTeX do Relatório Final SBC
(`14` páginas) em `docs/trabalho/sbc-papers/relatorio-final/`, atualizar a Seção 4 com os parâmetros executados e redigir a **Seção 5 (*Avaliação de Desempenho e Resultados*, meta: 4,5 páginas)**.

**Restrições obrigatórias:** isolamento de `src/core/` e `src/ports/` (**RNF-007**); `mypy --strict` sem `# type: ignore` (**RNF-003**);
determinismo SHA-256 byte-a-byte das saídas visuais e tabulares (**RNF-001**); leitura exclusiva de `data/processed/` (proibida releitura de `data/raw/`);
conformidade SBC (`sbc-template.sty`, `sbc.bst`) e registro formal em voz passiva sintética/pronominal ([verbos.md](verbos.md)).

**Fora do escopo (Sprint 9):** redação definitiva da Seção 6 (*Conclusões e Trabalhos Futuros* — mantida como esqueleto de ~1,0 página na Sprint 8 para aferição de orçamento),
ajuste final para exatas `14` páginas (`STRICT_PAGES=1`), apresentação Beamer (20 min) e tag `v1.0-final` ([backlog.md](backlog.md)).

## 1. Decisões de Engenharia e Arquitetura

### 1.1 Decisões Técnicas

1. **`matplotlib` OO puro em `src/adapters/driven/` (`RNF-003`, `RNF-007`).** No ambiente (`Python 3.14.4`), `matplotlib 3.11.2` é tipado PEP-561 em `mypy --strict`, enquanto `seaborn 0.13.2` gera `import-untyped`. Emprega-se exclusivamente a API orientada a objetos (`matplotlib.figure.Figure` + `matplotlib.backends.backend_pdf.FigureCanvasPdf`), eliminando estado global de `pyplot`, dependências sem *stubs* e interferência entre testes paralelos.

1. **Determinismo PDF byte-a-byte (`RNF-001`).** Toda gravação PDF fixa `pdf.fonttype = 42` (TrueType embutido) e `metadata={"CreationDate": None, "Producer": "lorawan-ns3-perf-eval", "Creator": "SbcFigureGenerator"}`, garantindo SHA-256 idêntico entre execuções. Gravações usam escrita atômica `.tmp_*` $\\to$ `Path.replace`.

1. **Padrão gráfico SBC (Raj Jain Cap. 10).** Proibidos gráficos 3D ou pizza. Largura fixa de `6,2 in` (coluna útil SBC `15,7 cm`), fontes entre `8,5 pt` e `10 pt`, grade sutil (`alpha = 0.25`, `linestyle = ":"`), bordas superior/direita removidas, eixos em português com unidades entre colchetes e codificação dupla (paleta *Okabe-Ito* + marcador + estilo de linha) para legibilidade em escala de cinza:

   - `DISTANCE`: `#0072B2`, marcador `o`, linha `-`;

   - `RANDOM`: `#D55E00`, marcador `s`, linha `--`;

   - `ADR`: `#009E73`, marcador `^`, linha `-.`;

   - `DC_OFF` (`E-DC`): `#CC79A7`, marcador `D`, linha `:`.

1. **Tabelas LaTeX programáticas (`guia_revisao.md §2.10`).** As Tabelas 3 e 4 são geradas diretamente de `data/processed/` com `booktabs` e vírgula decimal, incluídas via `\input{tables/...}` sem transcrição manual.

1. **Integridade científica nas hipóteses (`guia_revisao.md §2.6`).** A Seção 5 relata os resultados observados sem ajuste narrativo: **$H_1$ refinada** (queda monotônica em `RANDOM`, porém ajuste linear superior ao log-linear); **$H_2$ refutada** no regime de gateway único com *duty cycle* de 1% (`ADR` inferior a `RANDOM` e `DISTANCE` pelo gargalo da fila de *downlink*); **$H_3$ confirmada** (bloqueios MAC de `12,75%` a `63,10%`, queda de $\\mathrm{PDR}_{\\text{e2e}}$, aumento de atraso e mascaramento parcial em $\\mathrm{PDR}_{\\text{phy}}$).

### 1.2 Matriz de Tarefas e Rastreabilidade

| Tarefa | Escopo Técnico | Requisitos / Fontes | Critério de Saída |
| :--- | :--- | :--- | :--- |
| **8.1** | Portas `IPlotExporter` e `ITableExporter` + DTO `ExportedArtifact` (`src/ports/driven/plot_exporter.py`); `SbcFigureGenerator` (`6` PDFs `fig03..fig08`) | `RF-009`, `RNF-001`, `RNF-003`, `RNF-007`, `ADR-002..003` | AST `RNF-007` verde; `mypy --strict` sem `type: ignore`; PDFs determinísticos |
| **8.2** | `LaTeXTableGenerator` (`tab03`, `tab04`); validador de manifesto da Sprint 7; CLI `plot-campaign` em `src/adapters/driving/cli.py` | `RNF-001`, `RNF-003`, `RNF-006`, `ADR-002` | Escrita atômica; manifesto `sprint08_figures_manifest.json` |
| **8.3** | Execução oficial de `plot-campaign` sobre `data/processed/`; auditoria de hashes, `pdfinfo`, `pdffonts` e reexecução em `/tmp` | `RNF-001`, `RNF-006` | `8` artefatos (`6` PDFs + `2` `.tex`) com SHA-256 idêntico em reexecução |
| **8.4** | Bootstrap de `docs/trabalho/sbc-papers/relatorio-final/` (`build_paper.sh` 14 págs) + correção de `.gitignore`; atualização da Seção 4; redação da Seção 5 (~4,5 págs) | `EP-07`, `trcsf26-2v1.md`, `plan.md §6.2`, `verbos.md`, `guia_revisao.md` | `build_paper.sh` com `0` referências indefinidas e `0` avisos BibTeX |
| **8.5** | Testes `pytest` (`test_sbc_figure_generator.py`, `test_plot_campaign_e2e.py`); revisão 5 etapas (`guia_revisao.md §3`); `./scripts/qa.sh`; documentação e commit | `RNF-001`, `RNF-003`, `RNF-006`, `RNF-007` | `./scripts/qa.sh` verde (cobertura ≥ 85%); `git status` limpo de `data/` e lixo LaTeX |

### 1.3 Fluxo do Pipeline

```mermaid
flowchart LR
    PROC["data/processed/ (7 artefatos Sprint 7)"] --> VAL["Validador SHA-256 (sprint07_analysis_report.json)"]
    VAL --> CLI["CLI plot-campaign"]
    CLI --> FIG["SbcFigureGenerator (IPlotExporter)"]
    CLI --> TAB["LaTeXTableGenerator (ITableExporter)"]
    FIG --> PDFS["relatorio-final/figures/ (fig03..fig08.pdf)"]
    TAB --> TEXS["relatorio-final/tables/ (tab03..tab04.tex)"]
    PDFS --> LATEX["relatorio-final/relatorio.tex + build_paper.sh (SBC 14 pags)"]
    TEXS --> LATEX
    TIKZ["topologia.tex + arquitetura-hexagonal.tex"] --> LATEX
```

### 1.4 Pré-Verificação (*Pre-flight Check*)

```bash
cd ~/github/projetos/lorawan-ns3-perf-eval
source .venv/bin/activate
./scripts/qa.sh
which pdflatex bibtex pdfinfo pdffonts
uv run python -c '
import hashlib, json, matplotlib
from pathlib import Path
proc = Path("data/processed")
rep = json.loads((proc / "sprint07_analysis_report.json").read_text(encoding="utf-8"))
assert rep["expected_runs"] == rep["found_runs"] == 1350 and rep["dirty_runs_count"] == 0
for fname, sha in rep["artifact_sha256"].items():
    assert hashlib.sha256((proc / fname).read_bytes()).hexdigest() == sha, fname
print("[OK] Sprint 7 integra; matplotlib", matplotlib.__version__)
'
```

## 2. Tarefa 8.1 — Portas `IPlotExporter`/`ITableExporter` e `SbcFigureGenerator`

### 2.1 Portas *Driven* (`src/ports/driven/plot_exporter.py`)

Módulo puro sem `pathlib`, `matplotlib`, `os`, `json` ou `csv` (**RNF-007**). Re-exportar em `src/ports/driven/__init__.py` e `src/ports/__init__.py`:

```python
"""Driven ports for deterministic SBC figure and LaTeX table export (RNF-007)."""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True, slots=True)
class ExportedArtifact:
    """Metadata of one deterministically exported figure or LaTeX table."""

    artifact_id: str
    filename: str
    kind: str  # "figure_pdf" | "table_tex"
    sha256: str
    size_bytes: int


@runtime_checkable
class IPlotExporter(Protocol):
    """Driven port exporting publication-grade PDF figures from processed tables."""

    def export_campaign_figures(
        self,
        processed_dir: str,
        output_dir: str,
    ) -> tuple[ExportedArtifact, ...]: ...


@runtime_checkable
class ITableExporter(Protocol):
    """Driven port exporting deterministic LaTeX tables from processed data."""

    def export_campaign_tables(
        self,
        processed_dir: str,
        output_dir: str,
    ) -> tuple[ExportedArtifact, ...]: ...
```

### 2.2 Especificação das 6 Figuras PDF (`src/adapters/driven/sbc_figure_generator.py`)

Numeração contínua após as Figuras TikZ `1–2` herdadas do Relatório Parcial (`topologia.tex`, `arquitetura-hexagonal.tex`). Todas leem apenas `data/processed/` e exibem barras de erro IC 95% ($n = 30$):

| `artifact_id` | Arquivo PDF | Dimensão (`in`) | Insumos | Painéis e Conteúdo | Alvo |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `fig03` | `fig03_pdr_vs_density.pdf` | `6,2 × 2,7` | `point_statistics.csv`, `factorial_anova_and_h1.json` | `1 × 2`: **(a)** $T\_{\\text{app}} = 60\\text{ s}$, **(b)** $600\\text{ s}$ (`factors`, $R = 2000\\text{ m}$). $\\mathrm{PDR}_{\\text{e2e}}$ em `[0; 1,05]` vs. $N \\in {100..2000}$ para `DISTANCE`, `RANDOM` e `ADR`, com curva de ajuste log-linear de $H_1$ em `RANDOM` ($R^2_{\\log}$ anotado). | `QP-01`, `QP-02`, $H_1$, $H_2$ |
| `fig04` | `fig04_goodput_and_collisions.pdf` | `6,2 × 2,7` | `point_statistics.csv` | `1 × 2` (`factors`, $R = 2000\\text{ m}$): **(a)** *Goodput* $S$ (`bit/s`) e **(b)** Taxa de colisão co-canal $R\_{\\text{coll}}$ vs. $N$, comparando `DISTANCE`, `RANDOM` e `ADR` em `60 s` e `600 s`. | `QP-01`, `QP-02` |
| `fig05` | `fig05_sf_distribution_collisions.pdf` | `6,2 × 2,8` | `sf_distribution_statistics.csv` | `1 × 2` em $N = 1000$: **(a)** `tx_share_mean` (`SF7..SF12`, barras agrupadas) em `factors` ($R = 2000\\text{ m}, 60\\text{ s}$, `RANDOM`/`DISTANCE`/`ADR`) e **(b)** `E-R` ($R = 6000\\text{ m}, 600\\text{ s}$, `DISTANCE`/`ADR`), evidenciando retenção em `SF12` no `ADR` e distribuição multi-SF em `E-R`. | `QP-02`, $H_2$, `E-R` |
| `fig06` | `fig06_duty_cycle_impact_h3.pdf` | `6,2 × 4,2` | `point_statistics.csv`, `hypothesis_paired_tests.csv` | `2 × 2` (`ADR`, $60\\text{ s}$, $R = 2000\\text{ m}$, `DC_ON` vs. `DC_OFF`): **(a)** `dc_block_rate`, **(b)** $\\mathrm{PDR}_{\\text{e2e}}$ e $\\mathrm{PDR}_{\\text{phy}}$, **(c)** atraso $\\bar{D}$ (`ms`), **(d)** energia $E\_{\\text{pkt}}$ (`J/pacote`, escala log). Marca significância (`*`, $p < 0{,}05$). | `QP-03`, $H_3$ |
| `fig07` | `fig07_energy_per_packet.pdf` | `6,2 × 2,7` | `point_statistics.csv` | `1 × 2` em escala logarítmica (`J/pacote`): **(a)** $60\\text{ s}$ e **(b)** $600\\text{ s}$ (`factors`, $R = 2000\\text{ m}$) para `DISTANCE`, `RANDOM` e `ADR`. | `QP-01`, `QP-02`, $H_2$ |
| `fig08` | `fig08_jfi_spatial_fairness.pdf` | `6,2 × 2,8` | `point_statistics.csv`, `stratified_jfi_statistics.csv` | `1 × 2`: **(a)** JFI global vs. $N$ (`factors` `60 s`/`600 s` e `E-R` `600 s`); **(b)** $\\mathrm{PDR}\_{\\text{e2e}}$ por coroa 3D (`Interna`, `Intermediária`, `Externa`) em $N = 2000$ (`R = 2000 m, 60 s` e `R = 6000 m, 600 s`). | `QP-04`, `E-R` |

**Guarda de escala logarítmica:** em eixos log (`fig06d`, `fig07`), se `ci95_lower <= 0`, truncar apenas o limite inferior da barra visual em `max(ci95_lower, 0.1 * mean)` para evitar exceção no `matplotlib`, mantendo a média intacta.

## 3. Tarefa 8.2 — `LaTeXTableGenerator` e Subcomando CLI `plot-campaign`

### 3.1 Gerador de Tabelas LaTeX (`src/adapters/driven/latex_table_generator.py`)

Implementa `ITableExporter` com escrita atômica, `booktabs` (sem linhas verticais), vírgula decimal e notação científica $a \\times 10^{b}$ para $|p| < 10^{-3}$:

- **`tab03_paired_tests_summary.tex`** (`artifact_id = "tab03"`): síntese de `hypothesis_paired_tests.csv` ($\\nu = 29$, $\\alpha = 0{,}05$) com contrastes representativos de `H2` (`ADR` vs. `RANDOM`), `H2-DIST` (`ADR` vs. `DISTANCE`, $R = 2000\\text{ m}$ e $6000\\text{ m}$) e `H3` (`DC_ON` vs. `DC_OFF`, `ADR`, `60 s`) para $\\mathrm{PDR}_{\\text{e2e}}$, $E_{\\text{pkt}}$, `dc_block_rate` e $\\bar{D}$ ($\\bar{d}$, IC 95%, $t$, *p*-valor, significância).
- **`tab04_three_way_anova.tex`** (`artifact_id = "tab04"`): ANOVA $5 \\times 3 \\times 2$ (`factorial_anova_and_h1.json`, $n = 900$, $\\nu\_{\\text{total}} = 899$) com $\\eta^2\\ (%)$ e códigos de significância (`***` $p < 0{,}001$) para `A: N`, `B: SF`, `C: T_app`, `AB`, `AC`, `BC`, `ABC` e `Erro` nas `5` métricas (`PDR_e2e`, *Goodput*, $R\_{\\text{coll}}$, $E\_{\\text{pkt}}$, `JFI`), mais nota de rodapé com $R^2\_{\\log}$ vs. $R^2\_{\\text{lin}}$ de $H_1$.

Re-exportar `SbcFigureGenerator`, `LaTeXTableGenerator` e `validate_processed_manifest` em `src/adapters/driven/__init__.py` e `src/adapters/__init__.py`.

### 3.2 Validação de Insumos e Subcomando CLI `plot-campaign` (`src/adapters/driving/cli.py`)

Função compartilhada `validate_processed_manifest(processed_dir: Path) -> str` verifica existência e integridade SHA-256 dos `6` arquivos listados em `sprint07_analysis_report.json` (lançando `CampaignAuditError` em qualquer divergência) e retorna o SHA-256 do próprio relatório.

Opções do subcomando `plot-campaign`:

| Opção | Padrão | Descrição |
| :--- | :--- | :--- |
| `--processed-dir` | `data/processed` | Diretório dos `7` artefatos da Sprint 7 |
| `--figures-dir` | `docs/trabalho/sbc-papers/relatorio-final/figures` | Destino das `6` figuras PDF |
| `--tables-dir` | `docs/trabalho/sbc-papers/relatorio-final/tables` | Destino das `2` tabelas `.tex` |
| `--manifest-out` | `data/processed/sprint08_figures_manifest.json` | Manifesto JSON atômico com hashes das `8` saídas |
| `--skip-input-hash-check` | `False` | Desabilita validação do manifesto em fixtures sintéticas |

Fluxo de `_handle_plot_campaign`: validar manifesto (salvo `--skip-input-hash-check`) $\\to$ executar `SbcFigureGenerator` e `LaTeXTableGenerator` $\\to$ gravar `--manifest-out` com `processed_dir`, `source_manifest_sha256`, `matplotlib_version` e lista ordenada de `ExportedArtifact` $\\to$ imprimir `[PLOT-OK] figures=6 tables=2 manifest=... elapsed_s=...` e retornar `0` (ou `1` em `DomainError`/`FileNotFoundError`).

## 4. Tarefa 8.3 — Execução Oficial e Auditoria Determinística (`RNF-001`)

```bash
uv run python -m src.adapters.driving.cli plot-campaign \
  --processed-dir data/processed \
  --figures-dir docs/trabalho/sbc-papers/relatorio-final/figures \
  --tables-dir docs/trabalho/sbc-papers/relatorio-final/tables \
  --manifest-out data/processed/sprint08_figures_manifest.json
```

Auditoria obrigatória após a geração:

```bash
uv run python - <<'PY'
import hashlib, json, shutil, subprocess
from pathlib import Path

fig_dir = Path("docs/trabalho/sbc-papers/relatorio-final/figures")
tab_dir = Path("docs/trabalho/sbc-papers/relatorio-final/tables")
manifest = json.loads(Path("data/processed/sprint08_figures_manifest.json").read_text())
assert len(manifest["artifacts"]) == 8

for art in manifest["artifacts"]:
    fpath = (fig_dir if art["kind"] == "figure_pdf" else tab_dir) / art["filename"]
    assert fpath.is_file() and fpath.stat().st_size == art["size_bytes"]
    assert hashlib.sha256(fpath.read_bytes()).hexdigest() == art["sha256"]
    if art["kind"] == "figure_pdf":
        info = subprocess.check_output(["pdfinfo", str(fpath)], text=True)
        assert any(ln.startswith("Pages:") and ln.split()[-1] == "1" for ln in info.splitlines())
        fonts = subprocess.check_output(["pdffonts", str(fpath)], text=True)
        assert "yes" in fonts, f"Fonte nao embutida em {art['filename']}"

tmp = Path("/tmp/s8_det")
if tmp.exists():
    shutil.rmtree(tmp)
subprocess.check_call([
    "uv", "run", "python", "-m", "src.adapters.driving.cli", "plot-campaign",
    "--processed-dir", "data/processed",
    "--figures-dir", str(tmp / "figures"),
    "--tables-dir", str(tmp / "tables"),
    "--manifest-out", str(tmp / "manifest.json"),
])
for art in manifest["artifacts"]:
    sub = "figures" if art["kind"] == "figure_pdf" else "tables"
    assert hashlib.sha256((tmp / sub / art["filename"]).read_bytes()).hexdigest() == art["sha256"]
shutil.rmtree(tmp)
print("[PASS] 6 PDFs vetoriais e 2 tabelas LaTeX deterministicos, paginados e com fontes embutidas.")
PY
```

Inspecionar visualmente os `6` PDFs para confirmar ausência de sobreposição de rótulos, legendas cortadas ou texto ilegível.

## 5. Tarefa 8.4 — Projeto LaTeX `relatorio-final/` (14 Páginas), Seção 4 e Seção 5

### 5.1 Bootstrap do Projeto e Ajuste de `.gitignore`

1. Atualizar [.gitignore](../../.gitignore): alterar os padrões de intermediários LaTeX de `docs/sbc-papers/**` para `docs/trabalho/sbc-papers/**` (`.aux`, `.bbl`, `.blg`, `.out`, `.toc`, `.fls`, `.fdb_latexmk`), refletindo a reorganização de `docs/`.
1. Criar `docs/trabalho/sbc-papers/relatorio-final/` copiando de [proposta-parcial/](sbc-papers/proposta-parcial/): `sbc-template.sty`, `sbc.bst`, `referencias.bib`, `figures/topologia.tex` e `figures/arquitetura-hexagonal.tex`.
1. Criar `build_paper.sh` com `TARGET="relatorio"` e `TARGET_PAGES=14`, mantendo as 4 auditorias automáticas (`Citation/Reference undefined`, avisos BibTeX, `Overfull \hbox`, contagem `STRICT_PAGES=1`).

### 5.2 Orçamento Editorial de `relatorio.tex` ([plan.md §6.2](plan.md#62-relat%C3%B3rio-final-14-p%C3%A1ginas--entrega-em-25012027))

| Seção | Ação na Sprint 8 | Meta (págs) |
| :--- | :--- | :---: |
| Cabeçalho, Abstract, Resumo | Converter para relatório final com síntese quantitativa | 0,5 |
| **1. Introdução** | Consolidar da proposta (tempo verbal realizado) | 1,5 |
| **2. O Problema de Pesquisa** | Preservar `QP-01..QP-04` e $H_1..H_3$ integralmente | 1,0 |
| **3. Trabalhos Relacionados** | Preservar 13 artigos IEEE + Tabela 1 | 2,0 |
| **4. Arquitetura e Modelo Experimental** | Atualizar com execução real: `adrHistoryRange = 4`, `3000/6600 s` ($T\_{\\text{eff}} = 3600\\text{ s}$), `D-SINGLE` PDR=1,0000 (`CA-003`), host `i7-1355U` (`2P+8E`, `--workers 9`, [nota.md](nota.md)), `1350` runs (`4,80 GiB`, commit `3337415`), `CA-007` e Tabela 2 revisada | 2,0 |
| **5. Avaliação de Desempenho e Resultados** | **Redação completa** (5 subseções, Figuras 3–8, Tabelas 3–4) | **4,5** |
| **6. Conclusões e Trabalhos Futuros** | Esqueleto estrutural (fechamento definitivo na Sprint 9) | 1,0 |
| **7. Referências Bibliográficas** | `referencias.bib` via `sbc.bst` (100% citadas) | 1,5 |
| **Total Alvo** | — | **14,0** |

### 5.3 Estrutura Obrigatória da Seção 5

Redigir em voz passiva sintética/pronominal ([verbos.md](verbos.md)), empregando terminologia uniforme ([termos-tecnicos-lorawan.md](termos-tecnicos-lorawan.md)) e citando todas as Figuras `3–8` e Tabelas `3–4` ([guia_revisao.md §2.9](guia_revisao.md)):

- **`5.1 Escalabilidade ALOHA e Degradação sob Carga (QP-01 e H1)`:** `Figuras 3–4`; queda monotônica em `RANDOM` (`0,7801 ± 0,0120` $\\to$ `0,2597 ± 0,0031` em `60 s`; `0,9911` $\\to$ `0,8784` em `600 s`); confronto entre $R^2\_{\\log}$ (`0,9516` / `0,8495`) e $R^2\_{\\text{lin}}$ (`0,9644` / `0,9997`) e saturação de *goodput*.
- **`5.2 Estratégias de SF e Gargalo de Downlink do ADR (QP-02 e H2)`:** `Figuras 3 e 5`, `Tabela 3`; refutação empírica de $H_2$ (`ADR` abaixo de `RANDOM` em `10/10` estratos e de `DISTANCE` em `15/15`, $p \\le 3{,}24 \\times 10^{-2}$); explicação física pela retenção em `SF12` sob fila de *downlink* limitada pelo *duty cycle* de 1% no gateway único.
- **`5.3 Impacto Isolado do Duty Cycle de 1% (QP-03 e H3)`:** `Figura 6`, `Tabela 3`; confirmação de $H_3$ (`dc_block_rate` `12,75%`–`63,10%` vs. `0%`; queda de $\\mathrm{PDR}_{\\text{e2e}}$ até `-22,95` p.p. em $N=250$; aumento de $\\bar{D}$ em `+1002` a `+2440 ms`; mascaramento físico em $N \\ge 500$ com elevação de $\\mathrm{PDR}_{\\text{phy}}$ e queda de $E\_{\\text{pkt}}$).
- **`5.4 Consumo Energético, Equidade Espacial (QP-04) e Raio Celular (E-R)`:** `Figuras 7–8` e `Figura 5b`; custo $E\_{\\text{pkt}}$ (incluindo regime saturado de `ADR` em $N=2000, 60\\text{ s}$ com $P\_{\\text{succ}} = 31 \\implies 264{,}47\\text{ J/pkt}$); JFI global e coroas 3D em $R = 2000\\text{ m}$ (`DISTANCE` `0,6706` vs. `ADR` `0,0044` em `60 s`) e $R = 6000\\text{ m}$ (`DISTANCE` `0,9418` multi-SF vs. `ADR` `0,2791` em `600 s`).
- **`5.5 Análise Fatorial da Variância (ANOVA 5 × 3 × 2)`:** `Tabela 4`; decomposição $\\eta^2$ nos `900` cenários (`factors`, $\\nu\_{\\text{total}} = 899$) — dominância de `B: SF` em PDR (`35,64%`) e JFI (`40,46%`), `A: N` e `ABC` em colisões (`30,60%` e `25,66%`), erro residual `< 0,40%` exceto em energia (`62,50%` pela dispersão no colapso do `ADR`).

Compilar via `./build_paper.sh` em `docs/trabalho/sbc-papers/relatorio-final/` e verificar `0` referências indefinidas, `0` avisos BibTeX, `Overfull \hbox <= 5` e contagem de `13–14` páginas.

## 6. Tarefa 8.5 — Testes, Revisão 5 Etapas, QA e Commit (`RNF-003`, `RNF-006`)

### 6.1 Suíte de Testes (`tests/`)

Manter os `147` testes existentes e adicionar:

| Arquivo | Asserções Obrigatórias | Rastreabilidade |
| :--- | :--- | :--- |
| `tests/unit/test_sbc_figure_generator.py` | Conformidade a `IPlotExporter`/`ITableExporter`; geração das `6` figuras (`%PDF-`) e `2` `.tex` (`booktabs`, vírgula decimal) em `tmp_path`; SHA-256 idêntico em duas execuções (**RNF-001**); guarda log para `ci_lower <= 0`; `CampaignAuditError` para hash divergente. | `RNF-001`, `RNF-003`, `RNF-007` |
| `tests/integration/test_plot_campaign_e2e.py` | CLI `plot-campaign` E2E sobre saída de `analyze-campaign` em `tmp_path`: `exit code 0`, `8` saídas + manifesto JSON conferido; `exit code 1` quando CSV de entrada é adulterado. | `RF-009`, `RNF-001`, `RNF-003` |
| `tests/unit/test_rnf007_core_isolation.py` | *(Herdado)* `src/ports/driven/plot_exporter.py` livre de `pathlib`, `matplotlib`, `os`, `json` e `csv`. | `RNF-007` |

### 6.2 Revisão Editorial, QA e Versionamento

1. Aplicar as 5 etapas de [guia_revisao.md §3](guia_revisao.md) (linguística, textual, estrutural, científica e editorial) sobre as Seções 4 e 5 de `relatorio.tex`, conferindo todos os números contra `data/processed/`.
1. Executar `./scripts/qa.sh` (meta: `ruff`, `mypy --strict`, `mdformat` e `pytest` 100% verdes, cobertura ≥ 85%).
1. Preencher a Seção 8 deste documento e atualizar [backlog.md](backlog.md), [estrutura_pasta.md](estrutura_pasta.md) e [README.md](../../README.md).
1. Conferir em `git status -s` ausência de arquivos de `data/` e intermediários LaTeX, e commitar:

```bash
git add .gitignore src/ tests/ docs/trabalho/sbc-papers/relatorio-final/ \
  docs/trabalho/sprint08.md docs/trabalho/backlog.md docs/trabalho/estrutura_pasta.md README.md

git commit -m "feat(viz,paper): implementa SbcFigureGenerator, LaTeXTableGenerator, CLI plot-campaign e Secao 5 do Relatorio Final SBC (EP-06/EP-07 Sprint 8, RNF-001, RNF-003, RNF-006..007, ADR-002..003)"
```

## 7. Critérios de Homologação e Checklist (DoD)

| Critério | Verificação | Condição de Aprovação |
| :--- | :--- | :--- |
| **Isolamento e Tipagem (`RNF-003`, `RNF-007`)** | `test_rnf007_core_isolation.py` + `mypy --strict src/` | `src/ports/driven/plot_exporter.py` puro; zero `# type: ignore` em `src/`. |
| **Determinismo Visual (`RNF-001`)** | `test_sbc_figure_generator.py` + auditoria Tarefa 8.3 | SHA-256 idêntico em reexecução nos `6` PDFs e `2` `.tex`; `1` página/PDF; fontes embutidas. |
| **Qualidade Gráfica e Numérica** | Inspeção visual + `LaTeXTableGenerator` | Escala de cinza legível (Jain Cap. 10), barras IC 95%, zero transcrição manual nas Tabelas 3–4. |
| **Compilação SBC (`EP-07`)** | `./build_paper.sh` em `relatorio-final/` | `0` referências indefinidas, `0` avisos BibTeX, Figuras `1–8` e Tabelas `1–4` citadas, `13–14` páginas. |
| **QA e Rastreabilidade (`RNF-003`, `RNF-006`)** | `./scripts/qa.sh` + `git status -s` | Cobertura ≥ 85%; zero arquivos de `data/` ou intermediários LaTeX rastreados. |

- [x] **[8.1]** `IPlotExporter`, `ITableExporter`, `ExportedArtifact` e `SbcFigureGenerator` (`fig03..fig08`) implementados (`RNF-007`, `mypy --strict`).
- [x] **[8.2]** `LaTeXTableGenerator` (`tab03`, `tab04`), `validate_processed_manifest` e CLI `plot-campaign` implementados com escrita atômica.
- [x] **[8.3]** `plot-campaign` executado sobre `data/processed/`; `8` artefatos auditados (SHA-256, `pdfinfo`, `pdffonts`, inspeção visual).
- [x] **[8.4]** `.gitignore` corrigido; `relatorio-final/` estruturado (`build_paper.sh` 14 págs); Seção 4 atualizada e Seção 5 redigida e compilada sem erros.
- [x] **[8.5]** Testes novos em `./scripts/qa.sh` (cobertura ≥ 85%), revisão 5 etapas concluída, Seção 8 preenchida, docs atualizadas.

## 8. Registro de Execução (Homologado)

- **Geração (`plot-campaign`):** `1,57 s` (`matplotlib 3.11.2`) produzindo `6` PDFs vetoriais (`fig03..fig08`, `26–79 KiB` cada) em `docs/trabalho/sbc-papers/relatorio-final/figures/`, `2` tabelas LaTeX (`tab03`: `2,9 KiB`, `tab04`: `2,0 KiB`) em `docs/trabalho/sbc-papers/relatorio-final/tables/` e manifesto atômico `data/processed/sprint08_figures_manifest.json` (`source_manifest_sha256 = 60c71dd31575ca85...`).
- **Determinismo (`RNF-001`):** reexecução independente produziu SHA-256 100% byte-idêntico nos `8` artefatos (`fig03 = 68aee4d766dc5375...`, `fig04 = 3ea36905204e8f72...`, `fig05 = af3cc4ddbed79299...`, `fig06 = 5573f5f6803460d6...`, `fig07 = 6a1c897cb77dc677...`, `fig08 = 2cd031d7fd095d6e...`, `tab03 = 98c910c44caf169d...`, `tab04 = e95c392de8004019...`), todos os PDFs com `1` página (`pdfinfo`) e fontes TrueType embutidas (`pdffonts`).
- **Compilação (`relatorio.pdf`):** `14` páginas (orçamento SBC com folga na pág. 14 para fechamento da Seção 6 na Sprint 9), `0` citações/referências indefinidas, `0` avisos BibTeX, `0` `Overfull \hbox`; todas as `8` figuras e `4` tabelas referenciadas no texto.
- **QA (`./scripts/qa.sh`):** `153` testes passando, `93%+` de cobertura global em `src/`, `ruff check`, `ruff format --check`, `mypy --strict` (zero `# type: ignore` nos 37 arquivos de `src/`), `test_rnf007_core_isolation.py` e `mdformat` 100% verdes.
- **Revisão (`guia_revisao.md`):** após inspeção visual dos 6 PDFs, aplicou-se escala logarítmica no eixo $N$ (eliminando sobreposição `100`/`250` e linearizando visualmente $H_1$ na Fig. 3), destaque de barras de erro IC 95% (`markersize = 3,0`, `capsize = 3,2`, `fill_between` translúcido + nota explícita em `relatorio.tex`), margem superior nos subpainéis da Fig. 6 (`*` limpos) e `{,}` + 5 casas decimais no contraste limítrofe de `tab03`; nas Seções 4–5 de `relatorio.tex`, confirmou-se voz passiva sintética sem 1ª pessoa nem tempo futuro residual e conferência numérica integral contra `data/processed/`.

## 9. Transição para a Sprint 9 (19/01/2027 a 25/01/2027 — Marco 2: `v1.0-final`)

1. Redação definitiva da **Seção 6 (*Conclusões e Trabalhos Futuros*)** com diretrizes de dimensionamento LoRaWAN Classe A (`DISTANCE` vs. `ADR` sob DC 1%) e limitações.
1. Ajuste fino de layout para **exatamente `14` páginas SBC** (`STRICT_PAGES=1 ./build_paper.sh`), cópia homologada em `docs/trabalho/sbc-papers/entregas/relatorio-final-2027-01-25.pdf` e apresentação Beamer (20 min).
1. Execução final de `./scripts/qa.sh`, atualização final do [README.md](../../README.md) e criação da tag **`v1.0-final`**.
