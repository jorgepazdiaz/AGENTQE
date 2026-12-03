import { Locator, Page, expect } from '@playwright/test';
import { BasePage } from './base.page';

export type ArticuloMostrado = {
    scopusId: string;
    titulo: string;
    autores: string;
    anio: string;
    enlace: string;
    similitud: string;
    casoUso: string;
};

/** P3 · Resultados (specs/APQ-2/screens.md). */
export class ResultadosPage extends BasePage {
    constructor(page: Page) {
        super(page);
    }

    // ---------- Localizadores ----------
    // TODO: confirmar en app real (localizadores obtenidos del mock basado en wireframes.html)
    private lista() { return this.page.getByRole('list', { name: 'Artículos coincidentes' }); }
    private articulos() { return this.lista().getByRole('article'); }
    private botonVerMas() { return this.page.getByRole('button', { name: 'Ver más coincidencias' }); }
    private botonExportar() { return this.page.getByRole('button', { name: 'Exportar a Excel' }); }
    private mensaje(texto: string) { return this.page.getByText(texto, { exact: false }); }
    private alerta(texto: string) { return this.page.getByRole('alert').filter({ hasText: texto }); }
    private similitudes() { return this.articulos().getByLabel('% de similitud'); }
    private casosDeUso() { return this.page.getByLabel('Caso de uso', { exact: true }); }

    // ---------- Acciones ----------
    async verMasCoincidencias() {
        const antes = await this.articulos().count();
        await this.botonVerMas().click();
        await expect(this.articulos()).not.toHaveCount(antes);
    }

    async pulsarExportar() {
        await this.botonExportar().click();
    }

    async esperarAlerta(texto: string) {
        await expect(this.alerta(texto)).toBeVisible();
    }

    async leerArticulos(): Promise<ArticuloMostrado[]> {
        const resultado: ArticuloMostrado[] = [];
        for (const articulo of await this.articulos().all()) {
            resultado.push(await this.leerArticulo(articulo));
        }
        return resultado;
    }

    private async leerArticulo(articulo: Locator): Promise<ArticuloMostrado> {
        return {
            scopusId: (await articulo.getByLabel('ID Scopus').innerText()).trim(),
            titulo: (await articulo.getByRole('heading', { level: 2 }).innerText()).trim(),
            autores: (await articulo.getByLabel('Autores').innerText()).trim(),
            anio: (await articulo.getByLabel('Año').innerText()).trim(),
            enlace: (await articulo.getByRole('link', { name: 'Ver en Scopus' }).getAttribute('href')) ?? '',
            similitud: (await articulo.getByLabel('% de similitud').innerText()).trim(),
            casoUso: (await articulo.getByLabel('Caso de uso', { exact: true }).innerText()).trim(),
        };
    }

    // ---------- Validaciones ----------
    async validarEnResultados() {
        await expect(this.page).toHaveURL(/#\/resultados$/);
    }

    async validarCantidad(cantidad: number) {
        await expect(this.articulos()).toHaveCount(cantidad);
    }

    async validarOrdenSimilitud(esperado: string[]) {
        const cantidad = await this.articulos().count();
        await expect(this.similitudes()).toHaveText(esperado.slice(0, cantidad));
    }

    async validarSimilitudes(esperado: string[]) {
        await expect(this.similitudes()).toHaveText(esperado);
    }

    async validarEstructuraArticulos(especialidad: string) {
        const articulos = await this.leerArticulos();
        expect(articulos.length).toBeGreaterThan(0);
        for (const a of articulos) {
            expect(a.scopusId, 'identificador de Scopus').not.toBe('');
            expect(a.titulo, 'título').not.toBe('');
            expect(a.autores, 'autores').not.toBe('');
            expect(a.anio, 'año').toMatch(/^\d{4}$/);
            expect(a.enlace, 'enlace').toMatch(/^https?:\/\//);
            expect(a.similitud, '% de similitud (2 decimales)').toMatch(/^\d{1,3}\.\d{2}%$/);
            expect(a.casoUso, 'caso de uso aplicado a la especialidad').toContain(especialidad);
        }
    }

    async validarIdsScopus(ids: string[]) {
        await expect(this.articulos().getByLabel('ID Scopus')).toHaveText(ids);
    }

    async validarVerMasVisible(visible: boolean) {
        if (visible) await expect(this.botonVerMas()).toBeVisible();
        else await expect(this.botonVerMas()).toBeHidden();
    }

    async validarMensajeVisible(texto: string) {
        await expect(this.mensaje(texto)).toBeVisible();
    }

    async validarMensajeNoVisible(texto: string) {
        await expect(this.mensaje(texto)).toBeHidden();
    }

    async validarSinArticulos() {
        await expect(this.articulos()).toHaveCount(0);
        await expect(this.casosDeUso()).toHaveCount(0);
    }
}
