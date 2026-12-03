# language: es
@exportacion @web
Característica: Exportar la respuesta a Excel
  Como estudiante autenticado
  Quiero exportar los artículos coincidentes a Excel
  Para trabajar con ellos fuera de la plataforma
  # Columnas: [SUPUESTO S5]. Modo mock: el contenido del archivo lo genera el mock (pendiente app real).

  Antecedentes:
    Dado que el estudiante "ana.prueba@utec.edu.pe" con contraseña "Qa7xK2m9" ha iniciado sesión

  @APQ-2 @TC-APQ-2-042 @smoke @regresion
  Escenario: Exportar respuesta con 3 artículos a Excel
    Dado que la IA devuelve artículos con similitud promedio "91.0, 85.5, 77.25"
    Y busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Cuando elige "Exportar a Excel"
    Entonces descarga un archivo .xlsx
    Y el archivo contiene las columnas "Título, Autores, Año, Enlace, % similitud, Caso de uso"
    Y el archivo contiene 3 filas de datos con los mismos valores mostrados en pantalla

  @APQ-2 @TC-APQ-2-043 @regresion
  Escenario: Exportar respuesta con 1 artículo a Excel
    Dado que la IA devuelve artículos con similitud promedio "91.0"
    Y busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Cuando elige "Exportar a Excel"
    Entonces descarga un archivo .xlsx
    Y el archivo contiene 1 filas de datos con los mismos valores mostrados en pantalla

  # [SUPUESTO S12, S14] texto literal del error pendiente del PO
  @APQ-2 @TC-APQ-2-044 @regresion
  Escenario: Error al generar el Excel no descarga archivo parcial
    Dado que la IA devuelve artículos con similitud promedio "91.0, 85.5"
    Y la generación del Excel está forzada a fallar
    Y busca por "Palabras clave" la consulta "detección de fraude" con el resultado esperado "casos en banca"
    Cuando elige "Exportar a Excel"
    Entonces ve el mensaje de error de exportación "No se pudo generar el archivo"
    Y no se descarga ningún archivo
