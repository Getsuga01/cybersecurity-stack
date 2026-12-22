# Runbook de Incidentes — Cybersecurity Stack

O que fazer quando um alerta é disparado.

---

## 1. Alerta de Vulnerabilidade (Nuclei)

### Sinais
- Novo arquivo JSON em `vulnscan/results/`
- Alerta via webhook/email (se configurado)
- Severidade alta ou crítica no relatório

### Passos de resposta

| Passo | Ação |
|-------|------|
| 1 | Abra o JSON gerado e identifique o `info.id`, `info.severity` e `host` afetado |
| 2 | Verifique se o alvo está em produção ou homologação |
| 3 | Para CVEs críticos/altos: abra chamado de correção com a equipe responsável |
| 4 | Para misconfigurações (ex: cabeçalhos ausentes): abra pull request com correção na infraestrutura |
| 5 | Re-execute o scan após a correção para validar fechamento |

### Exemplo de comando para revalidar
```bash
./vulnscan/nuclei/scan.sh -t vulnscan/nuclei/targets.txt -d vulnscan/nuclei/templates
```

---

## 2. Alerta de Integridade (Wazuh Syscheck)

### Sinais
- Alerta no Wazuh Dashboard com regra 100101 a 100104
- Email de alerta (se configurado)
- Log em `integrityguard/wazuh/manager/logs/alerts/alerts.log`

### Passos de resposta

| Passo | Ação |
|-------|------|
| 1 | Identifique qual arquivo foi alterado (`File '/etc/passwd' was modified`) |
| 2 | Compare o hash atual com o hash de referência (Wazuh armazena ambos) |
| 3 | Se a alteração foi autorizada (ex: deploy, atualização de pacote): registre a mudança e atualize a linha de base no Wazuh |
| 4. Se NÃO foi autorizada: isole o servidor, investigue logs de acesso e restaure o arquivo de backup confiável |
| 5 | Verifique se há outros arquivos alterados no mesmo período (pivot de ataque) |

### Exemplo de investigação
```bash
# Ver alertas recentes do Wazuh
tail -100 integrityguard/wazuh/manager/logs/alerts/alerts.log

# Verificar hash de um arquivo crítico
sha256sum /etc/passwd

# Comparar com backup conhecido
sha256sum /caminho/do/backup/passwd
```

---

## 3. Matriz de Severidade e SLA

| Severidade | Exemplo | SLA de resposta | SLA de correção |
|------------|---------|-----------------|-----------------|
| Crítica (13-15) | Binário do sistema alterado, RCE detectado | 1 hora | 24 horas |
| Alta (10-12) | /etc/passwd alterado, CVE crítica | 4 horas | 72 horas |
| Média (7-9) | sshd_config alterado, cabeçalhos ausentes | 24 horas | 1 semana |
| Baixa (4-6) | Novo arquivo em /etc/, versão exposta | 48 horas | 2 semanas |

---

## 4. Contatos de Emergência

| Função | Nome | Contato |
|--------|------|---------|
| Segurança da Informação | [SEU NOME] | [SEU EMAIL] |
| Infraestrutura | [RESPONSÁVEL] | [CONTATO] |
| Desenvolvimento | [RESPONSÁVEL] | [CONTATO] |
