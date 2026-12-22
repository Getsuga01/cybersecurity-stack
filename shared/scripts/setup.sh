#!/usr/bin/env bash
# setup.sh - Configuração automatizada da Cybersecurity Stack
#
# Uso:
#   ./setup.sh
#
# O que faz:
#   1. Valida dependências (docker, docker-compose)
#   2. Cria arquivo .env a partir do exemplo (se existir)
#   3. Sobe Wazuh Manager + Dashboard via Docker Compose
#   4. Inicializa diretórios de resultados
#   5. Exibe instruções próximas

set -euo pipefail

echo "=============================================="
echo "  SETUP - Cybersecurity Stack"
echo "=============================================="
echo ""

# Verificar Docker
if ! command -v docker >/dev/null 2>&1; then
  echo "[!] Docker não encontrado. Instale o Docker primeiro."
  echo "    https://docs.docker.com/engine/install/"
  exit 1
fi

if ! command -v docker compose >/dev/null 2>&1 && ! command -v docker-compose >/dev/null 2>&1; then
  echo "[!] Docker Compose não encontrado."
  exit 1
fi

echo "[+] Docker e Docker Compose encontrados."

# Verificar arquivo .env
if [[ ! -f .env ]]; then
  if [[ -f .env.example ]]; then
    cp .env.example .env
    echo "[+] Arquivo .env criado a partir do .env.example"
    echo "[!] Edite o .env com suas configurações antes de continuar."
  else
    echo "[!] Nenhum .env.example encontrado. Crie um .env manualmente."
  fi
else
  echo "[+] Arquivo .env já existe."
fi

# Criar diretórios de resultados se não existirem
mkdir -p vulnscan/results shared/dashboards

echo "[+] Diretórios de resultados criados."

# Subir Wazuh
echo ""
echo "[+] Subindo Wazuh Manager, Indexer e Dashboard..."
docker compose up -d wazuh-manager wazuh-indexer wazuh-dashboard

echo ""
echo "=============================================="
echo "  SETUP CONCLUÍDO"
echo "=============================================="
echo ""
echo "Próximos passos:"
echo "  1. Acesse o Wazuh Dashboard: http://localhost:5601"
echo "     (usuário: admin | senha: admin - altere após o primeiro acesso)"
echo "  2. Instale o Wazuh Agent nos servidores alvo (veja docs/instalacao.md)"
echo "  3. Execute um scan de vulnerabilidades:"
echo "     ./vulnscan/nuclei/scan.sh -t vulnscan/nuclei/targets.txt -d vulnscan/nuclei/templates"
echo "  4. Consulte docs/runbook-incidente.md para procedimentos de resposta"
echo ""
