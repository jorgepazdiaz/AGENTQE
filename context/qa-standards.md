---
load: manual
---

# Estándares de calidad (editable)

## Gherkin
- Idioma: español (`# language: es`, `Dado/Cuando/Entonces`).
- Un escenario = un comportamiento. Máx. 6 pasos.
- Usar `Esquema del escenario` para variaciones de datos.
- Cobertura mínima por CA: camino feliz, validaciones, límites, error, permisos.

## EARS (requisitos)
- Ubicuo: *El sistema deberá …*
- Evento: *Cuando <evento>, el sistema deberá …*
- Estado: *Mientras <estado>, el sistema deberá …*
- No deseado: *Si <condición>, entonces el sistema deberá …*
- Opcional: *Donde <característica>, el sistema deberá …*

## Técnicas de prueba a considerar
Partición de equivalencia · Valores límite · Tabla de decisión · Transición de estados · Pruebas basadas en riesgo · Exploratoria

## Tipos de prueba a evaluar por HU
Funcional · Regresión · API · Datos · Seguridad · Rendimiento · Accesibilidad · Usabilidad · Compatibilidad · Auditoría/logs

## Definición de Listo para QA (DoR-QA)
CA verificables · datos de prueba definidos · ambiente identificado · dependencias resueltas.

## Definición de Terminado (DoD-QA)
Casos ejecutados · defectos críticos/altos cerrados · regresión OK · evidencias adjuntas.
