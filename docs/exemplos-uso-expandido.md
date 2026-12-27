# Exemplos de Uso Expandido — Trilha A (cybersecurity-stack)

Exemplos práticos de operação da stack: scan de vulnerabilidades, interpretação de relatório do Nuclei, alerta de integridade no Wazuh e consolidação de relatórios.

Todos os exemplos pressupõem que a stack já está em execução (consulte `docs/instalacao-detalhada.md`).

---

## Exemplo 1 — Scan contra aplicação local (vuln-lab em http://localhost:8080)

Este exemplo executa um scan Nuclei contra uma aplicação vulnerável rodando localmente na porta 8080 (Trilha B — `vuln-lab`).

### Pré-condição

Confirme que a aplicação alvo responde em `http://localhost:8080`:

```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:8080
```

Saída esperada: `200`.

### Criar o arquivo de alvos

Crie `vulnscan/nuclei/targets.txt` (ou edite o existente) com o alvo local:

```text
http://localhost:8080
```

[VERIFICAR]: Este exemplo pressupõe que a Trilha B (`vuln-lab`) está rodando no mesmo host ou acessível pela rede da Trilha A. Se estiver em hosts diferentes, ajuste a URL e confirme a conectividade de rede.

### Executar o scan

```bash
./vulnscan/nuclei/scan.sh -t vulnscan/nuclei/targets.txt -d vulnscan/nuclei/templates
```

Digite `sim` quando solicitado.

O resultado fica em `vulnscan/results/nuclei-results-<timestamp>.json`.

### Verificar resultado no dashboard unificado

Acesse `http://localhost:3001` ou chame a API:

```bash
curl -s http://localhost:3001/api/results | jq .
```

---

## Exemplo 2 — Interpretar o relatório JSON do Nuclei

O scanner Nuclei grava cada achado como uma linha JSON independente (NDJSON) no arquivo de resultados.

### Exemplo de saída simulada

```json
{"template-id":"missing-security-headers","info":{"name":"Missing Security Headers","severity":"medium","description":"A aplicação não envia cabeçalhos de segurança essenciais"},"host":"http://localhost:8080","matcher":"http","timestamp":"2026-12-27T10:15:00Z","extractedResults":["Server: nginx/1.18.0"]}
{"template-id":"exposed-server-version","info":{"name":"Exposed Server Version","severity":"low","description":"O servidor expõe a versão do software no cabeçalho"},"host":"http://localhost:8080","matcher":"header","timestamp":"2026-12-27T10:15:01Z","extractedResults":["nginx/1.18.0"]}
{"template-id":"common-cve-detection","info":{"name":"Common CVE Detection","severity":"high","description":"Detecta possíveis indicativos de vulnerabilidades conhecidas"},"host":"http://localhost:8080","matcher":"http","timestamp":"2026-12-27T10:15:02Z","extractedResults":["Apache/2.4.49"]}
```

### Significado dos campos

| Campo | O que é |
|-------|---------|
| `template-id` | Identificador do template Nuclei que disparou. |
| `info.name` | Nome legível da verificação. |
| `info.severity` | Severidade: `critical`, `high`, `medium`, `low`. |
| `info.description` | Descrição do achado. |
| `host` | Alvo escaneado. |
| `matcher` | Parte da resposta usada para corresponder (ex: `http`, `header`). |
| `timestamp` | Data/hora da detecção (UTC). |
| `extractedResults` | Valores extraídos da resposta (versão, cabeçalho, etc.). |

### Como ler pelo dashboard

O endpoint `GET /api/results` retorna os achados ordenados: críticos primeiro, depois por data decrescente. Consulte `docs/dashboard-api.md` para o contrato completo.

> Ação recomendada: para `missing-security-headers`, adicione `Content-Security-Policy`, `X-Frame-Options` e `X-Content-Type-Options` no servidor web. Para `exposed-server-version`, oculte a versão do servidor nos cabeçalhos de resposta.

---

## Exemplo 3 — Verificar alerta de integridade no Wazuh (modificar /etc/ssh/sshd_config)

Este exemplo demonstra a detecção de alteração de arquivo crítico via Wazuh Syscheck (IntegrityGuard).

### Regra envolvida

- Regra `100102` — nível 10 — grupo `syscheck` — match `File '/etc/ssh/sshd_config' was modified`.
- Arquivo monitorado: `/etc/ssh/sshd_config` (listado em `integrityguard/monitored-files/critical-files.txt`).

### Passos

1. Acesse o agente monitorado (endpoint com Wazuh Agent instalado e registrado no Manager).

2. Altere o arquivo de configuração do SSH:

```bash
echo "# Teste de integridade - alteracao simulada" >> /etc/ssh/sshd_config
```

3. Aguarde a execução do Syscheck (padrão: a cada algumas horas) ou force a varredura:

```bash
sudo systemctl restart wazuh-agent
```

