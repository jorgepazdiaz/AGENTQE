# language: es
@resultados @web
Característica: Resultados de artículos coincidentes
  Como estudiante autenticado
  Quiero ver los artículos que coinciden con mi idea
  Para revisar su similitud y su caso de uso en mi especialidad
  # Modo mock: Scopus y la IA se simulan con ServiciosExternosStub (pendiente app real).

  Antecedentes:
    Dado que el estudiante "ana.prueba@utec.edu.pe" con contraseña "Qa7xK2m9" ha iniciado sesión

  @APQ-2 @TC-APQ-2-020 @smoke @regresion
  Escenario: Estructura de cada artículo del resultado
    Dado que la IA devuelve los artículos:
      | scopusId        | titulo | concepto | casoUso |
      | SCOPUS-TEST-001 | 90     | 84       | 78      |
      | SCOPUS-TEST-002 | 87     | 80       | 73      |
      | SCOPUS-TEST-003 | 84     | 76       | 68      |
    Cuando busca por "Palabras clave" la consulta "detección de fraude machine learning" con el resultado esperado "casos aplicados en banca"
    Entonces se listan 3 artículos
    Y los identificadores de Scopus son "SCOPUS-TEST-001, SCOPUS-TEST-002, SCOPUS-TEST-003"
    Y cada artículo muestra identificador de Scopus, título, autores, año, enlace, % de similitud y caso de uso aplicado a "Ciencia de Datos"

  # Complemento UI/E2E (solo presentación): el cálculo del promedio/umbral lo valida API contra backend real.
  @APQ-2 @TC-APQ-2-022 @regresion
  Escenario: Coincidencia con similitudes 60/60/60 → coincidente
    Dado que la IA devuelve un artículo con similitud título 60, concepto 60 y caso de uso 60
    Cuando busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces se listan 1 artículos
    Y se lista el artículo con similitud "60.00%"

  @APQ-2 @TC-APQ-2-027 @regresion
  Escenario: Coincidencia con similitudes 50/50/50 → no coincidente
    Dado que la IA devuelve un artículo con similitud título 50, concepto 50 y caso de uso 50
    Cuando busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces no se lista ningún artículo

  # [SUPUESTO S3] redondeo a 2 decimales
  @APQ-2 @TC-APQ-2-066 @regresion
  Escenario: Coincidencia con similitudes 50/50/50.01 → coincidente
    Dado que la IA devuelve un artículo con similitud título 50, concepto 50 y caso de uso 50.01
    Cuando busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces se listan 1 artículos
    Y se lista el artículo con similitud "50.00%"

  @APQ-2 @TC-APQ-2-034 @regresion
  Escenario: Resultados con 0 coincidencias: IA responde bien con lista de artículos vacía
    Dado que la IA responde correctamente con la lista de artículos vacía
    Cuando busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces no se lista ningún artículo
    Y se muestra el mensaje "No hay una idea relacionada"
    Y no se muestra el mensaje "Error de conflicto en respuesta"

  # Aviso de máximo: [SUPUESTO S12] texto literal pendiente del PO
  @APQ-2 @TC-APQ-2-035 @regresion
  Escenario: Resultados con 1 coincidencia
    Dado que la IA devuelve artículos con similitud promedio "91.0"
    Cuando busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces se listan 1 artículos
    Y se muestra el mensaje "Este es el máximo de artículos coincidentes"

  @APQ-2 @TC-APQ-2-036 @regresion
  Escenario: Resultados con 2 coincidencias
    Dado que la IA devuelve artículos con similitud promedio "77.25, 91.0"
    Cuando busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces se listan 2 artículos
    Y los artículos listados siguen el orden de similitud "91.00%, 77.25%"
    Y se muestra el mensaje "Este es el máximo de artículos coincidentes"

  @APQ-2 @TC-APQ-2-037 @regresion
  Escenario: Resultados con 4 coincidencias
    Dado que la IA devuelve artículos con similitud promedio "91.0, 77.25, 85.5, 64.8"
    Cuando busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces se listan 4 artículos
    Y los artículos listados siguen el orden de similitud "91.00%, 85.50%, 77.25%, 64.80%"
    Y se muestra el mensaje "Este es el máximo de artículos coincidentes"

  @APQ-2 @TC-APQ-2-038 @regresion
  Escenario: Resultados con 5 coincidencias
    Dado que la IA devuelve artículos con similitud promedio "91.0, 77.25, 85.5, 64.8, 70.1"
    Cuando busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces se listan 5 artículos
    Y los artículos listados siguen el orden de similitud "91.00%, 85.50%, 77.25%, 70.10%, 64.80%"
    Y no se muestra el botón "Ver más coincidencias"

  @APQ-2 @TC-APQ-2-039 @smoke @regresion
  Escenario: Resultados con 6 coincidencias
    Dado que la IA devuelve artículos con similitud promedio "91.0, 77.25, 85.5, 64.8, 70.1, 58.35"
    Cuando busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces se listan 5 artículos
    Y los artículos listados siguen el orden de similitud "91.00%, 85.50%, 77.25%, 70.10%, 64.80%"
    Y se muestra el botón "Ver más coincidencias"

  @APQ-2 @TC-APQ-2-040 @regresion
  Escenario: Resultados con 15 coincidencias
    Dado que la IA devuelve artículos con similitud promedio "91.0, 77.25, 85.5, 64.8, 70.1, 58.35, 53.2, 55.0, 51.9, 52.75, 50.6, 51.4, 50.3, 50.45, 50.05"
    Cuando busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces se listan 5 artículos
    Y los artículos listados siguen el orden de similitud "91.00%, 85.50%, 77.25%, 70.10%, 64.80%"
    Y se muestra el botón "Ver más coincidencias"

  # [SUPUESTO S4] bloques de 5
  @APQ-2 @TC-APQ-2-041 @smoke @regresion
  Escenario: Ver más coincidencias carga bloques de 5 hasta agotar (12)
    Dado que la IA devuelve artículos con similitud promedio "91.0, 77.25, 85.5, 64.8, 70.1, 58.35, 53.2, 55.0, 51.9, 52.75, 50.6, 51.4"
    Y busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Y se listan 5 artículos
    Cuando presiona "Ver más coincidencias"
    Entonces se listan 10 artículos
    Y se muestra el botón "Ver más coincidencias"
    Cuando presiona "Ver más coincidencias"
    Entonces se listan 12 artículos
    Y no se muestra el botón "Ver más coincidencias"
    Y los artículos listados siguen el orden de similitud "91.00%, 85.50%, 77.25%, 70.10%, 64.80%, 58.35%, 55.00%, 53.20%, 52.75%, 51.90%, 51.40%, 50.60%"

  @APQ-2 @TC-APQ-2-067 @regresion
  Escenario: Ver más coincidencias con 11 coincidencias (5 → 10 → 11)
    Dado que la IA devuelve artículos con similitud promedio "91.0, 77.25, 85.5, 64.8, 70.1, 58.35, 53.2, 55.0, 51.9, 52.75, 50.6"
    Y busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Y se listan 5 artículos
    Cuando presiona "Ver más coincidencias"
    Entonces se listan 10 artículos
    Y se muestra el botón "Ver más coincidencias"
    Cuando presiona "Ver más coincidencias"
    Entonces se listan 11 artículos
    Y no se muestra el botón "Ver más coincidencias"
    Y los artículos listados siguen el orden de similitud "91.00%, 85.50%, 77.25%, 70.10%, 64.80%, 58.35%, 55.00%, 53.20%, 52.75%, 51.90%, 50.60%"

  @APQ-2 @TC-APQ-2-060 @regresion
  Escenario: No hay una idea relacionada: IA responde bien pero ningún artículo supera el umbral
    Dado que la IA devuelve los artículos:
      | scopusId        | titulo | concepto | casoUso |
      | SCOPUS-TEST-001 | 50     | 40       | 30      |
      | SCOPUS-TEST-002 | 10     | 50       | 20      |
      | SCOPUS-TEST-003 | 0      | 0        | 49.99   |
    Cuando busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces no se lista ningún artículo
    Y se muestra el mensaje "No hay una idea relacionada"
    Y no se muestra el mensaje "Error de conflicto en respuesta"

  # Servicio no disponible: [SUPUESTO S12] texto literal pendiente del PO
  @APQ-2 @TC-APQ-2-045 @regresion
  Escenario: La API de Scopus no responde (timeout)
    Dado que "la API de Scopus" responde con "timeout"
    Cuando intenta buscar por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces ve el mensaje "El servicio no está disponible" en la consulta
    Y no se muestran artículos ni casos de uso

  @APQ-2 @TC-APQ-2-046 @regresion
  Escenario: La API de Scopus no responde (error 5xx)
    Dado que "la API de Scopus" responde con "error 5xx"
    Cuando intenta buscar por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces ve el mensaje "El servicio no está disponible" en la consulta
    Y no se muestran artículos ni casos de uso

  @APQ-2 @TC-APQ-2-047 @regresion
  Escenario: El modelo de IA no responde (timeout)
    Dado que "el modelo de IA" responde con "timeout"
    Cuando intenta buscar por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces ve el mensaje "El servicio no está disponible" en la consulta
    Y no se muestran artículos ni casos de uso

  @APQ-2 @TC-APQ-2-048 @regresion
  Escenario: El modelo de IA no responde (error 5xx)
    Dado que "el modelo de IA" responde con "error 5xx"
    Cuando intenta buscar por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces ve el mensaje "El servicio no está disponible" en la consulta
    Y no se muestran artículos ni casos de uso

  @APQ-2 @TC-APQ-2-061 @regresion
  Escenario: Cuota agotada (HTTP 429) en la API de Scopus
    Dado que "la API de Scopus" responde con "HTTP 429"
    Cuando intenta buscar por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces ve el mensaje "Sus créditos de consulta se han agotado, consulte con la administración." en la consulta
    Y no se muestran artículos ni casos de uso

  @APQ-2 @TC-APQ-2-062 @regresion
  Escenario: Cuota agotada (HTTP 429) en el modelo de IA
    Dado que "el modelo de IA" responde con "HTTP 429"
    Cuando intenta buscar por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces ve el mensaje "Sus créditos de consulta se han agotado, consulte con la administración." en la consulta
    Y no se muestran artículos ni casos de uso

  @APQ-2 @TC-APQ-2-063 @regresion
  Escenario: Error de conflicto: respuesta de la IA vacía
    Dado que la IA responde HTTP 200 con "cuerpo vacío"
    Cuando intenta buscar por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces ve el mensaje "Error de conflicto en respuesta" en la consulta
    Y no se muestran artículos ni casos de uso
    Y no se muestra el mensaje "No hay una idea relacionada"

  @APQ-2 @TC-APQ-2-064 @regresion
  Escenario: Error de conflicto: respuesta de la IA mal formada (JSON inválido)
    Dado que la IA responde HTTP 200 con "cuerpo mal formado"
    Cuando intenta buscar por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces ve el mensaje "Error de conflicto en respuesta" en la consulta
    Y no se muestran artículos ni casos de uso
    Y no se muestra el mensaje "No hay una idea relacionada"

  @APQ-2 @TC-APQ-2-065 @regresion
  Escenario: Error de conflicto: respuesta de la IA sin la estructura de artículos esperada
    Dado que la IA responde HTTP 200 con "cuerpo sin la estructura de artículos esperada"
    Cuando intenta buscar por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Entonces ve el mensaje "Error de conflicto en respuesta" en la consulta
    Y no se muestran artículos ni casos de uso
    Y no se muestra el mensaje "No hay una idea relacionada"
