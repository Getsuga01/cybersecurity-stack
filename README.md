# Cybersecurity Stack — Nuclei + Wazuh

Plataforma open source para detecção de vulnerabilidades e monitoramento de integridade de arquivos, composta por projetos independentes que compartilham automação, documentação e orquestração local via Docker. Destinado a portfólio e estudo de cibersegurança ofensiva e defensiva.

## Projetos

| Projeto | Ferramenta Base | Propósito |
|---------|----------------|-----------|
| **VulnScan** | [Nuclei](https://github.com/projectdiscovery/nuclei) | Scanner de vulnerabilidades (DAST/CVE) contra aplicações, redes, APIs e nuvem, com templates customizados e relatórios JSON/HTML |
| **IntegrityGuard** | [Wazuh](https://github.com/wazuh/wazuh) | File Integrity Monitoring (FIM) e detecção de alterações não autorizadas em arquivos críticos via agente Wazuh + Syscheck |
| **Dashboard** | Next.js / HTML estático | Visualização unificada de relatórios do VulnScan e alertas de integridade do IntegrityGuard |

## Estrutura de Pastas

```
cybersecurity-stack/
├── vulnscan/              # Scanner de vulnerabilidades (Nuclei) — templates, targets, resultados
├── integrityguard/        # Monitoramento de integridade (Wazuh Syscheck) — regras, agente, manager
├── shared/                # Scripts e dashboards compartilhados (consolidação de relatórios)
├── docs/                  # Arquitetura, instalação e runbook de incidentes
├── docker-compose.yml     # Orquestração local dos serviços
├── Makefile               # Comandos de build, teste, lint e CI
├── .github/workflows/     # Pipelines de CI (GitHub Actions)
├── .gitignore             # Ignorados de build, resultados e segredos
└── README.md              # Este arquivo
```

## Pré-requisitos

- Docker e Docker Compose
- Git
- Terminal (Linux, macOS ou WSL2 no Windows)
- (Opcional) Nuclei instalado localmente para execução manual de scans

## Início Rápido

```bash
# Clone o repositório
git clone https://github.com/Getsuga01/cybersecurity-stack.git
cd cybersecurity-stack

# Suba a infraestrutura base (Wazuh Manager + Indexer + Dashboard)
docker compose up -d

# Execute um scan de vulnerabilidades contra os alvos definidos
cd vulnscan/nuclei
./scan.sh -t targets.txt -d templates/

# Acompanhe os alertas de integridade no Wazuh Dashboard
# http://localhost:5601 (usuário: admin | senha: admin — altere após o primeiro acesso)
```

## Documentação

- [Arquitetura](docs/arquitetura.md) — diagrama de arquitetura, componentes e fluxo de dados
- [Instalação](docs/instalacao.md) — passo a passo do zero, agente Wazuh, execução do Nuclei
- [Runbook de Incidentes](docs/runbook-incidente.md) — resposta a alertas de vulnerabilidade e integridade, matriz de severidade e SLA

## Segurança

- Nunca commite senhas, chaves ou tokens; use variáveis de ambiente em `.env` (arquivo ignorado pelo Git).
- Os scans do Nuclei devem ser executados **apenas contra alvos autorizados**. O uso indevido é de total responsabilidade do operador.
- Acesso ao Wazuh Dashboard restrito à rede interna ou VPN.
- Comunicação Agente → Manager via UDP 1515 (ajustável para TLS).

## Licença

Este projeto está sob a licença **MIT License**.
