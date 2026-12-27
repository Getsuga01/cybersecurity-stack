# ADR-002: Escolha do Wazuh para FIM e SIEM

**Status:** Accepted  
**Data:** 27/12/2026  
**Autor:** Arquitetura do Portfólio

## Contexto

O `cybersecurity-stack` precisa de monitoramento de integridade de arquivos (FIM) e detecção de alterações não autorizadas em servidores e endpoints. Alternativas consideradas:

- **OSSEC puro**: FIM maduro, mas dashboard limitado e integração manual.
- **Elastic Stack + Filebeat**: poderoso, mas mais complexo de configurar para FIM dedicado.
- **Wazuh**: fork do OSSEC com SIEM integrado, dashboard (Kibana-like), agente leve, regras customizáveis e integração nativa com indexer.

## Decisão

Adotar o **Wazuh** (Manager + Agent + Indexer + Dashboard) para File Integrity Monitoring (via módulo Syscheck) e como base SIEM da Trilha A.

## Consequências

**Positivas:**
- Agente leve instalável em Linux/Windows.
- Syscheck calcula hashes (SHA-256) e detecta criações, modificações e exclusões.
- Regras customizadas em XML para alertas de severidade (ex: /etc/passwd, sshd_config, binários de sistema).
- Dashboard integrado para visualização de alertas.

**Negativas:**
- Consumo de memória mais elevado (Indexer + Dashboard).
- Comunicação Agente → Manager por padrão UDP 1515 (ajustável para TLS).
