---
applyTo: "**"
---
<!-- GENERADO por tools/sync_agents.py - editar skills/, agents/ o context/, no este archivo -->

# Producto: AIQE (AI Quality Engineering – Agente de análisis de HU)

## Propósito
Asistir al área de calidad (QA) en el análisis temprano de Historias de Usuario (HU):
detectar ambigüedades, proponer ejemplos de criterios de aceptación, generar preguntas
para el Product Owner (PO), y — cuando la HU está lista — producir una especificación
revisada y el plan de actividades de calidad.

## Principios
1. **Shift-left**: los defectos de requisitos se detectan antes de desarrollar.
2. **Ahorro de tokens**: siempre consultar `history/` antes de analizar (ver `token-policy.md`).
3. **Trazabilidad**: toda pregunta, respuesta, versión y decisión queda registrada.
4. **Humano en el bucle**: el agente propone; el PO y QA Lead deciden.
5. **Personalizable**: criterios, plantillas y agentes viven en archivos editables.

## Usuarios
QA Analyst / QA Lead (operan el flujo), Product Owner (responde preguntas), Dev (consume la spec).

## Personalizar
Edita aquí: nombre del producto/cliente, dominio de negocio, glosario y reglas propias.

- Dominio: _[completar]_
- Glosario: _[completar]_
