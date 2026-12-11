---
applyTo: "**"
---
<!-- GENERADO por tools/sync_agents.py - editar agents/ o context/, no este archivo -->

# Flujo de trabajo (orquestación)

```
HU (backlog/) ─► [1 hu-analyst] ─► ¿READY y sin preguntas bloqueantes? ──no──► Preguntas al PO ─► HU corregida ─┐
      ▲                                  │ sí                                                                   │
      └──────────────────────────────────┼───────────────────────────────────────────────────────────────────────┘
                                         ▼
                 [2 spec-writer] ─► [3 spec-reviewer] ─► 👤 APRUEBA spec
                                                                │
                 [4 qa-strategist] ─► [5 qa-reviewer: qa-plan] ─► 👤 APRUEBA qa-plan
                                                                │
        catálogo Xray/local ─► [6 test-case-designer] ─► [5 qa-reviewer: test-cases]
                                                                │
              [6b test-case-refiner] (👤 indica diferencias ⇄ ajustes) ─► 👤 APRUEBA test-cases
                                                                │
                 [6c automation-strategist] (manual vs automatizado) ─► 👤 acepta propuesta
                                                                │
          [6d qa-automation] (MCP Playwright + skill automation-web | automation-api) ─► framework Playwright
                                                                │  falla por cambios en la app
                                      [6e qa-healer] (MCP: diagnostica y autocorrige, separa defectos)
                                                                │
       [6f automation-integrator] (revisa el PR → integra en rama de integración, NUNCA main) ─► 👤 APRUEBA pase a PROD
                                                                │
                                 [7 testplan-publisher] (simulación → 👤 confirma → --apply) ─► Jira: Plan de Pruebas
                                                                     (xray-publisher en pausa)
```
👤 = aprobación humana registrada con `python3 tools/history.py approve <ID> <etapa> --by <nombre>`.

## Publicación en Jira (Plan de Pruebas) — reemplaza a Xray por ahora
En vez de Xray, `testplan-publisher` publica en Jira con `python3 tools/testplan.py` (simulación por defecto; `--apply` solo con confirmación humana). Nombres de tipos, estados y campos en `.env` (`.env.example`, sección *Jira Plan de Pruebas*).
- **Plan de Pruebas** (issue, ya configurado en Jira): se crea cuando el plan está aprobado (`qa-plan` vigente).
- **Estrategia de pruebas** (subtarea del Plan): pasa a **Listo** al aprobarse el plan (`qa-plan`).
- **Casos de prueba** (una subtarea por caso, dentro del Plan): nacen **En curso**; pasan a **Listo** cuando los aprueban los tres amigos y el revisor da conformidad (etapa `test-cases`: `qa-reviewer = APPROVED` + `history.py approve <ID> test-cases`). Un caso que no se usará → **Inactivo** (`"active": false` en `cases.json`).
- **Resultado** (campo de la subtarea del caso): **Exitoso** si la ejecución (manual o automatizada) pasa, **Fallido** si no da el resultado esperado (`testplan.py result <ID> <caso> exitoso|fallido`). Las ejecuciones manuales y las automatizadas (Playwright, vía `qa-automation`/`qa-healer`) se reflejan ahí.
`xray-publisher` queda **en pausa** (disponible si se retoma Xray).

## HU final en Jira
Cerrado el análisis (READY, sin bloqueantes), `hu-analyst` redacta la versión final en `backlog/<ID>.md`, la registra con `history.py save` y la sube a la descripción de Jira con `python3 tools/push_hu.py <ID>` (simulación) y `--apply` solo con confirmación humana. Se sube lo que hay en la sección `## Descripción`, en formato wiki de Jira, y los componentes de la línea `**Componentes:**` (solo los que ya existen en el proyecto; `push_hu.py <ID> --list-components` los lista). Los componentes que aún no existen se suben como etiqueta provisional `comp-<nombre>` hasta que un admin los cree (`push_hu.py <ID> --suggest-header "A, B"` arma ambas líneas).

## Diseño en la spec
Además de `requirements`, `design` y `tasks`, `spec-writer` genera cuando aplica:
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
- "Analiza la HU NOVUS-142" → `hu-analyst`
- "Genera la spec" → `spec-writer` · "Revisa la spec" → `spec-reviewer`
- "Define la estrategia de QA" → `qa-strategist` · "Revisa el plan de QA" → `qa-reviewer` (qa-plan)
- "Diseña los casos y la data" → `test-case-designer` · "Revisa los casos" → `qa-reviewer` (test-cases)
- "Ajustemos los casos" → `test-case-refiner` (pregunta casos con diferencias, dónde corregir y pide aprobación)
- "¿Qué automatizamos?" → `automation-strategist` (genera `testcases/<ID>/automation.md`)
- "Automatiza los casos" → `qa-automation` (pregunta web/api; framework en `context/automation.md`)
- "Corrige los scripts que fallan" → `qa-healer` (`testcases/<ID>/healing.md`)
- "Revisa el PR e integra la automatización" → `automation-integrator` (revisa, integra en rama de integración —nunca `main`— y registra `testcases/<ID>/integration.md`; el pase a PROD es aprobación humana)
- "Publica el Plan de Pruebas en Jira" → `testplan-publisher` (Plan + subtareas de estrategia y casos; estados En curso/Listo/Inactivo; campo Resultado)
- "Publica los casos en Xray" → `xray-publisher` (**en pausa**; solo si se retoma Xray)
- Los agentes nunca aprueban por el humano ni publican sin su confirmación.
