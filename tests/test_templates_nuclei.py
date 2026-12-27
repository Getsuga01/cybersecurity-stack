#!/usr/bin/env python3
"""Testes para templates Nuclei da Trilha A (cybersecurity-stack).

Valida:
- Carrega todos os 12 templates YAML de vulnscan/nuclei/templates/
- Cada template tem: id, info.name, info.severity, http section com matchers
- Severity esta em: critical, high, medium, low
- Nao ha condition: and com negative: true (bug corrigido)
- Regex usam aspas simples (nao duplas, para evitar escape invalido em YAML)
- Retorna resumo: total, validos, com erro
"""
import re
import sys
from pathlib import Path

try:
    import pytest  # type: ignore
except ImportError:
    pytest = None  # type: ignore

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ROOT / "vulnscan" / "nuclei" / "templates"

VALID_SEVERITIES = {"critical", "high", "medium", "low"}


def _list_templates():
    if not TEMPLATES_DIR.exists():
        return []
    return sorted(TEMPLATES_DIR.glob("*.yaml"))


def _parse_simple_yaml(text):
    """Parser minimo de YAML para templates Nuclei.

    Retorna dicionario com chaves: id, info, http, matchers, raw_text.
    Nao depende de PyYAML (apenas stdlib).
    """
    result = {"id": None, "info": {}, "http": None, "raw_text": text}

    # id: no topo
    m = re.search(r'^id:\s*(\S+)', text, re.MULTILINE)
    if m:
        result["id"] = m.group(1).strip()

    # info.name
    m = re.search(r'^info:\s*$.*?^  name:\s*(.+)$', text, re.MULTILINE | re.DOTALL)
    if m:
        result["info"]["name"] = m.group(1).strip()

    # info.severity
    m = re.search(r'^\s*severity:\s*(\S+)', text, re.MULTILINE)
    if m:
        result["info"]["severity"] = m.group(1).strip().lower()

    # http section
    if re.search(r'^http:\s*$', text, re.MULTILINE):
        result["http"] = True

    # matchers dentro de http
    if re.search(r'matchers\s*:', text):
        result["matchers"] = True
    else:
        result["matchers"] = False

    return result


def _check_condition_and_negative(text):
    """Retorna True se ha 'condition: and' junto com 'negative: true' no mesmo bloco matcher."""
    # Procura por blocos que tenham condition: and e negative: true proximos
    # Padrao do bug: condition: and seguido (em qualquer lugar no mesmo bloco matcher) de negative: true
    if re.search(r'condition:\s*and', text) and re.search(r'negative:\s*true', text):
        # Verifica se estao no mesmo escopo de matcher (mesmo bloco http)
        return True
    return False


def _check_double_quoted_regex(text):
    """Retorna True se ha regex entre aspas duplas (risco de escape invalido em YAML)."""
    # Busca por regex: seguido de aspas duplas
    return bool(re.search(r'regex:\s*"', text))


def test_carrega_todos_os_templates():
    """Deve carregar exatamente 12 templates YAML."""
    templates = _list_templates()
    assert len(templates) == 12, f"Esperado 12 templates, encontrado {len(templates)}"


def test_cada_template_tem_id_nome_severidade_http_matchers():
    """Cada template deve ter id, info.name, info.severity, http section com matchers."""
    templates = _list_templates()
    assert len(templates) == 12

    erros = []
    for tpl in templates:
        text = tpl.read_text(encoding="utf-8")
        data = _parse_simple_yaml(text)

        if not data["id"]:
            erros.append(f"{tpl.name}: sem 'id'")
        if not data["info"].get("name"):
            erros.append(f"{tpl.name}: sem 'info.name'")
        if not data["info"].get("severity"):
            erros.append(f"{tpl.name}: sem 'info.severity'")
        if not data["http"]:
            erros.append(f"{tpl.name}: sem section 'http'")
        if not data["matchers"]:
            erros.append(f"{tpl.name}: sem 'matchers' em http")

    if erros:
        for e in erros:
            print(f"  ERRO: {e}")
        assert False, f"{len(erros)} template(s) com campos ausentes"


def test_severidade_valida():
    """Severity deve estar em: critical, high, medium, low."""
    templates = _list_templates()
    erros = []
    for tpl in templates:
        text = tpl.read_text(encoding="utf-8")
        data = _parse_simple_yaml(text)
        sev = data["info"].get("severity", "")
        if sev and sev not in VALID_SEVERITIES:
            erros.append(f"{tpl.name}: severity invalido '{sev}'")

    if erros:
        for e in erros:
            print(f"  ERRO: {e}")
        assert False, f"{len(erros)} template(s) com severity invalido"


def test_nao_ha_condition_and_com_negative_true():
    """Nao deve haver condition: and com negative: true (bug ja corrigido)."""
    templates = _list_templates()
    erros = []
    for tpl in templates:
        text = tpl.read_text(encoding="utf-8")
        if _check_condition_and_negative(text):
            erros.append(f"{tpl.name}: contem condition: and com negative: true (bug)")

    if erros:
        for e in erros:
            print(f"  ERRO: {e}")
        assert False, f"{len(erros)} template(s) com bug de condition: and + negative: true"


def test_regex_usam_aspas_simples():
    """Regex devem usar aspas simples, nao duplas (evita escape invalido em YAML)."""
    templates = _list_templates()
    erros = []
    for tpl in templates:
        text = tpl.read_text(encoding="utf-8")
        if _check_double_quoted_regex(text):
            erros.append(f"{tpl.name}: regex entre aspas duplas (risco de escape invalido em YAML)")

    if erros:
        for e in erros:
            print(f"  ERRO: {e}")
        assert False, f"{len(erros)} template(s) com regex entre aspas duplas"


def test_resumo_templates():
    """Imprime resumo: total, validos, com erro."""
    templates = _list_templates()
    total = len(templates)
    validos = 0
    com_erro = 0
    erros_detalhe = []

    for tpl in templates:
        text = tpl.read_text(encoding="utf-8")
        data = _parse_simple_yaml(text)
        tem_erro = False

        if not data["id"]:
            tem_erro = True
            erros_detalhe.append(f"{tpl.name}: sem id")
        if not data["info"].get("name"):
            tem_erro = True
            erros_detalhe.append(f"{tpl.name}: sem info.name")
        if not data["info"].get("severity"):
            tem_erro = True
            erros_detalhe.append(f"{tpl.name}: sem info.severity")
        elif data["info"]["severity"] not in VALID_SEVERITIES:
            tem_erro = True
            erros_detalhe.append(f"{tpl.name}: severity invalido")
        if not data["http"]:
            tem_erro = True
            erros_detalhe.append(f"{tpl.name}: sem http")
        if not data["matchers"]:
            tem_erro = True
            erros_detalhe.append(f"{tpl.name}: sem matchers")
        if _check_condition_and_negative(text):
            tem_erro = True
            erros_detalhe.append(f"{tpl.name}: condition: and + negative: true")
        if _check_double_quoted_regex(text):
            tem_erro = True
            erros_detalhe.append(f"{tpl.name}: regex aspas duplas")

        if tem_erro:
            com_erro += 1
        else:
            validos += 1

    print(f"\nResumo templates Nuclei: total={total}, validos={validos}, com_erro={com_erro}")
    for e in erros_detalhe:
        print(f"  - {e}")
    assert total == 12
    assert validos + com_erro == total


if __name__ == "__main__":
    if pytest is not None:
        sys.exit(pytest.main([__file__, "-v"]))
    else:
        print("pytest nao disponível. Execute: pip install pytest")
        sys.exit(1)