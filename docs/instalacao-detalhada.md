# Instalação Detalhada — Trilha A (cybersecurity-stack)

Guia passo a passo para subir a stack do zero: Wazuh Manager, Wazuh Indexer, Wazuh Dashboard, scanner Nuclei e dashboard unificado Next.js.

## O que este guia cobre

- Pré-requisitos e clone do repositório.
- Criação do arquivo `.env` com as variáveis da stack.
- Subida dos containers com Docker Compose.
- Verificação de saúde dos containers (status e healthcheck).
- Primeiro scan de vulnerabilidades com Nuclei.
- Acesso ao dashboard unificado (porta 3001) e ao Wazuh Dashboard (porta 5601).
- Troubleshooting dos problemas mais comuns.

## O que este guia NÃO cobre

- Instalação do Wazuh Agent em endpoints externos (consulte `integrityguard/README.md`).
- Configuração de produção com TLS, backup de dados ou alta disponibilidade.
- Integração com TheHive ou Cortex (pertence à Trilha C — `soc-lab`).

[VERIFICAR]: O arquivo `.env.example` não foi localizado no repositório. Este guia lista as variáveis esperadas com base no `docker-compose.yml`; confirme os nomes exatos antes de copiar.

---

## 1. Pré-requisitos

Instale as seguintes ferramentas antes de começar:

| Ferramenta | Versão mínima | Finalidade |
|------------|---------------|------------|
| Docker | 24.x | Executa containers da stack |
| Docker Compose | v2 (plugin) | Orquestra Wazuh, Nuclei e dashboard |
| Git | 2.x | Clona o repositório |
| WSL2 | Windows 10/11 | Obrigatório se usar Windows |

### Verificar instalação

Abra o terminal e rode:

```bash
docker --version
docker compose version
git --version
```

Se usar Windows, confirme que o WSL2 está ativo:

```powershell
wsl --status
```

Saída esperada: distribuição padrão listada e `Estado: Em execução`.

> Condição: se qualquer comando acima retornar "não encontrado" ou "comando não reconhecido", instale a ferramenta correspondente antes de continuar.

---

## 2. Clonar o repositório

```bash
git clone https://github.com/Getsuga01/cybersecurity-stack.git
cd cybersecurity-stack
```

[VERIFICAR]: Confirme a URL do repositório remoto; este guia usa o valor presente nos docs existentes da trilha.

---

## 3. Criar o arquivo `.env`

A stack lê variáveis do arquivo `.env` (referenciado via `env_file` nos serviços `wazuh-indexer` e `wazuh-dashboard` do `docker-compose.yml`).

Crie o arquivo na raiz da trilha:

```bash
cp .env.example .env
```

Se `.env.example` não existir, crie `.env` manualmente com as variáveis abaixo:

| Variável | Exemplo | Obrigatório | Observação |
|----------|---------|-------------|------------|
| `WAZUH_API_USERNAME` | `admin` | Não | Usuário da API do Wazuh |
| `WAZUH_API_PASSWORD` | `SenhaForte123!` | Sim | Senha da API do Wazuh Manager |
| `OPENSEARCH_INITIAL_ADMIN_PASSWORD` | `Admin123!` | Sim | Senha inicial do Wazuh Indexer (OpenSearch) |

Exemplo de conteúdo do `.env`:

```bash
WAZUH_API_USERNAME=admin
WAZUH_API_PASSWORD=SenhaForte123!
OPENSEARCH_INITIAL_ADMIN_PASSWORD=Admin123!
```

**Segurança:** nunca commite o arquivo `.env`. Ele contém segredos e não deve subir para o Git.

[VERIFICAR]: O `docker-compose.yml` define `WAZUH_API_URL=https://wazuh-manager:55000` para o dashboard Wazuh e `http://wazuh-manager:55000` para o dashboard unificado. Confirme se o esquema `http` vs `https` está correto para o seu ambiente.

---

## 4. Subir a stack

Execute na raiz da trilha:

```bash
docker compose up -d
```

Isso inicia, em ordem de dependência declarada no `docker-compose.yml`:

1. `wazuh-manager` — central de alertas e integridade (API na porta 55000, apenas localhost).
2. `wazuh-indexer` — armazenamento/indexação (porta 9200).
3. `wazuh-dashboard` — interface do SIEM Wazuh (porta 5601, apenas localhost).
4. `nuclei-scanner` — scanner de vulnerabilidades (execução sob demanda, `restart: no`).
5. `dashboard` — dashboard unificado Next.js (porta 3001).

### 4.1 Verificar se os containers estão saudáveis

Liste os containers:

```bash
docker compose ps
```

Saída esperada (exemplo):

```
NAME                     STATUS                    PORTS
wazuh-manager            Up (healthy)              127.0.0.1:55000->55000/tcp
wazuh-indexer            Up (healthy)              9200/tcp
wazuh-dashboard          Up (healthy)              127.0.0.1:5601->5601/tcp
nuclei-scanner           Created                   -
dashboard                Up (healthy)              0.0.0.0:3001->3001/tcp
```

