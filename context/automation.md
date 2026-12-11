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

## Integración y ramas (git) — estándar de configuración
Lo aplica el agente `automation-integrator` tras confirmar la automatización. Las ramas y el PR son del repositorio del framework: este repo por defecto, o el de `AUTOMATION_REPO` si está exportado.
- **Nunca se integra en `main`.** `main` representa **PROD**: solo se promueve a `main` con **aprobación humana explícita del pase a PROD**.
- **Rama de integración**: `qa/automation` (o `develop` si el equipo ya la usa). Acumula las automatizaciones ya revisadas a la espera del pase a PROD; se crea desde `main` si no existe.
- **Rama de trabajo por entrega**: `automation/<ID>` (p. ej. `automation/APQ-2`), creada **desde la rama de integración**. Allí viven los cambios de `qa-automation`/`qa-healer` de esa ronda.
- **PR**: de `automation/<ID>` → **rama de integración** (nunca a `main`). Título `test(automation): <ID> <resumen>`; el cuerpo lista casos automatizados (TC), flujos tocados, verificaciones (`tsc`, `bddgen`, ejecución) con su resultado y la trazabilidad a la HU.
- **Commits**: Conventional Commits en español (`test(automation): …`); solo archivos de `Automation/` (nunca `.env*`, `node_modules/` ni `.features-gen/`). Terminan con la línea de atribución configurada para el repositorio.
- **Simulación por defecto**: el agente muestra primero el plan (ramas, archivos, PR) y solo crea/commitea/mergea con **confirmación explícita del QA**. El merge a la rama de integración puede hacerlo el QA o el agente (con confirmación); el merge a `main`/PROD **nunca** lo hace el agente.

## Convenciones comunes
- Tags: en la línea `Feature` `@<flujo> @web` o `@<flujo> @api` (se heredan); en cada escenario `@<HU>` (p. ej. `@APQ-2`), `@TC-<HU>-NNN` y `@smoke` / `@regresion` según `automation.md`.
- Archivos: web `features/<flujo>/<funcionalidad>.feature`, API `features/<flujo>/<funcionalidad>.api.feature`.
- Niveles: QA automatiza solo **API** y **UI/E2E** (no Unit).
- **Reutiliza antes de crear**: consulta `Automation/flujos.md` y busca (grep) pages, flows y steps existentes; si el flujo existe, agrega los escenarios de la nueva HU a su feature (con sus tags) en lugar de crear otro.
- Un cambio en una pantalla se corrige una sola vez en su Page Object.
- Un escenario = un caso `TC-…`; el nombre del escenario es el `title` del caso; `given/when/then` del caso se traducen a pasos reutilizables.
- Data desde `cases.json` (`data`): en `Examples` o tablas; nada de datos personales reales.
