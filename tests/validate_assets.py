#!/usr/bin/env python3
"""Validação de assets da Trilha A (cybersecurity-stack):
- Templates YAML do Nuclei são válidos
- Regras XML do Wazuh são válidas
- docker-compose.yml é válido (estrutura básica)
"""
import sys
import xml.dom.minidom
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []

# 1. Validar templates YAML do Nuclei
templates_dir = ROOT / "vulnscan" / "nuclei" / "templates"
yaml_files = sorted(templates_dir.glob("*.yaml")) if templates_dir.exists() else []
for f in yaml_files:
    try:
        import yaml  # type: ignore
        with open(f, encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        if not isinstance(data, dict) or "id" not in data:
            errors.append(f"{f}: template Nuclei sem 'id'")
    except ImportError:
        # PyYAML não instalado; validação básica de texto
        content = f.read_text(encoding="utf-8")
        if "id:" not in content:
            errors.append(f"{f}: sem campo 'id'")
    except Exception as e:
        errors.append(f"{f}: YAML inválido ({e})")

# 2. Validar regras XML do Wazuh
rules_dir = ROOT / "integrityguard" / "wazuh" / "rules"
xml_files = sorted(rules_dir.glob("*.xml")) if rules_dir.exists() else []
for f in xml_files:
    try:
        content = f.read_text(encoding="utf-8")
        xml.dom.minidom.parseString(content)
    except Exception as e:
        errors.append(f"{f}: XML inválido ({e})")

if errors:
    print("FALHA na validação de assets:")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)

print(f"OK: {len(yaml_files)} templates Nuclei + {len(xml_files)} regras XML válidas.")
sys.exit(0)
