# AIQE · Agente de análisis de HU para Calidad

Proyecto propio y personalizable (inspirado en la organización por specs/steering, pero **sin depender de ningún framework**) para:
traer HU desde Jira / Azure DevOps → analizarlas → proponer CA y preguntas al PO → especificar → revisar → planificar QA → diseñar y refinar casos → decidir manual/automatizado → automatizar (Playwright web y API) → publicar en Xray.
Un historial local evita gastar tokens repitiendo análisis y preguntas.

## Estructura
```
agents/        Agentes (fuente única, editables): hu-analyst · spec-writer · spec-reviewer · qa-strategist ·
               qa-reviewer · test-case-designer · test-case-refiner · automation-strategist · qa-automation ·
               qa-healer · xray-publisher
skills/        Skills de automatización: automation-web (UI/E2E) · automation-api (API)
context/       Contexto: producto, flujo, política de tokens, criterios de HU, estándares QA
backlog/       HU de entrada (manuales o traídas con fetch_hu.py)
history/       Caché por HU: versiones, análisis, preguntas y respuestas del PO
specs/         Salidas por HU: requirements · design · tasks · review · qa-strategy · qa-review
testcases/     Casos y data por HU: cases.json · cases.md · review.md · refinement.md · automation.md ·
               automation-impl.md · healing.md · published.json
Automation/    Framework Playwright + BDD + POM por flujos (base: Proyecto-POM); ver Automation/README.md
templates/     Plantillas editables
tools/         history.py · fetch_hu.py · push_hu.py · testcases.py · techniques.py · net.py · sync_agents.py · env.py
.env           Tokens de Jira / Azure DevOps (NO versionado; plantilla: .env.example)
.github/ .claude/ CLAUDE.md   Generados para Copilot y Claude Code
.mcp.json · .vscode/mcp.json  MCP de Playwright (playwright-test) para Claude Code y Copilot
```

