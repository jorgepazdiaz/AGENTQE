---
applyTo: "**"
---
<!-- GENERADO por tools/sync_agents.py - editar skills/, agents/ o context/, no este archivo -->

# Stack y convenciones

- Idioma de artefactos: **español**. Identificadores técnicos y Gherkin keywords en inglés (`Given/When/Then`) o español (`Dado/Cuando/Entonces`) según `qa-standards.md`.
- Formato: Markdown para todo artefacto; JSON solo para estado (`history/*/meta.json`).
- Herramienta local: `python3 tools/history.py` (solo librería estándar, Python ≥ 3.9).
- Criterios de aceptación: Gherkin. Requisitos de la spec: notación **EARS**.
- Sin dependencias externas (solo librería estándar). Red solo para traer HU de Jira / Azure DevOps con `tools/fetch_hu.py`.
- Credenciales: `.env` (nunca versionado, nunca impreso ni pegado en chats). Plantilla en `.env.example`.
- IDs: el nombre de archivo de la HU (sin extensión) es el ID. Ej: `backlog/HU-001.md` → `HU-001`. Jira: la clave (`PROJ-123`); Azure DevOps: `ADO-<id>`.
