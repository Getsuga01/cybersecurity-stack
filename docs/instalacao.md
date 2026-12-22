# Instalação — Cybersecurity Stack

Passo a passo para colocar a stack em funcionamento do zero.

## Pré-requisitos

- Docker e Docker Compose instalados
- Git
- Acesso a terminal (Linux, macOS ou WSL2 no Windows)

---

## Passo 1 — Clonar o repositório

```bash
git clone https://github.com/Getsuga01/cybersecurity-stack.git
cd cybersecurity-stack
```

---

## Passo 2 — Configurar variáveis de ambiente

Copie o exemplo de variáveis (se existir) ou crie um arquivo `.env` na raiz:

```bash
# Exemplo de .env (não commite este arquivo)
WAZUH_API_PASSWORD=sua_senha_forte_aqui
```

> **Importante:** Nunca commite senhas ou chaves no Git.

---

## Passo 3 — Subir infraestrutura (Wazuh Manager + Dashboard)

```bash
docker compose up -d wazuh-manager wazuh-indexer wazuh-dashboard
```

Acesse o dashboard: `http://localhost:5601`  
Usuário padrão: `admin` | Senha: `admin` (altere após o primeiro acesso)

---

## Passo 4 — Instalar Wazuh Agent nos servidores alvo

Em cada servidor que deseja monitorar:

```bash
# Debian/Ubuntu exemplo
wget https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/wazuh-agent_4.8.0-1_amd64.deb
sudo dpkg -i wazuh-agent_4.8.0-1_amd64.deb

# Copie a configuração do agente
sudo cp /caminho/para/integrityguard/wazuh/agent/ossec.conf /var/ossec/etc/ossec.conf

# Ajuste o endereço do Manager no ossec.conf se necessário
sudo systemctl start wazuh-agent
sudo systemctl enable wazuh-agent
```

Registre o agente no Manager via Wazuh Dashboard ou linha de comando.

---

## Passo 5 — Executar scan de vulnerabilidades (Nuclei)

```bash
# Build da imagem Docker do scanner
docker build -t nuclei-scanner ./vulnscan/nuclei

# Execute o scan contra os alvos definidos
docker run --rm \
  -v $(pwd)/vulnscan/nuclei/templates:/opt/nuclei/templates:ro \
  -v $(pwd)/vulnscan/nuclei/targets.txt:/opt/nuclei/targets.txt:ro \
  -v $(pwd)/vulnscan/results:/opt/nuclei/results \
  nuclei-scanner:test \
  -tl /opt/nuclei/templates -l /opt/nuclei/targets.txt -json -o /opt/nuclei/results/resultado.json
```

Ou localmente, se tiver o Nuclei instalado:

```bash
./vulnscan/nuclei/scan.sh -t vulnscan/nuclei/targets.txt -d vulnscan/nuclei/templates
```

---

## Passo 6 — Consolidar relatórios

```bash
./shared/scripts/consolidate-reports.sh \
  vulnscan/results/nuclei-results-*.json \
  integrityguard/wazuh/manager/logs/alerts/alerts.log
```

O relatório consolidado será salvo em `shared/dashboards/`.

---

## Troubleshooting

| Problema | Solução |
|----------|---------|
| Wazuh Manager não sobe | Verifique `docker compose logs wazuh-manager` |
| Agente não se conecta | Confirme que a porta 1515/udp está aberta entre agente e manager |
| Nuclei não encontra templates | Verifique o caminho passado em `-t` ou `-tl` |
| Alertas não disparam | Confirme que o módulo `<syscheck>` está ativo no `ossec.conf` |
