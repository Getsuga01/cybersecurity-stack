# Mapa de Portas — Cybersecurity Stack (Trilha A)

Este documento lista as portas usadas pelo `cybersecurity-stack` e deve ser
consultado antes de subir as trilhas `vuln-lab` (B) e `soc-lab` (C) para evitar
conflitos de porta.

## Portas da Trilha A — cybersecurity-stack

| Serviço | Porta | Protocolo | Descrição |
|---------|-------|-----------|-----------|
| Wazuh Manager (Syslog) | 1514 | UDP | Recebe syslog de agentes |
| Wazuh Manager (Agent) | 1515 | UDP | Comunicação Agente → Manager |
| Wazuh Manager API | 55000 | TCP | API REST do Wazuh Manager |
| Wazuh Indexer | 9200 | TCP | OpenSearch interno do Wazuh |
| Wazuh Dashboard | 5601 | TCP | Interface web do Wazuh |
| Nuclei Scanner | — | — | CLI sem porta fixa (execução sob demanda) |
| Dashboard Unificado (Next.js) | 3001 | TCP | Interface web unificada VulnScan + Wazuh |

## Portas da Trilha B — vuln-lab (reservadas)

| Serviço | Porta | Protocolo | Descrição |
|---------|-------|-----------|-----------|
| Vulnerable App (OWASP Top 10) | 8080 | TCP | App web intencionalmente vulnerável |
| Scanner API | 8000 | TCP | API do scanner custom de vulnerabilidades |
| Dashboard de Achados (Next.js) | 3000 | TCP | Interface web de triagem de achados |

## Portas da Trilha C — soc-lab (reservadas)

| Serviço | Porta | Protocolo | Descrição |
|---------|-------|-----------|-----------|
| Wazuh Manager | 1514/1515 | UDP/TCP | Manager do SOC |
| Wazuh Agent/API | 55000 | TCP | API do Wazuh |
| Elasticsearch | 9200 | TCP | Armazenamento de eventos |
| Kibana | 5601 | TCP | Visualização de logs SOC |
| TheHive | 9000 | TCP | Gestão de casos de incidente |
| Cortex | 9001 | TCP | Analisador de observáveis |

## Regras de não-conflito

- Nenhuma porta se repete entre as três trilhas.
- O `dashboard` da Trilha A usa 3001 (não 3000, que é reservado ao vuln-lab).
- O Wazuh Dashboard usa 5601 na Trilha A e C; não subir ambos simultaneamente sem ajuste de porta.
