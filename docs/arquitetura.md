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
        Dashboard["Kibana / Dashboard"]
        Alerts["Alertas de integridade"]
    end

    Target -->|HTTP / rede| VulnScan
    Target -->|Agente instalado| IntegrityGuard
    VulnScan -->|Relatórios| Dashboard
    IntegrityGuard -->|Alertas| Dashboard
    VulnScan -.->|Correlacionar| IntegrityGuard
```

## Componentes

| Componente | Responsabilidade |
|------------|-----------------|
| **Nuclei** | Varredura de vulnerabilidades via templates YAML (DAST/CVE) |
| **Wazuh Manager** | Centraliza alertas, regras de correlação e dashboard |
| **Wazuh Agent** | Instalado em endpoints; monitora arquivos via Syscheck |
| **Syscheck** | Módulo do Wazuh que calcula hashes e detecta alterações |
| **Consolidate Reports** | Script shell que unifica saídas do Nuclei e Wazuh |

## Fluxo de Dados

1. **VulnScan**: Nuclei executa scan contra alvos definidos → gera JSON com vulnerabilidades encontradas → salvo em `vulnscan/results/`
2. **IntegrityGuard**: Wazuh Agent monitora arquivos locais → envia eventos ao Manager → regras customizadas avaliam severidade → alerta disparado se integridade violada
3. **Consolidação**: Script `consolidate-reports.sh` lê ambos os fontes e gera relatório unificado em `shared/dashboards/`

## Segurança

- Credenciais nunca versionadas (use `.env`)
- Comunicação Agente → Manager via UDP 1515 (ajustável para TLS)
- Acesso ao Wazuh Dashboard apenas via rede interna/VPN
