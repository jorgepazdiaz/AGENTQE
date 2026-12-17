---
mode: agent
description: 'Publica en Jira el Plan de Pruebas con subtareas de estrategia y casos'
---
<!-- GENERADO por tools/sync_agents.py - editar skills/, agents/ o context/, no este archivo -->
Sigue el procedimiento de la skill `skills/publicar-testplan/SKILL.md` (léela).

Publica en Jira el Plan de Pruebas de ${input:id:HU-001} con `tools/testplan.py` (simulación primero). Estrategia a Listo con qa-plan aprobado; casos En curso→Listo con test-cases aprobado; inactivos los `active:false`.