O campo `STATUS` deve mostrar `Up (healthy)` para `wazuh-manager`, `wazuh-indexer`, `wazuh-dashboard` e `dashboard`. O `nuclei-scanner` tem `restart: no` e não fica em execução contínua; ele roda quando acionado (seção 5).

Verifique os healthchecks individualmente:

```bash
docker compose logs wazuh-manager
docker compose logs wazuh-indexer
docker compose logs wazuh-dashboard
docker compose logs dashboard
```

Se algum container estiver em `Restarting` ou `Exited`, leia os logs para identificar a causa (seção 8).

---

## 5. Executar o primeiro scan Nuclei

O scanner Nuclei roda dentro do container `nuclei-scanner`. Use o script `scan.sh`:

```bash
./vulnscan/nuclei/scan.sh -t vulnscan/nuclei/targets.txt -d vulnscan/nuclei/templates
```

O script exibe um aviso legal e solicita confirmação (`sim`/`nao`). Digite `sim` para prosseguir.

O resultado é salvo em:

```
vulnscan/results/nuclei-results-<timestamp>.json
```

Cada linha do arquivo é um objeto JSON do Nuclei (formato NDJSON) com campos como `template-id`, `info.name`, `info.severity`, `host` e `timestamp`.

### Executar via Docker (alternativa)

```bash
docker compose run --rm nuclei-scanner \
  nuclei -l /opt/nuclei/targets.txt -t /opt/nuclei/templates -json \
  -o /opt/nuclei/results/resultado.json
```

[VERIFICAR]: O `targets.txt` contém apenas placeholders comentados. Substitua por alvos que você possui ou tem autorização explícita para testar antes de executar scans reais. Scans não autorizados são ilegais em muitas jurisdições.

---

## 6. Acessar o dashboard unificado

O dashboard unificado (Next.js) consolida resultados do Nuclei e alertas do Wazuh.

URL: `http://localhost:3001`

Endpoints da API:
- `GET /api/results` — lista vulnerabilidades.
- `GET /api/results/stats` — contagem por severidade.
- `GET /api/alerts` — alertas do Wazuh.

Consulte `docs/dashboard-api.md` para o contrato completo de cada endpoint.

---

## 7. Acessar o Wazuh Dashboard

URL: `http://localhost:5601`

**Acesso restrito:** a porta 5601 é publicada apenas em `127.0.0.1` (somente localhost). Não exporte essa porta para redes externas. Use VPN ou rede interna se precisar acessar de outra máquina.

Usuário padrão: `admin` | Senha padrão: `admin` (altere após o primeiro acesso).

No Wazuh Dashboard você pode:
- Visualizar alertas do Syscheck e do Wazuh Manager.
- Gerenciar agentes Wazuh.
- Regras locais: `100101` a `100104` (integridade de arquivos) e `100201` a `100204` (SSH).

---

## 8. Troubleshooting comum

| Problema | Possível causa | Solução |
|----------|----------------|---------|
| Porta já em uso | Outro serviço ocupa 3001, 5601 ou 9200 | Libere a porta ou altere o mapeamento (`ports:`) no `docker-compose.yml` |
| Container não sobe (`Restarting`) | Variável de ambiente ausente ou imagem não baixada | Confirme que `.env` existe; rode `docker compose logs <serviço>` |
| `wazuh-indexer` não fica saudável | Memória insuficiente para o heap JVM | Confirme ao menos 4 GB de RAM livres; ajuste `ES_JAVA_OPTS` se necessário |
| Resultados do Nuclei não aparecem | `nuclei-results` vazio ou scan não executado | Execute `scan.sh` e verifique `vulnscan/results/` |
| Dashboard unificado sem dados | `RESULTS_DIR` aponta para pasta inexistente | Confirme a variável `RESULTS_DIR` no `.env` ou no `docker-compose.yml` |
| Wazuh Dashboard não carrega alertas | `WAZUH_API_URL` incorreto ou Wazuh Manager não saudável | Confirme `WAZUH_API_URL` e `docker compose ps wazuh-manager` |
| Conflito de portas com a Trilha C (soc-lab) | Ambas usam 9200 e 5601 | Não suba os dois `docker-compose.yml` simultaneamente; ajuste as portas do host de uma das trilhas |

### Comandos úteis de diagnóstico

```bash
# Ver status de todos os containers
docker compose ps

# Ver logs de um serviço específico
docker compose logs -f dashboard

# Verificar saúde de um container
docker inspect --format='{{.State.Health.Status}}' wazuh-manager

# Parar e remover tudo (incluindo volumes)
docker compose down -v

# Rebuildar imagens após alteração
docker compose build
```

---

## Referências rápidas

- `docker-compose.yml` — definição de serviços, portas, volumes e healthchecks.
- `vulnscan/nuclei/scan.sh` — uso do scanner Nuclei.
- `shared/scripts/consolidate-reports.sh` — consolidação de relatórios.
- `docs/dashboard-api.md` — contrato da API do dashboard unificado.
- `docs/exemplos-uso-expandido.md` — exemplos práticos de scans e relatórios.

[VERIFICAR]: Valide os comandos e portas no seu ambiente antes de usar em produção; este guia reflete o estado atual do código da trilha e pode conter pressuposições sobre variáveis de ambiente não localizadas no repositório.
