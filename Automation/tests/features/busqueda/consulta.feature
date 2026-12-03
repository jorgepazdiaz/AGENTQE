# language: es
@busqueda @web
Característica: Consulta de artículos por tipo de búsqueda
  Como estudiante autenticado
  Quiero elegir el tipo de búsqueda y describir mi idea
  Para comparar mi idea con artículos de Scopus

  Antecedentes:
    Dado que el estudiante "ana.prueba@utec.edu.pe" con contraseña "Qa7xK2m9" ha iniciado sesión

  @APQ-2 @TC-APQ-2-013 @smoke @regresion
  Escenario: Se muestran los tres tipos de búsqueda
    Cuando accede a la pantalla de consulta
    Entonces ve los tipos de búsqueda:
      | Palabras clave                  |
      | Pregunta libre                  |
      | Ejemplo aplicado o caso de uso  |

  # Mensajes de campo obligatorio: [SUPUESTO S12] texto literal pendiente del PO
  @APQ-2 @TC-APQ-2-049 @regresion
  Escenario: Validación: consulta vacía
    Cuando intenta buscar por "Palabras clave" la consulta "" con el resultado esperado "casos en banca"
    Entonces ve el mensaje "La consulta es obligatoria" en la consulta
    Y el campo "Consulta" queda señalado como obligatorio
    Y no se ejecuta la búsqueda

  @APQ-2 @TC-APQ-2-050 @regresion
  Escenario: Validación: resultado esperado vacío
    Cuando intenta buscar por "Palabras clave" la consulta "detección de fraude" con el resultado esperado ""
    Entonces ve el mensaje "El resultado esperado es obligatorio" en la consulta
    Y el campo "Resultado esperado" queda señalado como obligatorio
    Y no se ejecuta la búsqueda

  @APQ-2 @TC-APQ-2-051 @regresion
  Escenario: Validación: la consulta y el resultado esperado vacíos
    Cuando intenta buscar por "Palabras clave" la consulta "" con el resultado esperado ""
    Entonces ve el mensaje "La consulta es obligatoria" en la consulta
    Y ve el mensaje "El resultado esperado es obligatorio" en la consulta
    Y el campo "Consulta" queda señalado como obligatorio
    Y el campo "Resultado esperado" queda señalado como obligatorio
    Y no se ejecuta la búsqueda

  @APQ-2 @TC-APQ-2-052 @regresion
  Escenario: Validación: consulta con solo espacios se trata como vacía
    Cuando intenta buscar por "Palabras clave" la consulta "   " con el resultado esperado "casos en banca"
    Entonces ve el mensaje "La consulta es obligatoria" en la consulta
    Y el campo "Consulta" queda señalado como obligatorio
    Y no se ejecuta la búsqueda
