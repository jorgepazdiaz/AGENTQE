---
load: manual
---

# Framework de automatización (base)

- **Ruta del framework (por defecto)**: `Automation/` dentro de este proyecto, copia lista para usar del framework base (dependencias con `cd Automation && npm install`).
- **Ruta alternativa**: el framework original en `/Users/jorgepazdiaz/Projects/ProyectoPlaywright/Julio2026/Proyecto-POM`. Para trabajar allí, exporta `AUTOMATION_REPO=<ruta>` antes de abrir el cliente (lo usa el MCP) e indícaselo al agente.
- **Variables de entorno**: plantilla en `Automation/.env.example`; el QA crea `.env.dev/.qa/.prod` (no se versionan).
- **Stack**: Playwright `@playwright/test` + `playwright-bdd` (Gherkin → `.features-gen/`), TypeScript, POM.
- **Organización: por flujos de negocio, no por HU.** Un flujo (login, búsqueda, exportación…) se reutiliza entre HU; la HU se traza con tags.
  | Capa | Carpeta | Se organiza por |
  |---|---|---|
  | Features | `tests/features/<flujo>/*.feature` | Funcionalidad/flujo; escenarios de varias HU conviven |
  | Steps | `tests/steps/<flujo>.steps.ts` | Flujo; `createBdd(test)` con el `test` de `tests/fixtures/fixture.ts`; solo orquestan |
  | Flows | `tests/flows/<flujo>.flow.ts` (extienden `BaseFlow`) | Acción de negocio que combina varias páginas; sin localizadores |
  | Pages | `tests/pages/<pantalla>.page.ts` (extienden `BasePage`); compartidas en `pages/common/` | Pantalla/componente |
  | API | `tests/api/clients/<recurso>.client.ts` (extienden `BaseClient`), `tests/api/types/` | Recurso |
  | Fixtures | `tests/fixtures/fixture.ts` | Registro de pages, flows y clientes (secciones) |
  | Soporte | `tests/support/` | `environment.ts`, evidencia por paso (`not @api`), proveedores CSV/BD |
  | Mapa | `Automation/flujos.md` | Flujo → feature → flow/steps → pages/clientes → HU |
- **MCP de Playwright**: servidor `playwright-test` (`npx playwright run-test-mcp-server`, ejecutado en la ruta del framework) declarado en `.mcp.json` (Claude) y `.vscode/mcp.json` (Copilot). Sirve para explorar la app y obtener localizadores reales (`qa-automation`) y para depurar/autocorregir (`qa-healer`).
- **Ejecución** (en `Automation/`): `npm test`, `HU=APQ-2 npm run test:hu`, `FLUJO=<flujo> npm run test:flujo`, `npm run test:web|test:api|test:smoke|test:regresion`; ambiente con `ENV=qa`.
- `.features-gen/` lo genera `bddgen`: no se edita ni se versiona; el código fuente está en `tests/`.
- **Nunca** leas, imprimas ni edites `.env*` del framework: si falta una variable, pídesela al QA indicando el nombre.

## Convenciones comunes
- Tags: en la línea `Feature` `@<flujo> @web` o `@<flujo> @api` (se heredan); en cada escenario `@<HU>` (p. ej. `@APQ-2`), `@TC-<HU>-NNN` y `@smoke` / `@regresion` según `automation.md`.
- Archivos: web `features/<flujo>/<funcionalidad>.feature`, API `features/<flujo>/<funcionalidad>.api.feature`.
- Niveles: QA automatiza solo **API** y **UI/E2E** (no Unit).
- **Reutiliza antes de crear**: consulta `Automation/flujos.md` y busca (grep) pages, flows y steps existentes; si el flujo existe, agrega los escenarios de la nueva HU a su feature (con sus tags) en lugar de crear otro.
- Un cambio en una pantalla se corrige una sola vez en su Page Object.
- Un escenario = un caso `TC-…`; el nombre del escenario es el `title` del caso; `given/when/then` del caso se traducen a pasos reutilizables.
- Data desde `cases.json` (`data`): en `Examples` o tablas; nada de datos personales reales.
