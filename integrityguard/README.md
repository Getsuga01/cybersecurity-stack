# IntegrityGuard — Monitoramento de Integridade (Wazuh Syscheck)

Projeto baseado no [Wazuh](https://github.com/wazuh/wazuh) para monitoramento de
integridade de arquivos críticos (File Integrity Monitoring - FIM) e detecção de
alterações não autorizadas em servidores e endpoints.

## O que faz

- Monitora arquivos e diretórios críticos usando hashes (SHA-256)
- Detecta criações, modificações e exclusões de arquivos
- Emite alertas com nível de severidade quando integridade é violada
- Suporta múltiplos agentes reportando para um Manager central

## Estrutura

```
integrityguard/
├── wazuh/
│   ├── manager/
│   │   └── ossec.conf          # Config do Manager (syscheck ativo)
│   ├── agent/
│   │   └── ossec.conf          # Config do Agente (aponta para Manager)
│   └── rules/
│       └── local_rules.xml     # Regras customizadas de alerta
├── monitored-files/
│   └── critical-files.txt      # Lista de caminhos críticos
└── README.md
```

## Como usar

### 1. Configurar o Wazuh Manager

Acesse a interface web do Wazuh Dashboard (porta 5601 por padrão) ou edite
diretamente o arquivo `integrityguard/wazuh/manager/ossec.conf`.

Certifique-se de que o módulo `<syscheck>` está ativo com a frequência desejada
(ex: 21600 segundos = 6 horas).

### 2. Instalar o Agente em cada servidor

Copie `integrityguard/wazuh/agent/ossec.conf` para o servidor alvo e ajuste o
endereço do Manager:

```xml
<address>SEU_MANAGER_IP</address>
```

Instale o agente Wazuh e registre no Manager:

```bash
# Exemplo em sistemas baseados em Debian/Ubuntu
wget https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/wazuh-agent_4.8.0-1_amd64.deb
sudo dpkg -i wazuh-agent_4.8.0-1_amd64.deb
sudo systemctl start wazuh-agent
```

### 3. Monitorar arquivos críticos

Edite `integrityguard/monitored-files/critical-files.txt` com os caminhos
relevantes para sua infraestrutura e sincronize com a tag `<directories>` no
`ossec.conf` do agente.

### 4. Regras de alerta

As regras em `integrityguard/wazuh/rules/local_rules.xml` geram alertas para:

| ID | Severidade | Descrição |
|----|-----------|-----------|
| 100101 | 12 (Alta) | Alteração em /etc/passwd |
| 100102 | 10 (Média) | Alteração em sshd_config |
| 100103 | 7 (Baixa) | Novo arquivo em /etc/ |
| 100104 | 13 (Crítica) | Alteração em binários de sistema |

## Segurança

Never expõe o Manager diretamente na internet sem firewall adequado.
Use apenas redes internas ou VPN para comunicação entre Agentes e Manager.
