# Mapa de flujos automatizados

Lo mantiene `qa-automation` (y `qa-healer` si cambia algo). Antes de automatizar, búscalo aquí para reutilizar.

| Flujo (tag) | Feature(s) | Flow / steps | Pages / clientes | HU que lo usan |
|---|---|---|---|---|
| autenticacion (`@autenticacion`) | `tests/features/autenticacion/login.feature` | `tests/flows/autenticacion.flow.ts` · `tests/steps/autenticacion.steps.ts` | `LoginPage`, `ConsultaPage` | APQ-2 (web, mock) |
| busqueda (`@busqueda`) | `tests/features/busqueda/consulta.feature` | `tests/flows/busqueda.flow.ts` · `tests/steps/busqueda.steps.ts` | `ConsultaPage`, `ResultadosPage` | APQ-2 (web, mock) |
| resultados (`@resultados`) | `tests/features/resultados/resultados.feature` | `tests/flows/busqueda.flow.ts` · `tests/steps/resultados.steps.ts` | `ResultadosPage`, `ConsultaPage`; stub `tests/support/mocks/servicios-externos.stub.ts` | APQ-2 (web, mock) |
| exportacion (`@exportacion`) | `tests/features/exportacion/exportar-excel.feature` | `tests/flows/exportacion.flow.ts` · `tests/steps/exportacion.steps.ts` | `ResultadosPage`; lector `tests/support/data/xlsx.reader.ts` | APQ-2 (web, mock) |

Notas:
- `ServiciosExternosStub` (fixture `serviciosExternosStub`) fija las respuestas de Scopus, IA y generación del Excel. En modo mock escribe `localStorage['apq2.stub']`; con la app real hay que reimplementar solo `aplicar()` contra el stub del backend (WireMock o endpoint de pruebas).
- Paso compartido entre flujos: `Dado que el estudiante "<correo>" con contraseña "<clave>" ha iniciado sesión` (autenticacion.steps.ts).
