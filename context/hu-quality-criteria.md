---
load: manual
---

# Criterios de calidad de una HU (editable)

## INVEST (puntuar 0–2 cada uno)
Independent · Negotiable · Valuable · Estimable · Small · Testable

## Checklist de ambigüedad
- [ ] Términos vagos: "rápido", "fácil", "adecuado", "etc.", "similar", "algunos", "cuando sea necesario"
- [ ] Actor no definido o genérico ("el usuario")
- [ ] Verbos sin resultado medible ("gestionar", "soportar", "manejar")
- [ ] Reglas de negocio implícitas (cálculos, límites, redondeos, moneda, zona horaria)
- [ ] Flujos alternos / errores no descritos
- [ ] Datos sin formato ni validación (longitud, tipo, obligatoriedad)
- [ ] Permisos / roles no indicados
- [ ] Dependencias externas o de otras HU no declaradas
- [ ] Requisitos no funcionales ausentes (rendimiento, seguridad, accesibilidad, auditoría)
- [ ] Criterios de aceptación ausentes, no verificables o contradictorios
- [ ] Estados y transiciones incompletos
- [ ] Alcance: qué NO incluye

## Severidad de hallazgos
- **Bloqueante**: impide diseñar o probar. Genera pregunta bloqueante.
- **Mayor**: riesgo alto de defecto/retrabajo.
- **Menor**: mejora de redacción.

## Veredicto
- `READY`: sin bloqueantes, INVEST ≥ 9/12, CA verificables.
- `NEEDS_CLARIFICATION`: hay preguntas bloqueantes pero la HU es salvable.
- `NOT_READY`: HU mal formada (sin actor/valor, épica disfrazada, sin CA posibles).
