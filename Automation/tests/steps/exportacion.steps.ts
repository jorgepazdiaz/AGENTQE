import { expect } from '@playwright/test';
import { Given, When, Then } from '../fixtures/fixture';

// TODO: confirmar en app real: texto literal del error de generación [SUPUESTO S12, S14]
const MENSAJE_ERROR_EXCEL = 'No se pudo generar el archivo';

When('elige "Exportar a Excel"', async ({ exportacionFlow, $testInfo }) => {
    await exportacionFlow.exportarRespuesta(MENSAJE_ERROR_EXCEL, $testInfo.outputDir);
});

Then('descarga un archivo .xlsx', async ({ exportacionFlow }) => {
    expect(exportacionFlow.cantidadDescargas).toBe(1);
    expect(exportacionFlow.nombreArchivo).toMatch(/\.xlsx$/);
});

Then('el archivo contiene las columnas {string}', async ({ exportacionFlow }, columnas: string) => {
    const [encabezado] = exportacionFlow.leerFilas();
    expect(encabezado).toEqual(columnas.split(',').map((c) => c.trim()));
});

Then('el archivo contiene {int} filas de datos con los mismos valores mostrados en pantalla',
    async ({ exportacionFlow, resultadosPage }, cantidad: number) => {
        const [, ...datos] = exportacionFlow.leerFilas();
        const enPantalla = await resultadosPage.leerArticulos();
        expect(datos).toHaveLength(cantidad);
        expect(datos).toEqual(enPantalla.map((a) => [a.titulo, a.autores, a.anio, a.enlace, a.similitud, a.casoUso]));
    });

Then('ve el mensaje de error de exportación {string}', async ({ resultadosPage }, mensaje: string) => {
    await resultadosPage.esperarAlerta(mensaje);
});

Then('no se descarga ningún archivo', async ({ exportacionFlow }) => {
    expect(exportacionFlow.cantidadDescargas).toBe(0);
});

Given('la generación del Excel está forzada a fallar', async ({ serviciosExternosStub }) => {
    await serviciosExternosStub.configurar({ exportFalla: true });
});
