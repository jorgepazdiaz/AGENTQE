---
applyTo: "**"
---
<!-- GENERADO por tools/sync_agents.py - editar agents/ o context/, no este archivo -->

# Estructura del proyecto

```
agents/                  Agentes (FUENTE ÚNICA, editables): hu-analyst, spec-writer, spec-reviewer, qa-planner
context/                 Contexto persistente: producto, flujo, políticas, criterios, estándares
backlog/                 HU de entrada (manuales o traídas con fetch_hu.py). ID = nombre de archivo
history/<HU-ID>/         Caché: meta.json, vNNN.hu.md, vNNN.analysis.md (+ preguntas/respuestas PO)
specs/<HU-ID>/           requirements · design · tasks · review · qa-tasks (se generan)
templates/               Plantillas de HU, análisis, spec y plan QA
tools/                   history.py · fetch_hu.py · sync_agents.py · env.py
tests/                   Pruebas de las herramientas
.env / .env.example      Credenciales Jira / Azure DevOps (solo .env.example se versiona)
.github/, .claude/, CLAUDE.md   GENERADOS por tools/sync_agents.py (Copilot y Claude Code)
```

## Reglas
- Se edita `agents/` y `context/`; lo generado (`.github/`, `.claude/`, `CLAUDE.md`) no se toca a mano.
- Un agente escribe solo en sus carpetas de salida (ver cada agente).
- Nunca editar `history/` a mano: usar `tools/history.py`.
- `specs/<HU-ID>/` solo existe si `history.py gate <HU-ID>` devolvió exit 0.
