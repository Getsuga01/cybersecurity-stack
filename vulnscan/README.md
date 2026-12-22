# VulnScan — Scanner de Vulnerabilidades (Nuclei)

Projeto baseado no [Nuclei](https://github.com/projectdiscovery/nuclei) para
varredura automatizada de vulnerabilidades em aplicações, redes, APIs e nuvem.

## O que faz

- Executa scans com templates YAML (comunidade e customizados)
- Detecta cabeçalhos de segurança ausentes, versões expostas, CVEs conhecidas e más configurações
- Gera relatórios em JSON para integração com dashboards e pipelines CI/CD

## Estrutura

```
vulnscan/
├── nuclei/
│   ├── Dockerfile          # Imagem baseada em projectdiscovery/nuclei
│   ├── scan.sh             # Script de execução do scanner
│   ├── targets.txt         # Lista de alvos (um por linha)
│   ├── templates/          # Templates YAML customizados
│   └── results/            # Relatórios gerados (gitignored)
└── README.md
```

## Como usar

### Localmente

```bash
# Instale o Nuclei: https://github.com/projectdiscovery/nuclei#installation

# Execute um scan
./nuclei/scan.sh -t nuclei/targets.txt -d nuclei/templates
```

### Via Docker

```bash
# Build da imagem
docker build -t nuclei-scanner ./vulnscan/nuclei

# Execute o scan
docker run --rm \
  -v $(pwd)/vulnscan/nuclei/templates:/opt/nuclei/templates:ro \
  -v $(pwd)/vulnscan/nuclei/targets.txt:/opt/nuclei/targets.txt:ro \
  -v $(pwd)/vulnscan/results:/opt/nuclei/results \
  nuclei-scanner:test \
  -tl /opt/nuclei/templates -l /opt/nuclei/targets.txt -json -o /opt/nuclei/results/saida.json
```

## Templates incluídos

| Template | Descrição |
|----------|-----------|
| `missing-security-headers` | Detecta ausência de CSP, X-Frame-Options e X-Content-Type-Options |
| `exposed-server-version` | Detecta versão do servidor exposta no cabeçalho `Server` |

## Critérios de severidade

- **Critical**: Execução remota de código (RCE), injeção SQL, etc.
- **High**: Autenticação quebrada, exposição de dados sensíveis
- **Medium**: Cabeçalhos ausentes, versões expostas, más configurações
- **Low**: Informações úteis para atacantes (banner grabbing, etc.)

## Segurança

Não execute scans contra alvos que você não possui ou não tem autorização explícita para testar.
