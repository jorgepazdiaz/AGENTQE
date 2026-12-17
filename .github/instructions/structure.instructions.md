---
applyTo: "**"
---
<!-- GENERADO por tools/sync_agents.py - editar skills/, agents/ o context/, no este archivo -->

# Estructura del proyecto

```
skills/                  FUENTE ÚNICA (editable) del *cómo* de cada etapa (SKILL.md): analizar-hu, redactar-spec,
                         estrategia-qa, disenar-casos, refinar-casos, estrategia-automatizacion, automatizar-casos,
                         automation-web, automation-api, integrar-automatizacion, publicar-testplan, publicar-xray,
                         orquestar-qa (conductor). Progressive disclosure: solo su `description` está siempre en contexto.
agents/                  FUENTE ÚNICA (editable) de los subagentes justificados: spec-reviewer, qa-reviewer (revisión
                         independiente con contexto fresco) y qa-healer (autocorrección en paralelo, contexto descartable)
context/                 Contexto persistente: producto, flujo, políticas, criterios, estándares
backlog/                 HU de entrada (manuales o traídas con fetch_hu.py). ID = nombre de archivo
history/<HU-ID>/         Caché: meta.json, vNNN.hu.md, vNNN.analysis.md (+ preguntas/respuestas PO)
specs/<HU-ID>/           requirements · design · tasks · api.yaml · screens.md · wireframes.html · review · qa-strategy · qa-review (se generan)
testcases/<HU-ID>/       cases.json · cases.md (vista generada) · review.md · automation.md · automation-impl.md · healing.md · integration.md · published-jira.json (se generan)
templates/               Plantillas de HU, análisis, spec (incl. contrato API y pantallas) y plan QA
tools/                   history.py · fetch_hu.py · push_hu.py · testcases.py · testplan.py · techniques.py · net.py · sync_agents.py · env.py
                         (el *qué* y los límites duros: compuertas, aprobaciones y --apply son tools, no se saltan desde una skill)
tests/                   Pruebas de las herramientas
.env / .env.example      Credenciales Jira / Azure DevOps (solo .env.example se versiona)
.github/, .claude/, CLAUDE.md   GENERADOS por tools/sync_agents.py (Copilot y Claude Code)
```

## Reglas
- Se editan `skills/`, `agents/` y `context/`; lo generado (`.github/`, `.claude/`, `CLAUDE.md`) no se toca a mano.
- Una skill/subagente escribe solo en sus carpetas de salida (ver cada archivo).
- Nunca editar `history/` a mano: usar `tools/history.py`.
- Cada etapa solo inicia si `history.py gate <HU-ID> --for <etapa>` devuelve exit 0 (ver `workflow.md`).
- Decidir **skill vs subagente vs tool**: procedimiento → skill; revisión independiente o paralelo descartable → subagente; acción o límite duro → tool (ver `workflow.md`).
