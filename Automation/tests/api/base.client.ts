import { APIRequestContext, APIResponse } from '@playwright/test';

type Opciones = Parameters<APIRequestContext['get']>[1];

export class BaseClient {
    constructor(
        protected readonly request: APIRequestContext,
        protected readonly baseUrl: string
    ) {}

    protected get(ruta: string, opciones: Opciones = {}): Promise<APIResponse> {
        return this.request.get(`${this.baseUrl}${ruta}`, opciones);
    }

    protected post(ruta: string, data: unknown, opciones: Opciones = {}): Promise<APIResponse> {
        return this.request.post(`${this.baseUrl}${ruta}`, { ...opciones, data });
    }

    protected put(ruta: string, data: unknown, opciones: Opciones = {}): Promise<APIResponse> {
        return this.request.put(`${this.baseUrl}${ruta}`, { ...opciones, data });
    }

    protected patch(ruta: string, data: unknown, opciones: Opciones = {}): Promise<APIResponse> {
        return this.request.patch(`${this.baseUrl}${ruta}`, { ...opciones, data });
    }

    protected delete(ruta: string, opciones: Opciones = {}): Promise<APIResponse> {
        return this.request.delete(`${this.baseUrl}${ruta}`, opciones);
    }
}
