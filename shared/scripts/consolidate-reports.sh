#!/usr/bin/env bash
# consolidate-reports.sh - Consolida resultados do Nuclei e alertas do Wazuh
#
# Uso:
#   ./consolidate-reports.sh [resultado_nuclei.json] [arquivo_alertas_wazuh.log]
#
# Exemplo:
#   ./consolidate-reports.sh vulnscan/results/nuclei-results.json \
#     integrityguard/wazuh/manager/logs/alerts/alerts.log

set -euo pipefail

VULN_FILE="${1:-}"
WAZUH_LOG="${2:-}"
OUTPUT_FILE="shared/dashboards/consolidado-$(date +%Y%m%d-%H%M%S).txt"

echo "=============================================="
echo "  RELATÓRIO CONSOLIDADO DE SEGURANÇA"
echo "  Data: $(date '+%Y/%m/%d %H:%M:%S')"
echo "=============================================="
echo ""

if [[ -n "$VULN_FILE" && -f "$VULN_FILE" ]]; then
  echo "[VULNSCAN] Resultados de vulnerabilidades (Nuclei):"
  echo "-----------------------------------------------"
  if command -v jq >/dev/null 2>&1; then
    jq -r '. | "  - [\(.info.severity // "desconhecida")] \(.info.name) — \(.host // "desconhecido")"' "$VULN_FILE" 2>/dev/null || \
      grep -o '"info":{[^}]*}' "$VULN_FILE" | head -20
  else
    echo "  (Instale o jq para visualização estruturada)"
    head -50 "$VULN_FILE"
  fi
  echo ""
fi

if [[ -n "$WAZUH_LOG" && -f "$WAZUH_LOG" ]]; then
  echo "[INTEGRITYGUARD] Alertas de integridade (Wazuh):"
  echo "-----------------------------------------------"
  grep -i "File.*was modified\|New file:\|Integrity checksum changed" "$WAZUH_LOG" | tail -20 || \
    echo "  Nenhum alerta de integridade encontrado no log informado."
  echo ""
fi

echo "=============================================="
echo "  Relatório salvo em: $OUTPUT_FILE"
echo "=============================================="

{
  echo "RELATÓRIO CONSOLIDADO DE SEGURANÇA"
  echo "Data: $(date '+%Y/%m/%d %H:%M:%S')"
  echo ""
  if [[ -n "$VULN_FILE" && -f "$VULN_FILE" ]]; then
    echo "[VULNSCAN] Resultados de vulnerabilidades (Nuclei):"
    cat "$VULN_FILE"
  fi
  if [[ -n "$WAZUH_LOG" && -f "$WAZUH_LOG" ]]; then
    echo "[INTEGRITYGUARD] Alertas de integridade (Wazuh):"
    tail -100 "$WAZUH_LOG"
  fi
} > "$OUTPUT_FILE"

echo "[+] Relatório consolidado gerado: $OUTPUT_FILE"
