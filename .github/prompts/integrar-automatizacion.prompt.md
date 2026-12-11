---
mode: agent
description: 'Revisa el PR e integra la automatización en una rama de integración (nunca main)'
---
<!-- GENERADO por tools/sync_agents.py - editar agents/ o context/, no este archivo -->
Actúa con el rol definido en `.github/agents/automation-integrator.agent.md`.

Revisa el PR de la automatización de ${input:id:HU-001} e intégrala en la rama de integración siguiendo `context/automation.md`. No toques `main`: el pase a PROD es aprobación humana. Simulación primero.
