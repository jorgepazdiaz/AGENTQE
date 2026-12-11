---
mode: agent
description: 'Publica en Jira el Plan de Pruebas con subtareas de estrategia y casos'
---
<!-- GENERADO por tools/sync_agents.py - editar agents/ o context/, no este archivo -->
Actúa con el rol definido en `.github/agents/testplan-publisher.agent.md`.

Publica en Jira el Plan de Pruebas de ${input:id:HU-001} con `tools/testplan.py` (simulación primero). Estrategia a Listo con qa-plan aprobado; casos En curso→Listo con test-cases aprobado; inactivos los `active:false`.
