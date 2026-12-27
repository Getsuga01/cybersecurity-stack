# ADR-001: Escolha do Nuclei como scanner de vulnerabilidades

**Status:** Accepted  
**Data:** 27/12/2026  
**Autor:** Arquitetura do Portfólio

## Contexto

O `cybersecurity-stack` precisa de um scanner de vulnerabilidades (DAST/CVE) para varrer aplicações, redes, APIs e ambientes de nuvem. As alternativas consideradas foram:

- **OWASP ZAP**: scanner completo, GUI rica, mas mais pesado e com foco web.
- **OpenVAS / Greenbone**: muito completo, mas instalação complexa e pesada em recursos.
- **Nuclei**: engine baseada em templates YAML, leve, rápido, escrito em Go, grande comunidade de templates, fácil de integrar em CI/CD.

## Decisão

Adotar o **Nuclei** como scanner de vulnerabilidades da Trilha A, com templates da comunidade e templates customizados próprios.

## Consequências

**Positivas:**
- Leve e rápido; roda em Docker com imagem oficial `projectdiscovery/nuclei`.
- Templates YAML fáceis de escrever e versionar no Git.
- Saída JSON nativa, facilitando integração com o Dashboard unificado e pipelines CI/CD.
- Grande repositório comunitário de templates (CVE, misconfigurações, exposed panels, etc.).

**Negativas:**
- Focado em varredura externa (DAST); não substitui SAST ou análise de código-fonte.
- Requer cuidado para não escanear alvos sem autorização (aviso legal no README).
