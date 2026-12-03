# Guía de personalización de AIQE

Dónde vive cada agente y qué archivo tocar para agregar o quitar algo de lo que hace.
Diagrama interactivo equivalente: ver el artifact "Mapa AIQE".

## 1. Regla de oro

| Carpeta | Rol | ¿Se edita a mano? |
|---|---|---|
| `agents/` | Instrucciones de cada agente (**fuente única**) | **Sí** |
| `context/` | Criterios, estándares y reglas que los agentes leen | **Sí** |
| `templates/` | Formato de cada informe/artefacto | **Sí** |
| `tools/` | Scripts Python: historial, compuertas, técnicas, Xray | Sí, con cuidado (es código) |
| `.claude/agents/`, `.github/`, `CLAUDE.md` | **Generados** para Claude Code y Copilot | **No** (se sobrescriben) |
| `backlog/`, `history/`, `specs/`, `testcases/` | Datos de cada HU (salidas) | No (los escriben los agentes) |

**Después de editar `agents/` o `context/` ejecuta siempre:**

```bash
python3 tools/sync_agents.py
```

Sin ese paso, Claude Code y Copilot siguen usando la versión anterior.

## 2. Dónde está cada agente

| # | Agente | Archivo fuente | Lee | Escribe | Compuerta previa |
|---|---|---|---|---|---|
| 1 | `hu-analyst` | `agents/hu-analyst.md` | `backlog/<ID>.md`, `context/token-policy.md`, `hu-quality-criteria.md`, `qa-standards.md` | `history/<ID>/` (vía `history.py save/ask`) | `history.py lookup` (historial primero) |
| 2 | `spec-writer` | `agents/spec-writer.md` | HU, análisis guardado, respuestas del PO, `qa-standards.md` | `specs/<ID>/requirements.md`, `design.md`, `tasks.md` | `history.py gate <ID>` (READY y sin bloqueantes) |
| 3 | `spec-reviewer` | `agents/spec-reviewer.md` | `specs/<ID>/*`, HU, respuestas | `specs/<ID>/review.md` | — |
| 4 | `qa-strategist` | `agents/qa-strategist.md` | spec completa, HU, `qa-standards.md` | `specs/<ID>/qa-strategy.md` | `gate --for qa-plan` (spec aprobada por humano) |
| 5 | `qa-reviewer` | `agents/qa-reviewer.md` | `qa-strategy.md` o `cases.json` | `specs/<ID>/qa-review.md` o `testcases/<ID>/review.md` | — |
| 6 | `test-case-designer` | `agents/test-case-designer.md` | estrategia, catálogo (local + Xray), `qa-standards.md` | `testcases/<ID>/cases.json` | `gate --for test-cases` (plan aprobado) |
| 6b | `test-case-refiner` | `agents/test-case-refiner.md` | `cases.json`, `cases.md`, respuestas del QA | `cases.json`, `cases.md`, `refinement.md` | — (al final, aprobación humana de `test-cases`) |
| 6c | `automation-strategist` | `agents/automation-strategist.md` | `cases.json`, `qa-strategy.md`, `api.yaml` | `testcases/<ID>/automation.md` | `gate --for publish` |
| 6d | `qa-automation` | `agents/qa-automation.md` + `skills/automation-web`, `skills/automation-api` | `automation.md`, `context/automation.md`, app vía MCP o mock | `Automation/tests/**`, `Automation/flujos.md`, `automation-impl.md` | `gate --for publish` + propuesta aceptada |
| 6e | `qa-healer` | `agents/qa-healer.md` | scripts, app vía MCP | `Automation/tests/**`, `healing.md` | — |
| 7 | `xray-publisher` | `agents/xray-publisher.md` | `cases.json` aprobado | Xray/Jira, `testcases/<ID>/published.json` | `gate --for publish` (casos aprobados) |

Cada archivo de agente tiene dos partes:
- **Frontmatter** (entre `---`): `name`, `description` (cuándo se invoca) y `tools` (permisos: Read, Write, Bash, Grep, Glob).
- **Cuerpo**: `## Procedimiento` (pasos numerados) y `## Reglas`. Ahí se agrega o quita comportamiento.

## 3. Qué editar según lo que quieras cambiar

### Cambiar lo que hace un agente
| Quiero… | Edito | Cómo |
|---|---|---|
| Agregar o quitar un paso | `agents/<agente>.md` → `## Procedimiento` | Añade/borra el paso numerado y renumera |
| Prohibir algo / añadir una restricción | `agents/<agente>.md` → `## Reglas` | Una regla por línea |
| Cambiar cuándo se invoca | `agents/<agente>.md` → `description` del frontmatter | Texto de una línea |
| Dar o quitar herramientas | `agents/<agente>.md` → `tools` | Mantén `spec-reviewer` sin `Bash` si debe ser solo lectura |
| Cambiar el contexto que lee | Línea "Contexto obligatorio" del agente | Cita los archivos de `context/` |

### Cambiar criterios y estándares (afecta a varios agentes)
| Quiero… | Edito |
|---|---|
| Otro checklist de ambigüedad, INVEST, severidades o umbral de READY | `context/hu-quality-criteria.md` |
| Otro idioma/estilo Gherkin, EARS, técnicas, tipos de prueba, DoR/DoD | `context/qa-standards.md` |
| La política de caché/ahorro de tokens | `context/token-policy.md` |
| Descripción del producto, stack o convenciones | `context/product.md`, `tech.md`, `structure.md` |
| El diagrama y la tabla de compuertas (documentación) | `context/workflow.md` |

