import fs from 'fs';
import zlib from 'zlib';

/**
 * Lector mínimo de .xlsx (zip con entradas sin comprimir o deflate) para validar exportaciones.
 * Devuelve las filas de la primera hoja como texto. Soporta cadenas inline, compartidas y valores.
 */
export function leerXlsx(ruta: string): string[][] {
    const zip = fs.readFileSync(ruta);
    const entradas = leerZip(zip);
    const hoja = entradas.get('xl/worksheets/sheet1.xml');
    if (!hoja) throw new Error(`El archivo ${ruta} no contiene xl/worksheets/sheet1.xml`);
    const compartidas = [...(entradas.get('xl/sharedStrings.xml') ?? '').matchAll(/<si>([\s\S]*?)<\/si>/g)]
        .map((m) => textoDe(m[1]));
    const filas: string[][] = [];
    for (const fila of hoja.matchAll(/<row[^>]*>([\s\S]*?)<\/row>/g)) {
        const celdas: string[] = [];
        for (const c of fila[1].matchAll(/<c ([^>]*?)(?:\/>|>([\s\S]*?)<\/c>)/g)) {
            const atributos = c[1];
            const contenido = c[2] ?? '';
            const ref = /r="([A-Z]+)\d+"/.exec(atributos)?.[1] ?? '';
            const indice = ref ? indiceColumna(ref) : celdas.length;
            const tipo = /t="(\w+)"/.exec(atributos)?.[1];
            const v = /<v>([\s\S]*?)<\/v>/.exec(contenido)?.[1] ?? '';
            celdas[indice] = tipo === 'inlineStr' ? textoDe(contenido) : tipo === 's' ? compartidas[Number(v)] ?? '' : decodificar(v);
        }
        filas.push(Array.from(celdas, (x) => x ?? ''));
    }
    return filas;
}

function leerZip(buf: Buffer): Map<string, string> {
    let eocd = buf.length - 22;
    while (eocd >= 0 && buf.readUInt32LE(eocd) !== 0x06054b50) eocd--;
    if (eocd < 0) throw new Error('No es un archivo zip/xlsx válido');
    const total = buf.readUInt16LE(eocd + 10);
    let p = buf.readUInt32LE(eocd + 16);
    const salida = new Map<string, string>();
    for (let i = 0; i < total; i++) {
        const metodo = buf.readUInt16LE(p + 10);
        const tamComprimido = buf.readUInt32LE(p + 20);
        const largoNombre = buf.readUInt16LE(p + 28);
        const largoExtra = buf.readUInt16LE(p + 30);
        const largoComentario = buf.readUInt16LE(p + 32);
        const offsetLocal = buf.readUInt32LE(p + 42);
        const nombre = buf.toString('utf8', p + 46, p + 46 + largoNombre);
        const inicio = offsetLocal + 30 + buf.readUInt16LE(offsetLocal + 26) + buf.readUInt16LE(offsetLocal + 28);
        const datos = buf.subarray(inicio, inicio + tamComprimido);
        const plano = metodo === 0 ? datos : zlib.inflateRawSync(datos);
        salida.set(nombre, plano.toString('utf8'));
        p += 46 + largoNombre + largoExtra + largoComentario;
    }
    return salida;
}

function textoDe(xml: string): string {
    return decodificar([...xml.matchAll(/<t[^>]*>([\s\S]*?)<\/t>/g)].map((m) => m[1]).join(''));
}

function decodificar(s: string): string {
    return s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&amp;/g, '&');
}

function indiceColumna(letras: string): number {
    return [...letras].reduce((n, l) => n * 26 + (l.charCodeAt(0) - 64), 0) - 1;
}
