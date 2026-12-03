import { Page, expect } from '@playwright/test';
import { BasePage } from './base.page';
import { environment } from '../support/environment';

/** P2 · Consulta (specs/APQ-2/screens.md). */
export class ConsultaPage extends BasePage {
    constructor(page: Page) {
        super(page);
    }

    // ---------- Localizadores ----------
    // TODO: confirmar en app real (localizadores obtenidos del mock basado en wireframes.html)
    private titulo() { return this.page.getByRole('heading', { name: 'Nueva consulta' }); }
    private especialidad() { return this.page.getByText(/^Especialidad: /).filter({ visible: true }); }
    private grupoTipoBusqueda() { return this.page.getByRole('group', { name: 'Tipo de búsqueda' }); }
    private tipoBusqueda(tipo: string) { return this.page.getByRole('radio', { name: tipo, exact: true }); }
    private campoConsulta() { return this.page.getByLabel('Consulta', { exact: true }); }
    private campoResultadoEsperado() { return this.page.getByLabel('¿Qué esperas como resultado?'); }
    private botonBuscar() { return this.page.getByRole('button', { name: 'Buscar' }); }
    private alerta(mensaje: string) { return this.page.getByRole('alert').filter({ hasText: mensaje }); }
    private campo(nombre: string) {
        return nombre === 'Consulta' ? this.campoConsulta() : this.campoResultadoEsperado();
    }

    // ---------- Navegación ----------
    async abrir() {
        await this.ir(`${environment.baseUrl}/#/consulta`);
        await this.validarEnConsulta();
    }

    // ---------- Acciones ----------
    async buscar(tipo: string, consulta: string, resultadoEsperado: string) {
        await this.tipoBusqueda(tipo).check();
        await this.campoConsulta().fill(consulta);
        await this.campoResultadoEsperado().fill(resultadoEsperado);
        await this.botonBuscar().click();
    }

    // ---------- Validaciones ----------
    async validarEnConsulta() {
        await expect(this.page).toHaveURL(/#\/consulta$/);
        await expect(this.titulo()).toBeVisible();
    }

    async validarEspecialidad(especialidad: string) {
        await expect(this.especialidad()).toHaveText(`Especialidad: ${especialidad}`);
    }

    async validarTiposDeBusqueda(tipos: string[]) {
        await expect(this.grupoTipoBusqueda().getByRole('radio')).toHaveCount(tipos.length);
        for (const tipo of tipos) {
            await expect(this.tipoBusqueda(tipo)).toBeVisible();
        }
    }

    async validarMensaje(mensaje: string) {
        await expect(this.alerta(mensaje)).toBeVisible();
    }

    async validarCampoObligatorio(nombre: string) {
        await expect(this.campo(nombre)).toHaveAttribute('aria-invalid', 'true');
    }
}