4. No Wazuh Dashboard (`http://localhost:5601`), vá em **Alerts** e filtre pela regra `100102` ou pelo arquivo `/etc/ssh/sshd_config`.

5. Confirme o alerta com descrição similar a:

```
Configuracao do SSH alterada - verificar possiveis backdoors ou mudancas de porta/autenticacao
```

### Investigar via linha de comando (no Manager)

```bash
# Ver alertas recentes
tail -100 integrityguard/wazuh/manager/logs/alerts/alerts.log

# Verificar hash atual do arquivo (para comparar com linha de base)
sha256sum /etc/ssh/sshd_config
```

[VERIFICAR]: O Syscheck do Wazuh varia a frequência de varredura conforme `<frequency>` no `ossec.conf`. Confirme o intervalo antes de esperar o alerta imediatamente após a alteração.

---

## Exemplo 4 — Gerar relatório unificado via consolidate-reports.sh

O script `shared/scripts/consolidate-reports.sh` consolida resultados do Nuclei e alertas do Wazuh em um único arquivo de texto.

### Uso

```bash
./shared/scripts/consolidate-reports.sh \
  vulnscan/results/nuclei-results-20261227-101500.json \
  integrityguard/wazuh/manager/logs/alerts/alerts.log
```

### Exemplo de saída (console)

```
==============================================
  RELATÓRIO CONSOLIDADO DE SEGURANÇA
  Data: 2026/12/27 10:30:00
==============================================

[VULNSCAN] Resultados de vulnerabilidades (Nuclei):
-----------------------------------------------
  - [medium] Missing Security Headers — http://localhost:8080
  - [high] Common CVE Detection — http://localhost:8080
  - [low] Exposed Server Version — http://localhost:8080

[INTEGRITYGUARD] Alertas de integridade (Wazuh):
-----------------------------------------------
  - File '/etc/ssh/sshd_config' was modified (regra 100102)

==============================================
  Relatório salvo em: shared/dashboards/consolidado-20261227-103000.txt
==============================================
```

### Exemplo de conteúdo do arquivo gerado (`consolidado-<timestamp>.txt`)

```
RELATÓRIO CONSOLIDADO DE SEGURANÇA
Data: 2026/12/27 10:30:00

[VULNSCAN] Resultados de vulnerabilidades (Nuclei):
{"template-id":"missing-security-headers","info":{"name":"Missing Security Headers","severity":"medium"},"host":"http://localhost:8080",...}
{"template-id":"common-cve-detection","info":{"name":"Common CVE Detection","severity":"high"},"host":"http://localhost:8080",...}

[INTEGRITYGUARD] Alertas de integridade (Wazuh):
2026-12-27 10:25:00.123456 ... rule 100102 level 10 ... File '/etc/ssh/sshd_config' was modified
```

O relatório fica em `shared/dashboards/consolidado-<timestamp>.txt`.

[VERIFICAR]: O caminho do log de alertas do Wazuh (`integrityguard/wazuh/manager/logs/alerts/alerts.log`) depende de onde os volumes Docker são montados no host. Ajuste o caminho segundo a sua instalação.

---

## Saída de exemplo — Dashboard unificado (representação ASCII)

Abaixo, uma representação simplificada do que o dashboard unificado exibe em `http://localhost:3001`:

```
+---------------------------------------------------------------+
|                   CYBERSECURITY DASHBOARD                     |
|                     http://localhost:3001                     |
+---------------------------------------------------------------+

[ VULNERABILIDADES POR SEVERIDADE ]
  Critical:   0    ░░░░░░░░░░░░░░░░░░░░
  High:       1    ████░░░░░░░░░░░░░░░░
  Medium:     1    ██░░░░░░░░░░░░░░░░░░
  Low:        1    █░░░░░░░░░░░░░░░░░░░
  Total:      3

[ TABELA DE ACHADOS (Nuclei) ]
  #  Severidade  Nome                            Alvo                  Template
  1  High        Common CVE Detection            http://localhost:8080  common-cve-detection
  2  Medium      Missing Security Headers        http://localhost:8080  missing-security-headers
  3  Low         Exposed Server Version          http://localhost:8080  exposed-server-version

[ ALERTAS WAZUH (Últimos) ]
  #  Regra  Nível  Descrição                                         Agente
  1  100102  10     sshd_config alterado                              endpoint-01

+---------------------------------------------------------------+
```

[VERIFICAR]: O layout exato do dashboard depende da implementação do Next.js em `dashboard/`. Esta representação é ilustrativa e não uma captura de tela real da interface.

---

## Referências rápidas

- `docs/instalacao-detalhada.md` — como subir a stack do zero.
- `docs/dashboard-api.md` — contrato da API do dashboard unificado.
- `vulnscan/nuclei/scan.sh` — uso do scanner Nuclei.
- `shared/scripts/consolidate-reports.sh` — consolidação de relatórios.
- `integrityguard/wazuh/rules/local_rules.xml` — regras de integridade locais (100101-100104).
