# ADR-004: Dashboard unificado Next.js vs. dashboards separados

**Status:** Accepted  
**Data:** 27/12/2026  
**Autor:** Arquitetura do Portfólio

## Contexto

O `cybersecurity-stack` produz dados de duas fontes: relatórios JSON do Nuclei (VulnScan) e alertas do Wazuh (IntegrityGuard). O usuário precisa de uma visão unificada para portfólio.

Alternativas consideradas:

- **Dashboards separados**: Wazuh Dashboard para alertas, relatório JSON bruto para Nuclei. Difícil de correlacionar.
- **Dashboard unificado (Next.js)**: consome ambas as fontes, exibe cards por severidade, gráficos de tendência e exporta PDF/CSV.

## Decisão

Adotar um **Dashboard unificado Next.js** na porta 3001 que consome relatórios JSON do Nuclei e alertas do Wazuh Manager.

## Consequências

**Positivas:**
- Visão única de vulnerabilidades + alterações de integridade.
- Facilita apresentação em portfólio (uma tela para mostrar ao recrutador).
- Exportação PDF/CSV para relatórios executivos.

**Negativas:**
- Mais um componente para manter (Next.js + Docker).
- Depende de APIs do Wazuh e de leitura de arquivos JSON do Nuclei.
