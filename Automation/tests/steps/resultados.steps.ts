import { DataTable } from 'playwright-bdd';
import { Given, When, Then } from '../fixtures/fixture';
import { ArticuloIa, EstadoIa, EstadoServicio, ServiciosExternosStub } from '../support/mocks/servicios-externos.stub';

const lista = (texto: string) => texto.split(',').map((x) => x.trim()).filter(Boolean);

// ---------- Configuración de servicios externos (stub) ----------
Given('que la IA devuelve artículos con similitud promedio {string}', async ({ serviciosExternosStub }, promedios: string) => {
    await serviciosExternosStub.configurar({
        articulos: ServiciosExternosStub.articulosConPromedios(lista(promedios).map(Number)),
    });
});

Given('que la IA responde correctamente con la lista de artículos vacía', async ({ serviciosExternosStub }) => {
    await serviciosExternosStub.configurar({ ia: 'ok', articulos: [] });
});

Given('que la IA devuelve un artículo con similitud título {float}, concepto {float} y caso de uso {float}',
    async ({ serviciosExternosStub }, titulo: number, concepto: number, casoUso: number) => {
        await serviciosExternosStub.configurar({ articulos: [{ titulo, concepto, casoUso }] });
    });

Given('que la IA devuelve los artículos:', async ({ serviciosExternosStub }, tabla: DataTable) => {
    const articulos: ArticuloIa[] = tabla.hashes().map((f) => ({
        scopusId: f.scopusId,
        titulo: Number(f.titulo),
        concepto: Number(f.concepto),
        casoUso: Number(f.casoUso),
    }));
    await serviciosExternosStub.configurar({ articulos });
});

const FALLAS: Record<string, EstadoServicio> = { 'timeout': 'timeout', 'error 5xx': '5xx', 'HTTP 429': '429' };
Given('que {string} responde con {string}', async ({ serviciosExternosStub }, servicio: string, falla: string) => {
    const estado = FALLAS[falla];
    if (!estado) throw new Error(`Falla no soportada: ${falla}`);
    if (servicio === 'la API de Scopus') await serviciosExternosStub.configurar({ scopus: estado });
    else if (servicio === 'el modelo de IA') await serviciosExternosStub.configurar({ ia: estado });
    else throw new Error(`Servicio no soportado: ${servicio}`);
});

const INVALIDAS: Record<string, EstadoIa> = {
    'cuerpo vacío': 'vacia',
    'cuerpo mal formado': 'malformada',
    'cuerpo sin la estructura de artículos esperada': 'sinEstructura',
};
Given('que la IA responde HTTP 200 con {string}', async ({ serviciosExternosStub }, respuesta: string) => {
    const estado = INVALIDAS[respuesta];
    if (!estado) throw new Error(`Respuesta de IA no soportada: ${respuesta}`);
    await serviciosExternosStub.configurar({ ia: estado });
});

// ---------- Acciones ----------
When('presiona "Ver más coincidencias"', async ({ resultadosPage }) => {
    await resultadosPage.verMasCoincidencias();
});

// ---------- Validaciones ----------
Then('se listan {int} artículos', async ({ resultadosPage }, cantidad: number) => {
    await resultadosPage.validarCantidad(cantidad);
});

Then('no se lista ningún artículo', async ({ resultadosPage }) => {
    await resultadosPage.validarSinArticulos();
});

Then('no se muestran artículos ni casos de uso', async ({ resultadosPage }) => {
    await resultadosPage.validarSinArticulos();
});

Then('los artículos listados siguen el orden de similitud {string}', async ({ resultadosPage }, orden: string) => {
    await resultadosPage.validarOrdenSimilitud(lista(orden));
});

Then('se lista el artículo con similitud {string}', async ({ resultadosPage }, similitud: string) => {
    await resultadosPage.validarSimilitudes([similitud]);
});

Then('se muestra el botón "Ver más coincidencias"', async ({ resultadosPage }) => {
    await resultadosPage.validarVerMasVisible(true);
});

Then('no se muestra el botón "Ver más coincidencias"', async ({ resultadosPage }) => {
    await resultadosPage.validarVerMasVisible(false);
});

Then('se muestra el mensaje {string}', async ({ resultadosPage }, mensaje: string) => {
    await resultadosPage.validarMensajeVisible(mensaje);
});

Then('no se muestra el mensaje {string}', async ({ resultadosPage }, mensaje: string) => {
    await resultadosPage.validarMensajeNoVisible(mensaje);
});

Then('cada artículo muestra identificador de Scopus, título, autores, año, enlace, % de similitud y caso de uso aplicado a {string}',
    async ({ resultadosPage }, especialidad: string) => {
        await resultadosPage.validarEstructuraArticulos(especialidad);
    });

Then('los identificadores de Scopus son {string}', async ({ resultadosPage }, ids: string) => {
    await resultadosPage.validarIdsScopus(lista(ids));
});