Los archivos de `context/` con `load: always` se cargan siempre; los de `load: manual` solo cuando el agente los cita.
Hoy: `always` = product, structure, tech, token-policy, workflow. `manual` = hu-quality-criteria, qa-standards.

### Cambiar el formato de lo que se genera
| Salida | Plantilla |
|---|---|
| Informe de análisis de la HU | `templates/analysis-report.md` |
| `requirements.md` / `design.md` / `tasks.md` | `templates/spec-requirements.md`, `spec-design.md`, `spec-tasks.md` |
| Estrategia y plan de QA | `templates/qa-strategy.md` |
| Casos de prueba | `templates/cases.json` (si cambias campos, revisa también `tools/testcases.py`, que lo valida) |
| Estructura de una HU de entrada | `templates/hu.md` |

### Cambiar la lógica "dura" (código, no instrucciones)
| Quiero… | Edito |
|---|---|
| Etapas, compuertas, caducidad de aprobaciones, veredictos | `tools/history.py` (`STAGES`, `cmd_gate`, `cmd_approve`) |
| Técnicas de diseño (BVA, EP, estados, pairwise) | `tools/techniques.py` |
| Validación de casos, catálogo Xray, formato Manual/Gherkin, publicación | `tools/testcases.py` |
| Traer HU de Jira/Azure DevOps (campos, comentarios) | `tools/fetch_hu.py` (credenciales en `.env`, nunca lo abras) |
| Cliente HTTP / autenticación Jira | `tools/net.py`, `tools/env.py` |
| Los comandos `/analizar-hu`, `/flujo-completo`, etc. de Copilot | diccionario `PROMPTS` en `tools/sync_agents.py` |
| El texto de `CLAUDE.md` | variable `GUIDE` en `tools/sync_agents.py` (`CLAUDE.md` se regenera, no lo edites directo) |
| Mapeo de herramientas a Copilot | `COPILOT_TOOLS` en `tools/sync_agents.py` |

## 4. Recetas

**Agregar un paso a un agente** (ej. que `hu-analyst` revise accesibilidad)
1. Edita `agents/hu-analyst.md`, agrega el paso en `## Procedimiento`.
2. Si necesita un criterio nuevo, añádelo a `context/hu-quality-criteria.md`.
3. `python3 tools/sync_agents.py`

**Quitar algo** (ej. que `qa-strategist` no estime esfuerzo S/M/L)
1. Borra esa mención en `agents/qa-strategist.md` **y** en `templates/qa-strategy.md` (la plantilla también la pide).
2. `python3 tools/sync_agents.py`

**Agregar un agente nuevo**
1. Crea `agents/<nombre>.md` con frontmatter (`name`, `description`, `tools`).
2. Si debe tener comando propio, añádelo en `PROMPTS` de `tools/sync_agents.py`.
3. Si es una etapa con aprobación humana, hay que tocar `STAGES` en `tools/history.py` y la tabla de `context/workflow.md`.
4. `python3 tools/sync_agents.py`

**Cambiar el idioma de los casos de Gherkin**: `context/qa-standards.md` (sección Gherkin) y, para la publicación, la opción `--lang` de `tools/testcases.py`.

**Cambiar cómo se automatiza**
| Quiero… | Edito |
|---|---|
| Reglas web (POM, localizadores, flows, modo mock) | `skills/automation-web/SKILL.md` |
| Reglas API (clientes, contrato, evidencia) | `skills/automation-api/SKILL.md` |
| Ruta del framework, estructura por flujos, tags, scripts | `context/automation.md` (y `Automation/README.md`) |
| Criterios manual vs automatizado o niveles permitidos | `agents/automation-strategist.md` |
| Qué hace el healer ante cada tipo de falla | `agents/qa-healer.md` |
| Herramientas del MCP que puede usar un agente | `tools:` del frontmatter (`mcp__playwright-test__*`) |
Luego `python3 tools/sync_agents.py` (copia las skills a `.claude/skills/`).

## 5. Cuidados

- Un agente nunca debe aprobar por el humano ni publicar con `--apply` sin su confirmación. Esas reglas están en `agents/xray-publisher.md`, `qa-reviewer.md` y `CLAUDE.md`; no las quites.
- Las líneas `**Veredicto:** APPROVED` / `CHANGES_REQUESTED` de los revisores las lee `history.py approve`. Si cambias ese texto, el código deja de reconocerlo.
- Las aprobaciones caducan si cambia la HU o el artefacto aprobado. Tras modificar agentes o plantillas, las HU en curso pueden necesitar revisión y aprobación nuevas.
- Si cambias nombres de archivos de salida (`requirements.md`, `cases.json`…), actualiza también `tools/history.py` y `tools/testcases.py`, que los buscan por nombre.
- No pegues ni leas `.env`.
- `automation-strategist` no debe proponer nivel Unit: desde QA solo se automatiza API y UI/E2E.
- El modo mock nunca reemplaza la validación contra la app real: los casos quedan "pendiente app real" y el mock solo se borra cuando el QA confirma.
