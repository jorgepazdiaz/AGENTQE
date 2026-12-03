import { readFileSync } from 'fs';
import path from 'path';
import { parse } from 'csv-parse/sync';
import { RegistroFormulario } from './registro.types';

const CARPETA_DATOS = path.resolve(process.cwd(), 'tests/resources/data');

export class CsvDataProvider {
    obtenerRegistroPorNombre(nombreArchivo: string, nombre: string): RegistroFormulario {
        const rutaArchivo = path.join(CARPETA_DATOS, nombreArchivo);
        const contenido = readFileSync(rutaArchivo, 'utf-8');

        const registros = parse(contenido, {
            columns: true,
            skip_empty_lines: true,
            trim: true,
        }) as RegistroFormulario[];

        const registro = registros.find((fila) => fila.nombre === nombre);
        if (!registro) {
            throw new Error(
                `No se encontró el registro "${nombre}" en el archivo CSV "${nombreArchivo}".`
            );
        }

        return registro;
    }
}
