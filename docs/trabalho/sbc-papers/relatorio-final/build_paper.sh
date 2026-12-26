#!/bin/bash
set -e

# Configurações do Alvo (Marco 2 — Relatório Final SBC)
TARGET="relatorio"
TARGET_PAGES=14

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
