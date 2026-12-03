import { Page, expect } from '@playwright/test';
import { BasePage } from './base.page';
import { environment } from '../support/environment';

/** P1 · Login (specs/APQ-2/screens.md). */
export class LoginPage extends BasePage {
    constructor(page: Page) {
        super(page);
    }

    // ---------- Localizadores ----------
    // TODO: confirmar en app real (localizadores obtenidos del mock basado en wireframes.html)
    private campoCorreo() { return this.page.getByLabel('Correo institucional'); }
    private campoContrasena() { return this.page.getByLabel('Contraseña'); }
    private botonIngresar() { return this.page.getByRole('button', { name: 'Ingresar' }); }
    private mensajeError() { return this.page.getByRole('alert'); }

    // ---------- Navegación ----------
    async abrir() {
        await this.ir(`${environment.baseUrl}/#/login`);
        await expect(this.botonIngresar()).toBeVisible();
    }

    // ---------- Acciones ----------
    async iniciarSesion(correo: string, contrasena: string) {
        await this.campoCorreo().fill(correo);
        await this.campoContrasena().fill(contrasena);
        await this.botonIngresar().click();
    }

    // ---------- Validaciones ----------
    async validarEnLogin() {
        await expect(this.page).toHaveURL(/#\/login$/);
        await expect(this.botonIngresar()).toBeVisible();
    }

    async validarMensaje(mensaje: string) {
        await expect(this.mensajeError()).toContainText(mensaje);
    }
}
