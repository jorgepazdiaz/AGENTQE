import { DataTable } from 'playwright-bdd';
import { When, Then } from '../fixtures/fixture';

When('accede a la pantalla de consulta', async ({ consultaPage }) => {
    await consultaPage.abrir();
});

When('busca por {string} la consulta {string} con el resultado esperado {string}',
    async ({ busquedaFlow }, tipo: string, consulta: string, esperado: string) => {
        await busquedaFlow.buscarArticulos(tipo, consulta, esperado);
    });

When('intenta buscar por {string} la consulta {string} con el resultado esperado {string}',
    async ({ busquedaFlow }, tipo: string, consulta: string, esperado: string) => {
        await busquedaFlow.intentarBusqueda(tipo, consulta, esperado);
    });

Then('ve los tipos de búsqueda:', async ({ consultaPage }, tabla: DataTable) => {
    await consultaPage.validarTiposDeBusqueda(tabla.raw().map((fila) => fila[0]));
});

Then('ve el mensaje {string} en la consulta', async ({ consultaPage }, mensaje: string) => {
    await consultaPage.validarMensaje(mensaje);
});

Then('el campo {string} queda señalado como obligatorio', async ({ consultaPage }, campo: string) => {
    await consultaPage.validarCampoObligatorio(campo);
});

Then('no se ejecuta la búsqueda', async ({ consultaPage }) => {
    await consultaPage.validarEnConsulta();
});
