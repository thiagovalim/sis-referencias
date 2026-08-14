#!/usr/bin/env bash
# Recalcula o manifest.json a partir dos arquivos em dados/.
#
# 🔑 Rode SEMPRE que trocar qualquer arquivo. O ERP confere o SHA-256 declarado aqui contra o que
#    baixou e RECUSA a importação se divergir — arquivo novo com hash velho não entra, e o operador
#    vê "SHA-256 divergente" sem saber que o manifest é que ficou para trás.
#
# Uso:  bash scripts/gerar-manifest.sh [versao]
#       versao — rótulo do pacote inteiro (default: a data de hoje, AAAA.MM.DD).
set -euo pipefail

cd "$(dirname "$0")/.."

VERSAO="${1:-$(date +%Y.%m.%d)}"

# O `tipo` é o nome do membro de ReferenceKind no ERP — ⛔ não invente rótulo: tipo desconhecido é
# ignorado em silêncio pelo atualizador (TryGetKind devolve false e o arquivo não é importado).
ARQUIVOS=(
  "Municipality:dados/municipios.txt"
  "Cfop:dados/cfop.csv"
  "Cest:dados/cest.csv"
  "Ibpt:dados/ibpt.zip"
  "CstIbsCbs:dados/ibscbs.csv"
)

itens=""
for entrada in "${ARQUIVOS[@]}"; do
  tipo="${entrada%%:*}"
  caminho="${entrada#*:}"

  if [[ ! -f "$caminho" ]]; then
    echo "ERRO: '$caminho' (tipo $tipo) não existe." >&2
    exit 1
  fi

  sha="$(sha256sum "$caminho" | cut -d' ' -f1)"
  [[ -n "$itens" ]] && itens+=","
  itens+=$'\n    { "tipo": "'$tipo'", "caminho": "'$caminho'", "sha256": "'$sha'" }'
done

cat > manifest.json <<JSON
{
  "versao": "$VERSAO",
  "arquivos": [$itens
  ]
}
JSON

echo "manifest.json gerado — versão $VERSAO"
cat manifest.json
