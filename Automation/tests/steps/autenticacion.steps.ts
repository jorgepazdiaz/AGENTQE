import { Given, When, Then } from '../fixtures/fixture';

Given('que el estudiante abre la pantalla de login', async ({ loginPage }) => {
    await loginPage.abrir();
});

Given('que el estudiante {string} con contraseña {string} ha iniciado sesión',
    async ({ autenticacionFlow }, correo: string, contrasena: string) => {
        await autenticacionFlow.iniciarSesionComoEstudiante(correo, contrasena);
    });

When('ingresa el correo {string} y la contraseña {string}', async ({ loginPage }, correo: string, contrasena: string) => {
    await loginPage.iniciarSesion(correo, contrasena);
});

Then('accede a la plataforma', async ({ consultaPage }) => {
    await consultaPage.validarEnConsulta();
});

Then('se muestra {string} como su especialidad', async ({ consultaPage }, especialidad: string) => {
    await consultaPage.validarEspecialidad(especialidad);
});

Then('permanece en la pantalla de login', async ({ loginPage }) => {
    await loginPage.validarEnLogin();
});

Then('ve el mensaje de login {string}', async ({ loginPage }, mensaje: string) => {
    await loginPage.validarMensaje(mensaje);
});
