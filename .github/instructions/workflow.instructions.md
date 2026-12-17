---
applyTo: "**"
---
<!-- GENERADO por tools/sync_agents.py - editar skills/, agents/ o context/, no este archivo -->

# Flujo de trabajo (orquestación)

**Arquitectura (dic 2026):** un solo **bucle** conduce el flujo cargando la **skill** de cada etapa (el *cómo*) y usando **tools** (`tools/*.py`: compuertas y `--apply` = límites duros, el *qué*). Solo se invocan **subagentes** donde aporta de verdad: revisión independiente con contexto fresco (`spec-reviewer`, `qa-reviewer`) y autocorrección en paralelo con contexto descartable (`qa-healer`). La skill `orquestar-qa` es el conductor.

```
HU (backlog/) ─► [skill analizar-hu] ─► ¿READY y sin preguntas bloqueantes? ──no──► Preguntas al PO ─► HU corregida ─┐
      ▲                                      │ sí                                                                     │
      └──────────────────────────────────────┼─────────────────────────────────────────────────────────────────────┘
                                             ▼
             [skill redactar-spec] ─► [👥 subagente spec-reviewer] ─► 👤 APRUEBA spec
                                                                │
             [skill estrategia-qa] ─► [👥 subagente qa-reviewer: qa-plan] ─► 👤 APRUEBA qa-plan
                                                                │
      catálogo Jira/local ─► [skill disenar-casos] ─► [👥 subagente qa-reviewer: test-cases]
                                                                │
            [skill refinar-casos] (👤 indica diferencias ⇄ ajustes) ─► 👤 APRUEBA test-cases
                                                                │
            [skill estrategia-automatizacion] (manual vs automatizado) ─► 👤 acepta propuesta
                                                                │
      [skill automatizar-casos] (MCP Playwright + skill automation-web | automation-api) ─► framework Playwright
                                                                │  falla por cambios en la app
                                [👥 subagente qa-healer] (MCP: diagnostica y autocorrige, separa defectos)
                                                                │
   [skill integrar-automatizacion] (revisa el PR → integra en rama de integración, NUNCA main) ─► 👤 APRUEBA pase a PROD
                                                                │
                           [skill publicar-testplan] (simulación → 👤 confirma → --apply) ─► Jira: Plan de Pruebas
                                                                   (skill publicar-xray en pausa)
```
👤 = aprobación humana registrada con `python3 tools/history.py approve <ID> <etapa> --by <nombre>`.
👥 = subagente (contexto propio e independiente); el resto son skills que el bucle principal carga.

## Skill vs subagente vs tool (regla práctica)
- **Skill** (`skills/<n>/SKILL.md`): el procedimiento de una etapa. Progressive disclosure: solo su `description` está siempre en contexto; el cuerpo se carga al usarla. Casi todas las etapas son skills.
- **Subagente** (`agents/<n>.md`): se reserva para revisión escéptica e independiente (que el autor no se auto-apruebe) y para autocorrección en paralelo con muchos scripts rotos (contexto descartable).
- **Tool** (`tools/*.py` + MCP Playwright): acciones y **límites duros**. Las compuertas (`history.py gate`), las aprobaciones (`approve`) y los `--apply` son tools: no se saltan desde una skill.

## Publicación en Jira (Plan de Pruebas) — reemplaza a Xray por ahora
En vez de Xray, la skill `publicar-testplan` publica en Jira con `python3 tools/testplan.py` (simulación por defecto; `--apply` solo con confirmación humana). Nombres de tipos, estados y campos en `.env` (`.env.example`, sección *Jira Plan de Pruebas*).
- **Plan de Pruebas** (issue, ya configurado en Jira): se crea cuando el plan está aprobado (`qa-plan` vigente).
- **Estrategia de pruebas** (subtarea del Plan): pasa a **Listo** al aprobarse el plan (`qa-plan`).
- **Casos de prueba** (una subtarea por caso, dentro del Plan): nacen **En curso**; pasan a **Listo** cuando los aprueban los tres amigos y el revisor da conformidad (etapa `test-cases`: `qa-reviewer = APPROVED` + `history.py approve <ID> test-cases`). Un caso que no se usará → **Inactivo** (`"active": false` en `cases.json`).
- **Resultado** (campo de la subtarea del caso): **Exitoso** si la ejecución (manual o automatizada) pasa, **Fallido** si no da el resultado esperado (`testplan.py result <ID> <caso> exitoso|fallido`). Las ejecuciones manuales y las automatizadas (Playwright, vía `automatizar-casos`/`qa-healer`) se reflejan ahí.
La skill `publicar-xray` queda **en pausa** (disponible si se retoma Xray).

