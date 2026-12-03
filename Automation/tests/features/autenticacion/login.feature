# language: es
@autenticacion @web
Característica: Inicio de sesión del estudiante con correo institucional
  Como estudiante de postgrado
  Quiero ingresar con mi correo institucional
  Para consultar artículos según mi especialidad

  Antecedentes:
    Dado que el estudiante abre la pantalla de login

  @APQ-2 @TC-APQ-2-001 @smoke @regresion
  Escenario: Login exitoso de estudiante registrado con especialidad
    Cuando ingresa el correo "ana.prueba@utec.edu.pe" y la contraseña "Qa7xK2m9"
    Entonces accede a la plataforma
    Y se muestra "Ciencia de Datos" como su especialidad

  # [SUPUESTO S12] texto literal pendiente del PO
  @APQ-2 @TC-APQ-2-003 @smoke @regresion
  Escenario: Login fallido con contraseña incorrecta
    Cuando ingresa el correo "ana.prueba@utec.edu.pe" y la contraseña "Incorrecta1"
    Entonces permanece en la pantalla de login
    Y ve el mensaje de login "Asegúrese de tener una cuenta y que la contraseña sea correcta"
