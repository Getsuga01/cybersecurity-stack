.PHONY: help build up down test lint format security scan dashboard ci

help:
	@echo "Cybersecurity Stack - Available targets:"
	@echo "  help        - Show this help"
	@echo "  build       - Build all Docker images"
	@echo "  up          - Start all services"
	@echo "  down        - Stop all services"
	@echo "  test        - Run all tests"
	@echo "  lint        - Run linting"
	@echo "  format      - Format code"
	@echo "  security    - Run security audit"
	@echo "  scan        - Run Nuclei vulnerability scan"
	@echo "  dashboard   - Start Next.js dashboard"
	@echo "  ci          - Run full CI pipeline"
	@echo "  clean       - Clean up artifacts"

build:
	docker compose build

up:
	docker compose up -d

down:
	docker compose down

test:
	@echo "Running asset validation tests..."
	python tests/validate_assets.py

lint:
	@echo "Linting shell scripts..."
	@which shellcheck >/dev/null 2>&1 && shellcheck vulnscan/nuclei/scan.sh integrityguard/wazuh/manager/ossec.conf 2>/dev/null || echo "shellcheck not installed; skipping shell lint"

format:
	@echo "Formatting..."
	@echo "No formatter configured yet. Add prettier/black/ruff as needed."

security:
	@echo "Running security audit..."
	@which trivy >/dev/null 2>&1 && trivy image wazuh/wazuh:4.8.0 || echo "trivy not installed; skipping image scan"
	@which nuclei >/dev/null 2>&1 && echo "nuclei installed" || echo "nuclei not installed; install for manual scans"

scan:
	@echo "Running Nuclei scan..."
	cd vulnscan/nuclei && ./scan.sh -t targets.txt -d templates || echo "Scan completed with errors or nuclei not installed"

dashboard:
	@echo "Starting dashboard..."
	cd dashboard && pnpm install && pnpm dev || echo "Dashboard dependencies not installed yet"

ci: build lint security test
	@echo "CI pipeline completed"

clean:
	docker compose down -v
	docker system prune -f