## HU final en Jira
Cerrado el análisis (READY, sin bloqueantes), la skill `analizar-hu` redacta la versión final en `backlog/<ID>.md`, la registra con `history.py save` y la sube a la descripción de Jira con `python3 tools/push_hu.py <ID>` (simulación) y `--apply` solo con confirmación humana. Se sube lo que hay en la sección `## Descripción`, en formato wiki de Jira, y los componentes de la línea `**Componentes:**` (solo los que ya existen en el proyecto; `push_hu.py <ID> --list-components` los lista). Los componentes que aún no existen se suben como etiqueta provisional `comp-<nombre>` hasta que un admin los cree (`push_hu.py <ID> --suggest-header "A, B"` arma ambas líneas).

## Diseño en la spec
Además de `requirements`, `design` y `tasks`, la skill `redactar-spec` genera cuando aplica:
- `api.yaml`: borrador de contrato OpenAPI 3, si la HU expone o consume servicios.
- `screens.md`: flujo de pantallas (Mermaid) y wireframes de baja fidelidad, si la HU tiene interfaz. Figma es opcional (requiere el conector de Figma).
- `wireframes.html`: junto con `screens.md`, wireframe navegable autocontenido; se abre con doble clic en cualquier navegador (funciona igual con Claude Code o GitHub Copilot, sin cuentas ni conectores).
Todos entran en la revisión y en la aprobación de la etapa `spec`: si cambian, la aprobación caduca.

## Compuertas (las aplica `history.py gate <ID> --for <etapa>`)
| Etapa | Requiere | Salida |
|---|---|---|
| `spec` | análisis READY y 0 preguntas bloqueantes | `specs/<ID>/{requirements,design,tasks}.md`, `api.yaml`, `screens.md` y `wireframes.html` si aplican, `review.md` |
| `qa-plan` | `spec` aprobada y vigente | `specs/<ID>/qa-strategy.md`, `qa-review.md` |
| `test-cases` | `qa-plan` aprobada y vigente | `testcases/<ID>/cases.json`, `cases.md`, `review.md` |
| (automatización) | `test-cases` aprobada y vigente (`gate --for publish`) | `testcases/<ID>/automation.md` (propuesta, no se aprueba formalmente) |
| `publish` | `test-cases` aprobada y vigente | claves en Xray (`testcases/<ID>/published.json`) |

**Una aprobación caduca** si cambia la HU o cambia el artefacto aprobado: hay que revisar y aprobar de nuevo. Eso impide publicar casos distintos a los que el QA revisó.

## Invocación (ejemplos)
- "Orquesta la HU NOVUS-142" / "flujo completo" → skill `orquestar-qa`
- "Analiza la HU NOVUS-142" → skill `analizar-hu`
- "Genera la spec" → skill `redactar-spec` · "Revisa la spec" → subagente `spec-reviewer`
- "Define la estrategia de QA" → skill `estrategia-qa` · "Revisa el plan de QA" → subagente `qa-reviewer` (qa-plan)
- "Diseña los casos y la data" → skill `disenar-casos` · "Revisa los casos" → subagente `qa-reviewer` (test-cases)
- "Ajustemos los casos" → skill `refinar-casos` (pregunta casos con diferencias, dónde corregir y pide aprobación)
- "¿Qué automatizamos?" → skill `estrategia-automatizacion` (genera `testcases/<ID>/automation.md`)
- "Automatiza los casos" → skill `automatizar-casos` (pregunta web/api; usa `automation-web`/`automation-api`; framework en `context/automation.md`)
- "Corrige los scripts que fallan" → subagente `qa-healer` (`testcases/<ID>/healing.md`)
- "Revisa el PR e integra la automatización" → skill `integrar-automatizacion` (integra en rama de integración —nunca `main`— y registra `testcases/<ID>/integration.md`; el pase a PROD es aprobación humana)
- "Publica el Plan de Pruebas en Jira" → skill `publicar-testplan` (Plan + subtareas de estrategia y casos; estados En curso/Listo/Inactivo; campo Resultado)
- "Publica los casos en Xray" → skill `publicar-xray` (**en pausa**; solo si se retoma Xray)
- Ni las skills ni los subagentes aprueban por el humano ni publican sin su confirmación.
