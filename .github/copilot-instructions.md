<!-- GENERADO por tools/sync_agents.py - editar agents/ o context/, no este archivo -->
# Instrucciones del repositorio (AIQE)

Proyecto de análisis de HU para QA. Responde siempre en español.

- Flujo: HU → `hu-analyst` → `spec-writer` → `spec-reviewer` → `qa-strategist` → `qa-reviewer` → `test-case-designer` → `qa-reviewer` → `test-case-refiner` → `automation-strategist` → `qa-automation` (→ `qa-healer` si fallan) → `automation-integrator` → `testplan-publisher`, con aprobación humana entre etapas (`history.py approve`). `automation-integrator` integra en una rama de integración, nunca en `main`: el pase a PROD es aprobación humana. `testplan-publisher` publica en Jira un **Plan de Pruebas** con subtareas de estrategia y casos (estados En curso/Listo/Inactivo, campo Resultado); `xray-publisher` queda en pausa. Detalle en `context/workflow.md`.
- Nunca apruebes en nombre del humano ni uses `--apply` al publicar sin su confirmación.
- Traer HU de Jira/Azure DevOps: `python3 tools/fetch_hu.py <ID>` (credenciales en `.env`; **nunca** leas, imprimas ni pegues `.env`).
- **Antes de analizar** una HU: `python3 tools/history.py lookup backlog/<ID>.md` y sigue `context/token-policy.md`.
- Criterios y estándares al analizar/especificar: `context/hu-quality-criteria.md`, `context/qa-standards.md`.
- Fuente de verdad: `agents/` y `context/`. Tras editarlos: `python3 tools/sync_agents.py`.
- Prompts: `/analizar-hu`, `/traer-hu`, `/generar-spec`, `/revisar-spec`, `/estrategia-qa`, `/revisar-qa`, `/disenar-casos`, `/refinar-casos`, `/automatizacion`, `/automatizar-web`, `/automatizar-api`, `/autocorregir-scripts`, `/integrar-automatizacion`, `/publicar-testplan`, `/publicar-xray`, `/flujo-completo`.
