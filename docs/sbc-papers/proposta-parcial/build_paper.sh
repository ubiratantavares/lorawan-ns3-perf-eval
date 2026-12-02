#!/bin/bash
set -e

# Cores para formatação no terminal
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

TARGET="proposta"
TARGET_TEX="${TARGET}.tex"
TARGET_PDF="${TARGET}.pdf"
TARGET_LOG="${TARGET}.log"
META_PAGINAS=10

echo -e "${BLUE}=== [1/4] Primeira Passada: pdflatex (Registrando Citações no .aux) ===${NC}"
pdflatex -interaction=nonstopmode "${TARGET_TEX}" > /dev/null

echo -e "${BLUE}=== [2/4] Executando BibTeX (Processando referencias.bib) ===${NC}"
if ! bibtex "${TARGET}" > bibtex_output.tmp 2>&1; then
    echo -e "${RED}[ERRO] Falha crítica na execução do BibTeX:${NC}"
    cat bibtex_output.tmp
    rm -f bibtex_output.tmp
    exit 1
fi

# Alerta sobre possíveis avisos do BibTeX (ex: chaves não encontradas ou campos ausentes)
if grep -i "warning" bibtex_output.tmp > /dev/null; then
    echo -e "${YELLOW}[AVISO BIBTEX] Foram encontrados alertas na bibliografia:${NC}"
    grep -i "warning" bibtex_output.tmp | head -n 10
fi
rm -f bibtex_output.tmp

echo -e "${BLUE}=== [3/4] Segunda Passada: pdflatex (Vinculando Chaves Bibliográficas) ===${NC}"
pdflatex -interaction=nonstopmode "${TARGET_TEX}" > /dev/null

echo -e "${BLUE}=== [4/4] Terceira Passada: pdflatex (Resolvendo Referências Cruzadas e Layout) ===${NC}"
pdflatex -interaction=nonstopmode "${TARGET_TEX}" > /dev/null

echo ""
echo -e "${GREEN}================================================================${NC}"
echo -e "${GREEN}             Compilação Concluída com Sucesso!                 ${NC}"
echo -e "${GREEN}================================================================${NC}"

# 1. Auditoria de Citações Indefinidas
UNDEFINED_CITATIONS=$(grep -E "Citation .* undefined" "${TARGET_LOG}" || true)
if [ -n "${UNDEFINED_CITATIONS}" ]; then
    echo -e "${RED}[ALERTA] Existem citações não resolvidas no texto:[?]${NC}"
    echo "${UNDEFINED_CITATIONS}" | head -n 15
else
    echo -e "${GREEN}✓ Todas as citações bibliográficas foram resolvidas com sucesso.${NC}"
fi

# 2. Auditoria de Referências Cruzadas Quebradas
UNDEFINED_REFS=$(grep -E "Reference .* undefined" "${TARGET_LOG}" || true)
if [ -n "${UNDEFINED_REFS}" ]; then
    echo -e "${RED}[ALERTA] Existem referências cruzadas quebradas (figuras/tabelas/seções):${NC}"
    echo "${UNDEFINED_REFS}"
else
    echo -e "${GREEN}✓ Todas as referências a seções, tabelas e figuras estão consistentes.${NC}"
fi

# 3. Auditoria Estrita da Contagem de Páginas (Diretrizes SBC - 10 Páginas)
if command -v pdfinfo > /dev/null 2>&1; then
    TOTAL_PAGES=$(pdfinfo "${TARGET_PDF}" | grep Pages | awk '{print $2}')
    echo ""
    echo -e "PDF Gerado: ${BLUE}${TARGET_PDF}${NC}"
    echo -e "Contagem Atual: ${TOTAL_PAGES} páginas | Meta Normativa: ${META_PAGINAS} páginas"

    if [ "${TOTAL_PAGES}" -eq "${META_PAGINAS}" ]; then
        echo -e "${GREEN}✓ CONFORME: O documento atingiu exatamente as ${META_PAGINAS} páginas obrigatórias!${NC}"
    elif [ "${TOTAL_PAGES}" -lt "${META_PAGINAS}" ]; then
        RESTANTE=$((META_PAGINAS - TOTAL_PAGES))
        echo -e "${YELLOW}ℹ EM PROGRESSO: Documento com ${TOTAL_PAGES} páginas (faltam ${RESTANTE} pág(s) para fechar o orçamento das Seções 4 e 5).${NC}"
    else
        EXCESSO=$((TOTAL_PAGES - META_PAGINAS))
        echo -e "${RED}⚠ ATENÇÃO: O documento excedeu o limite estrito da SBC em ${EXCESSO} página(s)! É necessário condensar o texto.${NC}"
    fi
else
    echo -e "${YELLOW}[AVISO] Utilitário pdfinfo não encontrado. Instale 'poppler-utils' para auditoria de páginas.${NC}"
fi
echo -e "${GREEN}================================================================${NC}"
