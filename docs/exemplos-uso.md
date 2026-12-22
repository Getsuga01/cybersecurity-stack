# Exemplos de Uso — Cybersecurity Stack

Guias práticos para colocar a stack em operação.

---

## 1. Primeiro scan de vulnerabilidades (Nuclei)

### Escanear um único alvo

```bash
./vulnscan/nuclei/scan.sh \
  -t <(echo "https://seu-dominio.com") \
  -d vulnscan/nuclei/templates
```

### Escanear múltiplos alvos

Crie um arquivo `targets.txt`:

```
https://app.seudominio.com
https://api.seudominio.com
http://192.168.1.50:8080
```

Execute:

```bash
./vulnscan/nuclei/scan.sh -t targets.txt -d vulnscan/nuclei/templates
```

Resultado será salvo em `vulnscan/results/nuclei-results-<timestamp>.json`.

### Interpretar o resultado (exemplo)

```json
{
  "template-id": "missing-security-headers",
  "info": {
    "name": "Missing Security Headers",
    "severity": "medium"
  },
  "host": "https://seu-dominio.com",
  "matched-at": "https://seu-dominio.com/"
}
```

> Ação recomendada: adicione cabeçalhos `Content-Security-Policy`, `X-Frame-Options` e `X-Content-Type-Options` no servidor web.

---

## 2. Monitorar integridade de servidor (Wazuh)

### Instalar o agente

```bash
# Debian/Ubuntu
wget https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/wazuh-agent_4.8.0-1_amd64.deb
sudo dpkg -i wazuh-agent_4.8.0-1_amd64.deb

# Copiar configuração do agente (ajuste o endereço do Manager)
sudo cp /caminho/para/integrityguard/wazuh/agent/ossec.conf /var/ossec/etc/ossec.conf

sudo systemctl enable wazuh-agent
sudo systemctl start wazuh-agent
```

### Registrar no Manager

Acesse o Wazuh Dashboard (`http://localhost:5601`) → **Agents** → **Add agent** → siga o assistente.

### Testar a detecção

No servidor monitorado:

```bash
# Teste: altere um arquivo crítico
echo "teste" >> /etc/ssh/sshd_config
# Aguarde até 6 horas (frequência do Syscheck) ou force:
sudo systemctl restart wazuh-agent
```

Verifique no Wazuh Dashboard se o alerta da regra **100202** (login root via SSH) ou **100102** (alteração em sshd_config) disparou.

---

## 3. Consolidar relatórios

```bash
./shared/scripts/consolidate-reports.sh \
  vulnscan/results/nuclei-results-20261220-143000.json \
  integrityguard/wazuh/manager/logs/alerts/alerts.log
```

Saída será salva em `shared/dashboards/consolidado-<timestamp>.txt`.

---

## 4. Automatizar scans (cron)

Exemplo de execução diária às 2h:

```bash
crontab -e
```

Adicione:

```
0 2 * * * /caminho/para/cybersecurity-stack/vulnscan/nuclei/scan.sh \
  -t /caminho/para/cybersecurity-stack/vulnscan/nuclei/targets.txt \
  -d /caminho/para/cybersecurity-stack/vulnscan/nuclei/templates \
  -o /caminho/para/cybersecurity-stack/vulnscan/results/nuclei-results-$(date +\%Y\%m\%d).json
```

---

## 5. Adicionar novos templates Nuclei

Crie um arquivo `.yaml` em `vulnscan/nuclei/templates/`:

```yaml
id: meu-template-custom
info:
  name: Meu Template Custom
  author: seu-nome
  severity: medium
  description: Descrição do que este template detecta.
  tags: exemplo, custom

http:
  - method: GET
    path:
      - "{{BaseURL}}/caminho-sensível"
    matchers:
      - type: word
        part: body
        words:
          - "string-esperada"
```

Execute o scan apontando para este template:

```bash
./vulnscan/nuclei/scan.sh -t targets.txt -d vulnscan/nuclei/templates
```

---

## 6. Adicionar regras Wazuh personalizadas

Edite `integrityguard/wazuh/rules/local_rules.xml` e adicione regras no formato XML:

```xml
<rule id="100301" level="12" frequency="1" timeframe="300">
  <if_matched_group>syscheck</if_matched_group>
  <match>File '/etc/crontab' was modified</match>
  <description>Arquivo de tarefas agendadas alterado - possível persistência</match>
  <options>alert_by_email</options>
</rule>
```

Reinicie o Wazuh Manager após alterar regras:

```bash
docker compose restart wazuh-manager
```

---

## 7. Contatos e responsabilidades

| Função | Nome | Contato | Responsabilidade |
|--------|------|---------|------------------|
| Segurança da Informação | [SEU NOME] | [SEU EMAIL] | Resposta a incidentes, análise de alertas |
| Infraestrutura | [RESPONSÁVEL] | [CONTATO] | Manutenção de servidores, Wazuh |
| Desenvolvimento | [RESPONSÁVEL] | [CONTATO] | Correção de vulnerabilidades em código |
