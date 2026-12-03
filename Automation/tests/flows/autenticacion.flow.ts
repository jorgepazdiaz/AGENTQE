import { Page } from '@playwright/test';
import { BaseFlow } from './base.flow';
import { LoginPage } from '../pages/login.page';
import { ConsultaPage } from '../pages/consulta.page';

/** Flujo de negocio: autenticación del estudiante (HU APQ-2). */
export class AutenticacionFlow extends BaseFlow {
    private readonly loginPage: LoginPage;
    private readonly consultaPage: ConsultaPage;

    constructor(page: Page) {
        super(page);
        this.loginPage = new LoginPage(page);
        this.consultaPage = new ConsultaPage(page);
    }

    async iniciarSesionComoEstudiante(correo: string, contrasena: string) {
        await this.loginPage.abrir();
        await this.loginPage.iniciarSesion(correo, contrasena);
        await this.consultaPage.validarEnConsulta();
    }
}
