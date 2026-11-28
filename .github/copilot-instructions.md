<!-- GENERADO por tools/sync_agents.py - editar agents/ o context/, no este archivo -->
# Instrucciones del repositorio (AIQE)

Proyecto de análisis de HU para QA. Responde siempre en español.

- Flujo: HU → `hu-analyst` → (compuerta) → `spec-writer` → `spec-reviewer` → `qa-planner`. Detalle en `context/workflow.md`.
- Traer HU de Jira/Azure DevOps: `python3 tools/fetch_hu.py <ID>` (credenciales en `.env`; **nunca** leas, imprimas ni pegues `.env`).
- **Antes de analizar** una HU: `python3 tools/history.py lookup backlog/<ID>.md` y sigue `context/token-policy.md`.
- Criterios y estándares al analizar/especificar: `context/hu-quality-criteria.md`, `context/qa-standards.md`.
- Fuente de verdad: `agents/` y `context/`. Tras editarlos: `python3 tools/sync_agents.py`.
- Prompts: `/analizar-hu`, `/traer-hu`, `/generar-spec`, `/revisar-spec`, `/plan-qa`, `/flujo-completo`.
