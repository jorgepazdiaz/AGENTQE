<!-- GENERADO por tools/sync_agents.py - editar skills/, agents/ o context/, no este archivo -->
# Instrucciones del repositorio (AIQE)

Proyecto de análisis de HU para QA. Responde siempre en español.

- Arquitectura: **un bucle** orquesta **skills** (el *cómo* de cada etapa, en `skills/`) y **tools** (`tools/*.py`, el *qué* y los límites duros: compuertas y `--apply`), e invoca **subagentes** solo para revisión independiente (`spec-reviewer`, `qa-reviewer`) y autocorrección en paralelo (`qa-healer`). La skill `orquestar-qa` conduce el flujo.
- Flujo (skills salvo donde diga *subagente*): `analizar-hu` → `redactar-spec` → *subagente* `spec-reviewer` → `estrategia-qa` → *subagente* `qa-reviewer` → `disenar-casos` → *subagente* `qa-reviewer` → `refinar-casos` → `estrategia-automatizacion` → `automatizar-casos` (→ *subagente* `qa-healer` si fallan) → `integrar-automatizacion` → `publicar-testplan`, con aprobación humana entre etapas (`history.py approve`). `integrar-automatizacion` integra en una rama de integración, nunca en `main`: el pase a PROD es aprobación humana. `publicar-testplan` publica en Jira un **Plan de Pruebas** con subtareas de estrategia y casos (estados En curso/Listo/Inactivo, campo Resultado); `publicar-xray` queda en pausa. Detalle en `context/workflow.md`.
- Nunca apruebes en nombre del humano ni uses `--apply` al publicar sin su confirmación.
- Traer HU de Jira/Azure DevOps: `python3 tools/fetch_hu.py <ID>` (credenciales en `.env`; **nunca** leas, imprimas ni pegues `.env`).
- **Antes de analizar** una HU: `python3 tools/history.py lookup backlog/<ID>.md` y sigue `context/token-policy.md`.
- Criterios y estándares al analizar/especificar: `context/hu-quality-criteria.md`, `context/qa-standards.md`.
- Fuente de verdad: `skills/`, `agents/` y `context/`. Tras editarlos: `python3 tools/sync_agents.py`.
- Prompts: `/analizar-hu`, `/traer-hu`, `/generar-spec`, `/revisar-spec`, `/estrategia-qa`, `/revisar-qa`, `/disenar-casos`, `/refinar-casos`, `/automatizacion`, `/automatizar-web`, `/automatizar-api`, `/autocorregir-scripts`, `/integrar-automatizacion`, `/publicar-testplan`, `/publicar-xray`, `/flujo-completo`.
