import dotenv from 'dotenv';
import path from 'path';

export type NombreAmbiente = 'dev' | 'qa' | 'prod';

const raiz = path.resolve(__dirname, '../..');
const nombreAmbiente = (process.env.ENV as NombreAmbiente) || 'dev';

dotenv.config({ path: path.resolve(raiz, `.env.${nombreAmbiente}`) });
dotenv.config({ path: path.resolve(raiz, '.env'), override: false });

function requerirVariable(nombre: string): string {
    const valor = process.env[nombre];
    if (!valor) {
        throw new Error(
            `Falta la variable de entorno "${nombre}" para el ambiente "${nombreAmbiente}". ` +
            `Revisa el archivo .env.${nombreAmbiente}.`
        );
    }
    return valor;
}

export const environment = {
    nombre: nombreAmbiente,
    baseUrl: requerirVariable('BASE_URL'),
    dbPath: requerirVariable('DB_PATH'),
    // Opcional: solo lo usan los escenarios @api (skill automation-api).
    apiBaseUrl: process.env.API_BASE_URL ?? '',
};
