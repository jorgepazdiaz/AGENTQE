---
applyTo: "**"
---
<!-- GENERADO por tools/sync_agents.py - editar agents/ o context/, no este archivo -->

# Flujo de trabajo (orquestación)

```
HU (backlog/) ─► [1 hu-analyst] ─► ¿READY y sin preguntas bloqueantes? ──no──► Preguntas al PO
      ▲                 │                                                         │
      │                 └─ consulta/guarda historial                              │
      └──────── HU corregida + respuestas (history.py answer) ◄───────────────────┘
                                   │ sí (gate exit 0)
                                   ▼
                        [2 spec-writer] ─► [3 spec-reviewer] ─► ¿APPROVED? ──no──► vuelve a 2 (máx. 2 iteraciones)
                                                                    │ sí
                                                                    ▼
                                                            [4 qa-planner] ─► qa-tasks.md
```

## Compuertas
| Paso | Entrada | Salida | Compuerta |
|------|---------|--------|-----------|
| 1 hu-analyst | `backlog/<ID>.md` | `history/<ID>/vNNN.analysis.md` + preguntas | veredicto `READY` y 0 preguntas bloqueantes abiertas |
| 2 spec-writer | análisis + HU | `specs/<ID>/{requirements,design,tasks}.md` | `history.py gate <ID>` = 0 |
| 3 spec-reviewer | spec | `specs/<ID>/review.md` | veredicto `APPROVED` |
| 4 qa-planner | spec aprobada | `specs/<ID>/qa-tasks.md` | — |

## Invocación (ejemplos)
- "Analiza la HU backlog/HU-001.md"  → agente `hu-analyst`
- "Genera la spec de HU-001"         → `spec-writer` (verifica gate)
- "Revisa la spec de HU-001"         → `spec-reviewer`
- "Planifica QA de HU-001"           → `qa-planner`
- "Ejecuta el flujo completo de HU-001" → encadena 1→4 respetando compuertas, deteniéndose ante preguntas bloqueantes.
