#!/usr/bin/env python3
"""Testes de estrutura do dashboard Next.js da Trilha A (cybersecurity-stack).

Valida:
- Existencia de: package.json, next.config.js, app/page.tsx, app/layout.tsx,
  app/globals.css, app/api/results/route.ts, app/api/results/stats/route.ts,
  app/api/alerts/route.ts
- package.json tem dependencias: next, react, react-dom
- next.config.js tem output: standalone
- tsconfig.json existe
"""
import json
import re
import sys
from pathlib import Path

try:
    import pytest  # type: ignore
except ImportError:
    pytest = None  # type: ignore

ROOT = Path(__file__).resolve().parent.parent
DASHBOARD_DIR = ROOT / "dashboard"

ARQUIVOS_ESPERADOS = [
    "package.json",
    "next.config.js",
    "app/page.tsx",
    "app/layout.tsx",
    "app/globals.css",
    "app/api/results/route.ts",
    "app/api/results/stats/route.ts",
    "app/api/alerts/route.ts",
]


def test_arquivos_dashboard_existem():
    """Todos os arquivos do dashboard Next.js devem existir."""
    ausentes = []
    for rel in ARQUIVOS_ESPERADOS:
        if not (DASHBOARD_DIR / rel).exists():
            ausentes.append(rel)
    if ausentes:
        print(f"  FALTANDO: {', '.join(ausentes)}")
        assert False, f"{len(ausentes)} arquivo(s) do dashboard ausente(s)"


def test_package_json_tem_dependencias():
    """package.json deve ter dependencias: next, react, react-dom."""
    pkg_path = DASHBOARD_DIR / "package.json"
    assert pkg_path.exists(), "package.json nao encontrado"

    data = json.loads(pkg_path.read_text(encoding="utf-8"))
    deps = data.get("dependencies", {})
    obrigatorias = {"next", "react", "react-dom"}
    faltando = obrigatorias - set(deps.keys())
    if faltando:
        print(f"  Dependencias faltando em package.json: {', '.join(sorted(faltando))}")
        assert False, f"Dependencias obrigatorias ausentes: {', '.join(sorted(faltando))}"


def test_next_config_tem_output_standalone():
    """next.config.js deve ter output: standalone."""
    config_path = DASHBOARD_DIR / "next.config.js"
    assert config_path.exists(), "next.config.js nao encontrado"

    content = config_path.read_text(encoding="utf-8")
    assert re.search(r"output:\s*['\"]standalone['\"]", content), \
        "next.config.js nao contem output: 'standalone'"


def test_tsconfig_json_existe():
    """tsconfig.json deve existir na raiz do dashboard."""
    tsconfig_path = DASHBOARD_DIR / "tsconfig.json"
    assert tsconfig_path.exists(), "tsconfig.json nao encontrado"


if __name__ == "__main__":
    if pytest is not None:
        sys.exit(pytest.main([__file__, "-v"]))
    else:
        print("pytest nao disponível. Execute: pip install pytest")
        sys.exit(1)