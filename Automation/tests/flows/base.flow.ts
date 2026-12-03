import { Page } from '@playwright/test';

/**
 * Flujo de negocio: combina varias páginas (y/o clientes de API) en una acción reutilizable
 * entre HU, p. ej. `iniciarSesionComoEstudiante()` o `buscarArticulos()`.
 * Los steps llaman a flujos o páginas; los flujos no contienen localizadores (eso vive en las páginas).
 */
export abstract class BaseFlow {
    constructor(protected readonly page: Page) {}
}
