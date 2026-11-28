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
        catálogo Xray/local ─► [6 test-case-designer] ─► [5 qa-reviewer: test-cases] ─► 👤 APRUEBA test-cases
                                                                │
                                         [7 xray-publisher] (simulación → 👤 confirma → --apply) ─► Xray/Jira
```
👤 = aprobación humana registrada con `python3 tools/history.py approve <ID> <etapa> --by <nombre>`.

## Compuertas (las aplica `history.py gate <ID> --for <etapa>`)
| Etapa | Requiere | Salida |
|---|---|---|
| `spec` | análisis READY y 0 preguntas bloqueantes | `specs/<ID>/{requirements,design,tasks}.md`, `review.md` |
| `qa-plan` | `spec` aprobada y vigente | `specs/<ID>/qa-strategy.md`, `qa-review.md` |
| `test-cases` | `qa-plan` aprobada y vigente | `testcases/<ID>/cases.json`, `review.md` |
| `publish` | `test-cases` aprobada y vigente | claves en Xray (`testcases/<ID>/published.json`) |

**Una aprobación caduca** si cambia la HU o cambia el artefacto aprobado: hay que revisar y aprobar de nuevo. Eso impide publicar casos distintos a los que el QA revisó.

## Invocación (ejemplos)
- "Analiza la HU NOVUS-142" → `hu-analyst`
- "Genera la spec" → `spec-writer` · "Revisa la spec" → `spec-reviewer`
- "Define la estrategia de QA" → `qa-strategist` · "Revisa el plan de QA" → `qa-reviewer` (qa-plan)
- "Diseña los casos y la data" → `test-case-designer` · "Revisa los casos" → `qa-reviewer` (test-cases)
- "Publica los casos en Xray" → `xray-publisher` (pregunta formato Manual/Gherkin)
- Los agentes nunca aprueban por el humano ni publican sin su confirmación.
