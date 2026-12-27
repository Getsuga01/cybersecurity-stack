# Arquitetura — Cybersecurity Stack

Visão geral dos dois projetos e como se complementam.

## Diagrama de Arquitetura

```mermaid
flowchart LR
    subgraph Target["Alvos a serem monitorados"]
        Web["Web Apps / APIs"]
        Net["Rede / Dispositivos"]
        Sys["Servidores / Endpoints"]
        Cloud["Cloud / Containers"]
    end

    subgraph VulnScan["Nuclei - Vulnerability Scanner"]
        Templates["Templates YAML (comunidade/custom)"]
        Engine["Nuclei Engine (Go)"]
        Results["Resultados JSON/HTML"]
    end

    subgraph IntegrityGuard["Wazuh - File Integrity + SIEM"]
        Agent["Wazuh Agent"]
        Syscheck["Módulo Syscheck (checksums)"]
        Manager["Wazuh Manager / SIEM"]
        WazuhDash["Wazuh Dashboard / Kibana"]
        Alerts["Alertas de integridade"]
    end

    subgraph CyberDashboard["Dashboard Unificado (Next.js)"]
        WebUI["Interface Web"]
        ConsumeVuln["Consome relatórios JSON do Nuclei"]
        ConsumeWazuh["Consome alertas do Wazuh"]
        Export["Exporta PDF/CSV"]
    end

    Target -->|HTTP / rede| VulnScan
    Target -->|Agente instalado| IntegrityGuard
    VulnScan -->|Relatórios JSON| CyberDashboard
    IntegrityGuard -->|Alertas| CyberDashboard
    VulnScan -.->|Correlacionar| IntegrityGuard
```

## Componentes

| Componente | Responsabilidade |
|------------|-----------------|
| **Nuclei** | Varredura de vulnerabilidades via templates YAML (DAST/CVE) |
| **Wazuh Manager** | Centraliza alertas, regras de correlação e dashboard |
| **Wazuh Agent** | Instalado em endpoints; monitora arquivos via Syscheck |
| **Syscheck** | Módulo do Wazuh que calcula hashes e detecta alterações |
| **Dashboard Unificado (Next.js)** | Consome relatórios JSON do Nuclei e alertas do Wazuh; exibe cards por severidade, gráficos de tendência e exporta PDF/CSV |
| **Consolidate Reports** | Script shell que unifica saídas do Nuclei e Wazuh |

## Fluxo de Dados

1. **VulnScan**: Nuclei executa scan contra alvos definidos → gera JSON com vulnerabilidades encontradas → salvo em `vulnscan/results/`
2. **IntegrityGuard**: Wazuh Agent monitora arquivos locais → envia eventos ao Manager → regras customizadas avaliam severidade → alerta disparado se integridade violada
3. **Dashboard Unificado**: Next.js consome os JSONs do `vulnscan/results/` e os alertas do Wazuh Manager → exibe cards por severidade, gráficos de tendência e exporta relatórios PDF/CSV
4. **Consolidação**: Script `consolidate-reports.sh` lê ambos os fontes e gera relatório unificado em `shared/dashboards/`

## Segurança

- Credenciais nunca versionadas (use `.env`)
- Comunicação Agente → Manager via UDP 1515 (ajustável para TLS)
- Acesso ao Wazuh Dashboard apenas via rede interna/VPN
