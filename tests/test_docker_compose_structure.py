#!/usr/bin/env python3
"""Testes de estrutura do docker-compose.yml da Trilha A (cybersecurity-stack).

Valida (apenas leitura de texto, sem dependencias externas):
- Servicos esperados: wazuh-manager, wazuh-indexer, wazuh-dashboard, nuclei-scanner, dashboard
- Nao ha portas expostas em 0.0.0.0 para Wazuh Manager (apenas 127.0.0.1 ou nenhuma)
- wazuh-dashboard usa 127.0.0.1:5601
- Volumes existem: nuclei-results, wazuh-manager-queue, wazuh-manager-logs, wazuh-indexer-data
"""
import re
import sys
from pathlib import Path

try:
    import pytest  # type: ignore
except ImportError:
    pytest = None  # type: ignore

ROOT = Path(__file__).resolve().parent.parent
COMPOSE_FILE = ROOT / "docker-compose.yml"

SERVICOS_ESPERADOS = [
    "wazuh-manager",
    "wazuh-indexer",
    "wazuh-dashboard",
    "nuclei-scanner",
    "dashboard",
]

VOLUMES_ESPERADOS = [
    "nuclei-results",
    "wazuh-manager-queue",
    "wazuh-manager-logs",
    "wazuh-indexer-data",
]


def _read_compose():
    assert COMPOSE_FILE.exists(), f"{COMPOSE_FILE} nao encontrado"
    return COMPOSE_FILE.read_text(encoding="utf-8")


def test_servicos_esperados_existem():
    """Todos os servicos esperados devem estar definidos no docker-compose."""
    content = _read_compose()
    ausentes = []
    for svc in SERVICOS_ESPERADOS:
        # Procura por espacos espacos  + nome_servico:  (inicio de bloco de servico)
        if not re.search(rf'\n\s+{re.escape(svc)}:\s*$', content, re.MULTILINE):
            ausentes.append(svc)
    if ausentes:
        print(f"  Servicos ausentes: {', '.join(ausentes)}")
        assert False, f"Servicos ausentes: {', '.join(ausentes)}"


def test_wazuh_manager_sem_porta_0_0_0_0():
    """Wazuh Manager nao deve expor porta em 0.0.0.0 (apenas 127.0.0.1 ou nenhuma)."""
    content = _read_compose()

    # Encontra o bloco do wazuh-manager
    match = re.search(r'\n\s+wazuh-manager:\s*\n(.*?)(?=\n\s+\S+:|\n\s*volumes:|\n\s*networks:|\Z)', content, re.DOTALL)
    if not match:
        assert False, "Bloco wazuh-manager nao encontrado"
    bloco = match.group(1)

    # Procura por mapeamento de porta 0.0.0.0:XXX no bloco do wazuh-manager
    portas_0 = re.findall(r'0\.0\.0\.0:\d+', bloco)
    if portas_0:
        print(f"  Wazuh Manager expõe porta 0.0.0.0: {', '.join(portas_0)}")
        assert False, f"Wazuh Manager nao deve expor porta em 0.0.0.0: {', '.join(portas_0)}"


def test_wazuh_dashboard_usa_127_0_0_1_5601():
    """wazuh-dashboard deve usar 127.0.0.1:5601."""
    content = _read_compose()

    # Extrai o bloco do servico wazuh-dashboard (ate o proximo servico no mesmo nivel de indentacao)
    # Servicos no docker-compose estao com 2 espacos de indentacao
    match = re.search(
        r'\n(\s{2})wazuh-dashboard:\s*\n(.*?)(?=\n\1\S+:|\n\1\S+|\n\1volumes:|\n\1networks:|\Z)',
        content, re.DOTALL
    )
    if not match:
        # Fallback: busca simples na região após wazuh-dashboard
        idx = content.find("wazuh-dashboard:")
        if idx == -1:
            assert False, "wazuh-dashboard nao encontrado no docker-compose"
        proximo = content.find("\n  ", idx + 1)
        if proximo == -1:
            proximo = len(content)
        bloco = content[idx:proximo]
    else:
        bloco = match.group(0)

    assert re.search(r'127\.0\.0\.1:5601:5601', bloco), \
        "wazuh-dashboard nao usa 127.0.0.1:5601:5601"


def test_volumes_existem():
    """Volumes esperados devem existir na secao volumes."""
    content = _read_compose()

    # Encontra secao volumes: no final do arquivo
    match = re.search(r'\nvolumes:\s*\n(.*?)(?=\n\S|\Z)', content, re.DOTALL)
    if not match:
        assert False, "Secao volumes nao encontrada"
    bloco_volumes = match.group(1)

    ausentes = []
    for vol in VOLUMES_ESPERADOS:
        if not re.search(rf'^\s+{re.escape(vol)}:\s*$', bloco_volumes, re.MULTILINE):
            ausentes.append(vol)
    if ausentes:
        print(f"  Volumes ausentes: {', '.join(ausentes)}")
        assert False, f"Volumes ausentes: {', '.join(ausentes)}"


if __name__ == "__main__":
    if pytest is not None:
        sys.exit(pytest.main([__file__, "-v"]))
    else:
        print("pytest nao disponível. Execute: pip install pytest")
        sys.exit(1)