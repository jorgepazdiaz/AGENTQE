import { Page } from '@playwright/test';
import { BaseFlow } from './base.flow';
import { ConsultaPage } from '../pages/consulta.page';
import { ResultadosPage } from '../pages/resultados.page';

/** Flujo de negocio: ejecutar una consulta y llegar a resultados (HU APQ-2). */
export class BusquedaFlow extends BaseFlow {
    private readonly consultaPage: ConsultaPage;
    private readonly resultadosPage: ResultadosPage;

    constructor(page: Page) {
        super(page);
        this.consultaPage = new ConsultaPage(page);
        this.resultadosPage = new ResultadosPage(page);
    }

    /** Busca y espera a la pantalla de resultados. */
    async buscarArticulos(tipo: string, consulta: string, resultadoEsperado: string) {
        await this.consultaPage.buscar(tipo, consulta, resultadoEsperado);
        await this.resultadosPage.validarEnResultados();
    }

    /** Busca sin asumir el resultado (validaciones o errores de servicio). */
    async intentarBusqueda(tipo: string, consulta: string, resultadoEsperado: string) {
        await this.consultaPage.buscar(tipo, consulta, resultadoEsperado);
    }
}
