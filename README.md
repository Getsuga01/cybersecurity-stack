# Cybersecurity Stack — Nuclei + Wazuh

Plataforma open source para detecção de vulnerabilidades e monitoramento de integridade de arquivos, composta por dois projetos independentes que compartilham automação e documentação.

| Projeto | Ferramenta Base | Propósito |
|---------|----------------|-----------|
| **VulnScan** | [Nuclei](https://github.com/projectdiscovery/nuclei) | Scanner de vulnerabilidades (DAST/CVE) em aplicações, redes, APIs e nuvem |
| **IntegrityGuard** | [Wazuh](https://github.com/wazuh/wazuh) | File Integrity Monitoring (FIM) e detecção de alterações não autorizadas em arquivos críticos |

## Estrutura

```
cybersecurity-stack/
├── vulnscan/              # Scanner de vulnerabilidades (Nuclei)
├── integrityguard/        # Monitoramento de integridade (Wazuh Syscheck)
├── shared/                # Scripts e dashboards compartilhados
├── docs/                  # Arquitetura, runbooks e instalação
├── docker-compose.yml     # Orquestração local
├── .github/workflows/ci.yml  # Pipeline de CI
└── .gitignore
```

## Pré-requisitos

- Docker e Docker Compose
- Git
- (Opcional) Nuclei instalado localmente para scans manuais

## Início Rápido

```bash
# Clone o repositório
git clone https://github.com/Getsuga01/cybersecurity-stack.git
cd cybersecurity-stack

# Suba a infraestrutura base
docker compose up -d

# Execute um scan de vulnerabilidades (exemplo)
cd vulnscan/nuclei
./scan.sh -t targets.txt -t templates/

# Acompanhe alertas de integridade via Wazuh Manager
```

## Documentação

- [Arquitetura](docs/arquitetura.md)
- [Instalação](docs/instalacao.md)
- [Runbook de Incidentes](docs/runbook-incidente.md)

## Licença

MIT License
