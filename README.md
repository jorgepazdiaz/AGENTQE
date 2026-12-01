# AIQE · Agente de análisis de HU para Calidad

Proyecto propio y personalizable (inspirado en la organización por specs/steering, pero **sin depender de ningún framework**) para:
traer HU desde Jira / Azure DevOps → analizarlas → proponer CA y preguntas al PO → especificar → revisar → planificar QA.
Un historial local evita gastar tokens repitiendo análisis y preguntas.

## Estructura
```
agents/        Agentes (fuente única, editables): hu-analyst · spec-writer · spec-reviewer · qa-strategist ·
               qa-reviewer · test-case-designer · xray-publisher
context/       Contexto: producto, flujo, política de tokens, criterios de HU, estándares QA
backlog/       HU de entrada (manuales o traídas con fetch_hu.py)
history/       Caché por HU: versiones, análisis, preguntas y respuestas del PO
specs/         Salidas por HU: requirements · design · tasks · review · qa-strategy · qa-review
testcases/     Casos y data por HU: cases.json · review.md · published.json
templates/     Plantillas editables
tools/         history.py · fetch_hu.py · push_hu.py · testcases.py · techniques.py · net.py · sync_agents.py · env.py
.env           Tokens de Jira / Azure DevOps (NO versionado; plantilla: .env.example)
.github/ .claude/ CLAUDE.md   Generados para Copilot y Claude Code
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
| 5 | `qa-reviewer` | Revisa los casos | 👤 `approve <ID> test-cases` |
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
| Prompts `/…` de Copilot | `PROMPTS` en `tools/sync_agents.py` | `sync_agents.py` |
| Nombres de herramientas Copilot | `COPILOT_TOOLS` en `tools/sync_agents.py` | `sync_agents.py` |

Un agente nuevo = un `.md` en `agents/` con frontmatter `name`, `description`, `tools`. Contexto con `load: always` se inyecta siempre; `load: manual` lo cargan los agentes por ruta.
