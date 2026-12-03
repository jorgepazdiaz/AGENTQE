import { Page } from '@playwright/test';

/**
 * Configura la respuesta de los servicios externos (Scopus, IA, generación del Excel) para un escenario.
 *
 * Modo mock (APQ-2): el mock de Automation/.mock/<HU>/ lee esta configuración de localStorage['apq2.stub'].
 * TODO: confirmar en app real. Con la app real, reemplazar `aplicar()` por la llamada al stub del backend
 * (p. ej. WireMock/endpoint de pruebas); los steps no cambian.
 */
export type ArticuloIa = { scopusId?: string; titulo: number; concepto: number; casoUso: number };
export type EstadoServicio = 'ok' | 'timeout' | '5xx' | '429';
export type EstadoIa = EstadoServicio | 'vacia' | 'malformada' | 'sinEstructura';

export type ConfiguracionServicios = {
    scopus: EstadoServicio;
    ia: EstadoIa;
    articulos: ArticuloIa[];
    exportFalla: boolean;
};

const CLAVE = 'apq2.stub';

export class ServiciosExternosStub {
    private config: ConfiguracionServicios = {
        scopus: 'ok',
        ia: 'ok',
        articulos: ServiciosExternosStub.articulosConPromedios([91.0, 85.5, 77.25]),
        exportFalla: false,
    };

    constructor(private readonly page: Page) {}

    /** Artículos cuyo promedio es el valor dado (los tres componentes iguales). */
    static articulosConPromedios(promedios: number[]): ArticuloIa[] {
        return promedios.map((p) => ({ titulo: p, concepto: p, casoUso: p }));
    }

    async configurar(cambios: Partial<ConfiguracionServicios>) {
        this.config = { ...this.config, ...cambios };
        await this.aplicar();
    }

    private async aplicar() {
        const valor = JSON.stringify(this.config);
        await this.page.addInitScript(([clave, v]) => localStorage.setItem(clave, v), [CLAVE, valor]);
        if (this.page.url().startsWith('http')) {
            await this.page.evaluate(([clave, v]) => localStorage.setItem(clave, v), [CLAVE, valor]);
        }
    }
}
