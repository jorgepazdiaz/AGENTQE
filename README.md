# AIQE · Agente de análisis de HU para Calidad

Proyecto propio y personalizable (inspirado en la organización por specs/steering, pero **sin depender de ningún framework**) para:
traer HU desde Jira / Azure DevOps → analizarlas → proponer CA y preguntas al PO → especificar → revisar → planificar QA.
Un historial local evita gastar tokens repitiendo análisis y preguntas.

## Estructura
```
agents/        Agentes (fuente única, editables): hu-analyst · spec-writer · spec-reviewer · qa-planner
context/       Contexto: producto, flujo, política de tokens, criterios de HU, estándares QA
backlog/       HU de entrada (manuales o traídas con fetch_hu.py)
history/       Caché por HU: versiones, análisis, preguntas y respuestas del PO
specs/         Salidas por HU: requirements · design · tasks · review · qa-tasks
templates/     Plantillas editables
tools/         history.py · fetch_hu.py · sync_agents.py · env.py
.env           Tokens de Jira / Azure DevOps (NO versionado; plantilla: .env.example)
.github/ .claude/ CLAUDE.md   Generados para Copilot y Claude Code
```

## Puesta en marcha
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

Los agentes tienen instrucción de no leer ni imprimir `.env`; solo los scripts de `tools/` lo usan.
`--comments` trae también los comentarios (útil si el PO responde en el ticket).
Un proyecto Jira cuyo prefijo sea `ADO` es ambiguo: usa `--source jira`.

## Flujo
1. **Analizar** → `hu-analyst` consulta `history/` (HIT / CHANGED / NEW), detecta ambigüedades, propone CA Gherkin y preguntas al PO.
2. **Responder al PO** → `python3 tools/history.py answer HU-001 Q1 "respuesta"`.
3. **HU corregida** → `fetch_hu.py` de nuevo + análisis: solo se evalúa el *diff*; lo respondido no se repregunta.
4. **Spec** → si `history.py gate` pasa (READY y 0 bloqueantes), `spec-writer` crea requirements/design/tasks.
5. **Revisión** → `spec-reviewer` emite `review.md`.
6. **QA** → `qa-planner` separa las actividades en `qa-tasks.md`.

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
