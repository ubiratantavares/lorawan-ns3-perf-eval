#!/bin/bash
set -e

TARGET="apresentacao"
MAX_SLIDES=24

echo "=== [1/4] Primeira Passada: pdflatex ==="
pdflatex -interaction=nonstopmode -halt-on-error "${TARGET}.tex" > /dev/null

echo "=== [2/4] Executando BibTeX ==="
bibtex "${TARGET}" > bibtex.log 2>&1

echo "=== [3/4] Segunda Passada: pdflatex ==="
pdflatex -interaction=nonstopmode -halt-on-error "${TARGET}.tex" > /dev/null

echo "=== [4/4] Terceira Passada: pdflatex ==="
pdflatex -interaction=nonstopmode -halt-on-error "${TARGET}.tex" > /dev/null

echo ""
echo "================================================================"
echo "              AUDITORIA DA APRESENTAÇÃO BEAMER                  "
echo "================================================================"

if grep -qE "(Citation|Reference) .* undefined" "${TARGET}.log"; then
  echo "ERRO CRÍTICO: Citações ou referências indefinidas:"
  grep -E "(Citation|Reference) .* undefined" "${TARGET}.log"
  exit 1
fi
echo "✓ Citações e referências cruzadas 100% resolvidas."

if grep -qiE "warning" bibtex.log; then
  echo "ERRO: Avisos detectados no BibTeX:"
  cat bibtex.log
  exit 1
fi
echo "✓ Arquivo .bbl gerado com zero avisos no BibTeX."

OVERFULL_H=$(grep -c "Overfull \\\\hbox" "${TARGET}.log" || true)
OVERFULL_V=$(grep -c "Overfull \\\\vbox" "${TARGET}.log" || true)
echo "Overfull hbox: ${OVERFULL_H} | Overfull vbox: ${OVERFULL_V}"

TOTAL_PAGES=$(pdfinfo "${TARGET}.pdf" | awk '/^Pages:/ {print $2}')
echo "Total de páginas PDF geradas: ${TOTAL_PAGES} (Limite máximo: ${MAX_SLIDES})"

if [ "${TOTAL_PAGES}" -gt "${MAX_SLIDES}" ]; then
  echo "ERRO: O número de páginas (${TOTAL_PAGES}) excedeu o limite de ${MAX_SLIDES} slides."
  exit 1
fi

echo "================================================================"
echo "✓ Apresentação compilada com sucesso: ${TARGET}.pdf"
echo "================================================================"