## Puesta en marcha
> **Mac / Linux / Windows:** los comandos se muestran con `python3` (Mac/Linux). **En Windows usa `python` o `py -3`** (y `copy .env.example .env` en CMD). Detalle y alias para los agentes en [instalacion.md](instalacion.md#21-mac--linux-o-windows).

> Guía detallada paso a paso: [instalacion.md](instalacion.md)

```bash
cp .env.example .env            # completa Jira y/o Azure DevOps
python3 tools/sync_agents.py    # genera la config para Copilot y Claude Code
python3 tools/fetch_hu.py PROJ-123        # Jira  → backlog/PROJ-123.md
python3 tools/fetch_hu.py 4567            # ADO   → backlog/ADO-4567.md
```
Luego, en Copilot Chat (modo Agent) o Claude Code: `/analizar-hu`, o "Analiza backlog/PROJ-123.md".

### Credenciales (.env)
| Fuente | Variables | Notas |
|---|---|---|
| Jira Cloud | `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` | Token en id.atlassian.com → Security → API tokens |
| Jira Server/DC | `JIRA_BASE_URL`, `JIRA_AUTH=bearer`, `JIRA_API_TOKEN` | Personal Access Token |
| Azure DevOps | `ADO_ORG_URL`, `ADO_PROJECT`, `ADO_PAT` | PAT con *Work Items: Read* |
| Opcional | `JIRA_AC_FIELD` | Campo personalizado de criterios de aceptación |
| Xray Cloud | `XRAY_CLIENT_ID`, `XRAY_CLIENT_SECRET`, `XRAY_BASE_URL` | API Key en Jira → Apps → Xray → Settings → API Keys |

Los agentes tienen instrucción de no leer ni imprimir `.env`; solo los scripts de `tools/` lo usan.
`--comments` trae también los comentarios (útil si el PO responde en el ticket).
Un proyecto Jira cuyo prefijo sea `ADO` es ambiguo: usa `--source jira`.

## Flujo
| # | Agente | Qué hace | Aprobación humana |
|---|---|---|---|
| 1 | `hu-analyst` | Ambigüedades, CA propuestos, preguntas al PO (historial primero) | PO responde |
| 2 | `spec-writer` | requirements / design / tasks | |
| 3 | `spec-reviewer` | Revisión independiente de la spec | 👤 `approve <ID> spec` |
| 4 | `qa-strategist` | Estrategia y plan de pruebas (riesgos, niveles, técnicas, actividades) | |
| 5 | `qa-reviewer` | Revisa plan (`qa-plan`) o casos (`test-cases`) | 👤 `approve <ID> qa-plan` |
| 6 | `test-case-designer` | Consulta catálogo (local + Xray), elige técnica, genera casos y data | |
| 5 | `qa-reviewer` | Revisa los casos | |
| 6b | `test-case-refiner` | Pregunta qué casos tienen diferencias y dónde corregir, aplica, valida y registra en `refinement.md` | 👤 `approve <ID> test-cases` |
| 6c | `automation-strategist` | Propone por caso Manual / Automatizar (nivel **API** o **UI/E2E**; el nivel Unit no lo hace QA) y flujo → `automation.md` | 👤 acepta la propuesta |
| 6d | `qa-automation` | Automatiza en `Automation/` con el MCP de Playwright y la skill `automation-web` o `automation-api`; sin URL, **modo mock** | 👤 autoriza ejecuciones |
| 6e | `qa-healer` | Si un script falla por cambios en la app, diagnostica con el MCP y lo corrige; separa defectos reales → `healing.md` | |
| 7 | `xray-publisher` | Simula → el QA confirma → publica en Xray como Manual o Gherkin y vincula a la HU | 👤 confirma `--apply` |

```bash
python3 tools/history.py approve NOVUS-143 spec --by "Tu Nombre"      # idem qa-plan, test-cases
python3 tools/history.py gate NOVUS-143 --for publish                # ¿se puede publicar?
python3 tools/history.py approvals NOVUS-143                         # vigentes / caducadas
```
**Una aprobación caduca** si cambia la HU o el artefacto aprobado, así que nunca se publica algo distinto a lo revisado.
Detalle en [context/workflow.md](context/workflow.md).

## Diseño de casos
El agente decide **qué técnica aplica** a cada regla; los cálculos los hace `tools/techniques.py` (exactos y sin gastar tokens):
```bash
python3 tools/techniques.py bva --min 1.00 --max 999999.99 --step 0.01      # valores límite
python3 tools/techniques.py ep-table --file clases.json                      # partición de equivalencia
python3 tools/techniques.py states --file estados.json [--switch 1]          # transición de estados
python3 tools/techniques.py pairwise --file params.json [--strength 3]       # combinatoria t-wise
```
Pairwise/t-wise reemplaza al array ortogonal: cubre las mismas combinaciones con menos casos y admite restricciones.

## Casos en Xray (Cloud + Jira)
```bash
python3 tools/testcases.py catalog NOVUS-143 --text transferencia   # casos previos a reutilizar
python3 tools/testcases.py validate NOVUS-143                       # esquema + cobertura de REQ
python3 tools/testcases.py render NOVUS-143 --format gherkin        # vista previa
python3 tools/testcases.py publish NOVUS-143 --format manual        # simulación (sin --apply)
python3 tools/testcases.py publish NOVUS-143 --format gherkin --apply
```
El formato lo elige el QA al publicar. Cada caso se guarda con `given/when/then`, por lo que sirve para ambos. Es idempotente (etiqueta `AIQE-<id>`), solo crea casos con `reuse.decision = new`, y vincula los casos a la HU con el enlace de Xray.

## Automatización (Playwright)
`Automation/` es una copia lista del framework base (Playwright + playwright-bdd + POM), organizada **por flujos de negocio** y trazada a la HU con tags (`@APQ-2 @TC-APQ-2-001 @autenticacion @web`). Detalle y convenciones: [Automation/README.md](Automation/README.md) y [context/automation.md](context/automation.md).
```bash
cd Automation && npm install && npx playwright install    # una vez
cp .env.example .env.dev                                  # BASE_URL, DB_PATH, API_BASE_URL (no se versiona)
HU=APQ-2 npm run test:hu        # una HU      · FLUJO=autenticacion npm run test:flujo
npm run test:web | test:api | test:smoke | test:regresion · npm run test:reporte   # reporte Cucumber HTML
```
- **Web vs API**: `features/<flujo>/*.feature` (`@web`, usa `page`) y `*.api.feature` (`@api`, usa `request`, sin navegador). Los tags `@<flujo> @web|@api` van en la línea `Feature`.
- **MCP de Playwright** (`.mcp.json`): `qa-automation` recorre la app para tomar localizadores reales y `qa-healer` depura. Aprobarlo en `/mcp` de Claude Code (o en VS Code para Copilot).
- **Modo mock** (sin URL): se ejecuta con `cd Automation && HU=APQ-2 npm run test:mock`; el agente genera un mock temporal desde `wireframes.html` en `Automation/.mock/<ID>/`, automatiza y ejecuta contra él, **te deja los comandos para verlo** y lo borra solo cuando confirmas. Los casos quedan "validado contra mock — pendiente app real".
- **Ruta alternativa** del framework: exporta `AUTOMATION_REPO=<ruta>` antes de abrir el cliente.

## Historial
```bash
python3 tools/history.py lookup backlog/HU-001.md   # NEW | HIT | CHANGED
python3 tools/history.py save HU-001 --hu backlog/HU-001.md --analysis informe.md --verdict NEEDS_CLARIFICATION
python3 tools/history.py ask HU-001 --file preguntas.json
python3 tools/history.py answer HU-001 Q1 "texto"
python3 tools/history.py gate HU-001                # exit 0 = lista para especificar
python3 tools/history.py list
python3 -m unittest discover -s tests
```

## Personalizar
| Quieres cambiar… | Edita | Luego |
|---|---|---|
| Comportamiento de un agente / agregar uno nuevo | `agents/*.md` | `sync_agents.py` |
| Qué es una HU buena o ambigua | `context/hu-quality-criteria.md` | `sync_agents.py` |
| CA, EARS, tipos de prueba | `context/qa-standards.md` | — |
| Dominio / glosario | `context/product.md` | `sync_agents.py` |
| Flujo y compuertas | `context/workflow.md`, `history.py` (`cmd_gate`) | `sync_agents.py` |
| Formato de salidas | `templates/` | — |
| Skills de automatización (web/API) | `skills/<nombre>/SKILL.md` | `sync_agents.py` |
| Convenciones del framework de automatización | `context/automation.md` | `sync_agents.py` |
| Prompts `/…` de Copilot | `PROMPTS` en `tools/sync_agents.py` | `sync_agents.py` |
| Nombres de herramientas Copilot | `COPILOT_TOOLS` en `tools/sync_agents.py` | `sync_agents.py` |

Un agente nuevo = un `.md` en `agents/` con frontmatter `name`, `description`, `tools`. Contexto con `load: always` se inyecta siempre; `load: manual` lo cargan los agentes por ruta.
