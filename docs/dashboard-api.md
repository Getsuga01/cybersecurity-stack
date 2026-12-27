# Dashboard API — Trilha A (cybersecurity-stack)

Contrato dos endpoints HTTP do dashboard unificado (Next.js), que consolida resultados do scanner Nuclei e alertas do Wazuh.

Base URL (desenvolvimento local): `http://localhost:3001`

---

## Variáveis de ambiente necessárias

| Variável | Finalidade | Valor padrão no `docker-compose.yml` |
|----------|------------|--------------------------------------|
| `RESULTS_DIR` | Diretório onde os resultados JSON do Nuclei são lidos | `/app/results` (container) |
| `WAZUH_API_URL` | URL da API do Wazuh Manager para consultar alertas | `http://wazuh-manager:55000` |

[VERIFICAR]: Nenhum outro parâmetro de autenticação do próprio dashboard (ex: token de API, chave) foi localizado no código. Se o dashboard exigir autenticação em versões futuras, este documento deverá ser atualizado.

---

## 1. GET /api/results

Lista as vulnerabilidades detectadas pelo scanner Nuclei.

### Comportamento

- Lê todos os arquivos `.json` do diretório definido em `RESULTS_DIR`.
- Cada arquivo pode conter NDJSON (um objeto JSON por linha) ou um array JSON.
- Extrai os campos de cada achado e retorna ordenado: severidade crítica primeiro, depois por data decrescente.
- Linhas inválidas são ignoradas silenciosamente.
- Se o diretório não existir, retorna uma lista vazia.

### Requisição

```http
GET /api/results
```

Não há parâmetros de query documentados no código.

[VERIFICAR]: O código não define parâmetros de query (filtro por severidade, paginação, limiar de data). Confirme se esses filtros são suportados antes de confiar neles.

### Resposta (exemplo)

```json
{
  "vulns": [
    {
      "id": "common-cve-detection-http://localhost:8080-2026-12-27T10:15:02Z",
      "name": "Common CVE Detection",
      "severity": "high",
      "target": "http://localhost:8080",
      "template": "common-cve-detection",
      "matched_at": "2026-12-27T10:15:02Z",
      "description": "Detecta possíveis indicativos de vulnerabilidades conhecidas (CVEs) comuns em serviços web expostos."
    },
    {
      "id": "missing-security-headers-http://localhost:8080-2026-12-27T10:15:00Z",
      "name": "Missing Security Headers",
      "severity": "medium",
      "target": "http://localhost:8080",
      "template": "missing-security-headers",
      "matched_at": "2026-12-27T10:15:00Z",
      "description": "A aplicação não envia cabeçalhos de segurança essenciais, deixando-a exposta a ataques como XSS, clickjacking e MIME sniffing."
    }
  ],
  "count": 2
}
```

### Formato de cada item

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `id` | string | Identificador composto: `{template-id}-{host}-{timestamp}`. |
| `name` | string | Nome da verificação (`info.name`). |
| `severity` | string | Severidade normalizada: `critical`, `high`, `medium`, `low` (padrão `low`). |
| `target` | string | Alvo escaneado (`host`). |
| `template` | string | ID do template Nuclei (`template-id`). |
| `matched_at` | string | Data/hora da detecção (`timestamp`). |
| `description` | string\|null | Descrição do achado (`info.description`). |

### Erros

- O endpoint não lança exceções visíveis ao cliente: erros de leitura de diretório ou JSON inválido resultam em lista vazia (`{ vulns: [], count: 0 }`).

---

## 2. GET /api/results/stats

Retorna a contagem de vulnerabilidades agrupada por severidade.

### Comportamento

- Lê os mesmos arquivos de `RESULTS_DIR` usados por `/api/results`.
- Incrementa o contador correspondente à severidade de cada achado (`r.info?.severity`, em minúsculas).
- Severidades desconhecidas são ignoradas.
- Se o diretório não existir, retorna todos os contadores em zero.

### Requisição

```http
GET /api/results/stats
```

### Resposta (exemplo)

```json
{
  "critical": 0,
  "high": 1,
  "medium": 1,
  "low": 1
}
```

### Formato da resposta

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `critical` | integer | Quantidade de achados com severidade crítica. |
| `high` | integer | Quantidade de achados com severidade alta. |
| `medium` | integer | Quantidade de achados com severidade média. |
| `low` | integer | Quantidade de achados com severidade baixa. |

### Erros

- O endpoint não lança exceções visíveis ao cliente: falhas de leitura ou parse resultam em todos os contadores zerados.

---

## 3. GET /api/alerts

Retorna alertas do Wazuh Manager.

### Comportamento

- Se `WAZUH_API_URL` não estiver definido, retorna `{ alerts: [], count: 0 }`.
- Faz uma requisição `GET` para `${WAZUH_API_URL}/alerts` com cabeçalho `Authorization: Basic` (credenciais `admin:admin` em base64) e timeout de 5 segundos.
- Mapeia o nível da regra do Wazuh para severidade: `>= 12` = critical, `>= 10` = high, `>= 7` = medium, caso contrário `low`.
- Em caso de erro (resposta não-OK ou exceção), retorna `{ alerts: [], count: 0 }`.

### Requisição

```http
GET /api/alerts
```

Não há parâmetros de query documentados no código.

### Resposta (exemplo)

```json
{
  "alerts": [
    {
      "id": "1672145100.12345",
      "rule": "100102 - Configuracao do SSH alterada",
      "severity": "medium",
      "agent": "endpoint-01",
      "file": "/etc/ssh/sshd_config",
      "occurred_at": "2026-12-27T10:25:00Z",
      "description": "File '/etc/ssh/sshd_config' was modified"
    }
  ],
  "count": 1
}
```

### Formato de cada item

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `id` | string | ID do alerta no Wazuh. |
| `rule` | string | Regra e descrição (grupos da regra ou descrição da regra). |
| `severity` | string | Severidade derivada do nível da regra: `critical`, `high`, `medium`, `low`. |
| `agent` | string | Nome do agente Wazuh (padrão `desconhecido`). |
| `file` | string | Caminho do arquivo envolvido, se houver. |
| `occurred_at` | string | Data/hora do evento (ISO 8601). |
| `description` | string | Log completo ou descrição do alerta. |

### Erros

- `WAZUH_API_URL` não definido: lista vazia.
- Wazuh Manager indisponível ou resposta não-OK: lista vazia.
- Timeout de 5 segundos excedido: lista vazia.
- Erro de rede/JSON: lista vazia.

[VERIFICAR]: As credenciais `admin:admin` são codificadas no cabeçalho de autorização. Confirme se isso é intencional para desenvolvimento e altere para credenciais seguras antes de qualquer uso fora do laboratório.

---

## Referências rápidas

- `dashboard/app/api/results/route.ts` — implementação de `/api/results`.
- `dashboard/app/api/results/stats/route.ts` — implementação de `/api/results/stats`.
- `dashboard/app/api/alerts/route.ts` — implementação de `/api/alerts`.
- `docker-compose.yml` — valores das variáveis `RESULTS_DIR` e `WAZUH_API_URL`.
- `docs/instalacao-detalhada.md` — como subir a stack e acessar `http://localhost:3001`.
