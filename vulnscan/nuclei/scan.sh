#!/usr/bin/env bash
# scan.sh - Executa scanner Nuclei contra alvos definidos
#
# Uso:
#   ./scan.sh -t <arquivo_targets> -d <diretorio_templates> [-o <arquivo_saida>]
#
# Exemplo:
#   ./scan.sh -t targets.txt -d templates/
#
# AVISO LEGAL: Execute scans APENAS contra alvos que você possui ou tem
# autorização explícita por escrito para testar. Scans não autorizados são
# ilegais em muitas jurisdições. O uso indevido é de total responsabilidade
# do operador.

set -euo pipefail

TARGETS_FILE=""
TEMPLATES_DIR=""
OUTPUT_FILE="results/nuclei-results-$(date +%Y%m%d-%H%M%S).json"

# Banner de aviso legal obrigatório
echo "=============================================="
echo "  AVISO LEGAL - Scanner Nuclei"
echo "=============================================="
echo "Execute scans apenas contra alvos que você"
echo "possui ou tem autorização explícita para testar."
echo "Scans não autorizados são ilegais em muitas"
echo "jurisdições. Uso por sua própria responsabilidade."
echo "=============================================="
echo ""

# Confirmação interativa
read -p "Confirma que está autorizado a escanear os alvos informados? (sim/nao): " CONFIRM
if [[ "$CONFIRM" != "sim" ]]; then
  echo "Operação cancelada pelo usuário."
  exit 1
fi

while [[ $# -gt 0 ]]; do
  case "$1" in
    -t|--targets)
      TARGETS_FILE="$2"
      shift 2
      ;;
    -d|--templates)
      TEMPLATES_DIR="$2"
      shift 2
      ;;
    -o|--output)
      OUTPUT_FILE="$2"
      shift 2
      ;;
    -h|--help)
      echo "Uso: $0 -t <arquivo_targets> -d <diretorio_templates> [-o <arquivo_saida>]"
      exit 0
      ;;
    *)
      echo "Opção desconhecida: $1" >&2
      exit 1
      ;;
  esac
done

if [[ -z "$TARGETS_FILE" || ! -f "$TARGETS_FILE" ]]; then
  echo "Erro: arquivo de targets não especificado ou não encontrado." >&2
  exit 1
fi

if [[ -z "$TEMPLATES_DIR" || ! -d "$TEMPLATES_DIR" ]]; then
  echo "Erro: diretório de templates não especificado ou não encontrado." >&2
  exit 1
fi

mkdir -p results

echo "[+] Iniciando scan Nuclei..."
echo "    Targets: $TARGETS_FILE"
echo "    Templates: $TEMPLATES_DIR"
echo "    Saída: $OUTPUT_FILE"

nuclei -l "$TARGETS_FILE" -t "$TEMPLATES_DIR" -json -o "$OUTPUT_FILE" -silent

if [[ $? -eq 0 ]]; then
  echo "[+] Scan concluído. Resultado salvo em: $OUTPUT_FILE"
else
  echo "[!] Scan finalizado com erros ou sem resultados." >&2
  exit 1
fi
