import { Download, Page } from '@playwright/test';
import path from 'path';
import { BaseFlow } from './base.flow';
import { ResultadosPage } from '../pages/resultados.page';
import { leerXlsx } from '../support/data/xlsx.reader';

/** Flujo de negocio: exportar la respuesta a Excel (HU APQ-2). Guarda la descarga del último intento. */
export class ExportacionFlow extends BaseFlow {
    private readonly resultadosPage: ResultadosPage;
    private descargas: Download[] = [];
    private rutaArchivo = '';

    constructor(page: Page) {
        super(page);
        this.resultadosPage = new ResultadosPage(page);
    }

    /** Pulsa "Exportar a Excel" y espera la descarga o el mensaje de error de generación. */
    async exportarRespuesta(mensajeError: string, carpeta: string) {
        this.descargas = [];
        this.rutaArchivo = '';
        const registrar = (d: Download) => this.descargas.push(d);
        this.page.on('download', registrar);
        try {
            const descarga = this.page.waitForEvent('download').catch(() => null);
            const error = this.resultadosPage.esperarAlerta(mensajeError).then(() => null, () => null);
            await this.resultadosPage.pulsarExportar();
            const resultado = await Promise.race([descarga, error]);
            if (resultado) {
                this.rutaArchivo = path.join(carpeta, resultado.suggestedFilename());
                await resultado.saveAs(this.rutaArchivo);
            }
        } finally {
            this.page.off('download', registrar);
        }
    }

    get cantidadDescargas() { return this.descargas.length; }
    get nombreArchivo() { return this.descargas[0]?.suggestedFilename() ?? ''; }

    leerFilas(): string[][] {
        if (!this.rutaArchivo) throw new Error('No se descargó ningún archivo');
        return leerXlsx(this.rutaArchivo);
    }
}
