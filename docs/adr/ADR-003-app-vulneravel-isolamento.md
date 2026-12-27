# ADR-003: Estratégia de isolamento da app vulnerável (Trilha B)

**Status:** Accepted  
**Data:** 27/12/2026  
**Autor:** Arquitetura do Portfólio

## Contexto

A Trilha B (`vuln-lab`) inclui uma aplicação web intencionalmente vulnerável (OWASP Top 10) para demonstrar detecção de vulnerabilidades. Rodar uma app vulnerável exposta é um risco de segurança.

## Decisão

A app vulnerável será executada **exclusivamente em Docker**, isolada da rede pública, sem port forwarding para a internet, e apenas em rede local/VPN. O scanner custom atinge apenas alvos dentro desse ambiente isolado.

## Consequências

**Positivas:**
- Elimina risco de exposição acidental da app vulnerável à internet.
- Ambiente reproduzível e descartável via `docker compose up/down`.
- Claro aviso legal no README: uso apenas em ambiente controlado e autorizado.

**Negativas:**
- Requer Docker para rodar a Trilha B.
- Não acessível externamente (por design, intencional).
