import { test as base, createBdd } from 'playwright-bdd';
import { EvidenceRecorder } from '../support/evidence.recorder';
import { CsvDataProvider } from '../support/data/csv.provider';
import { DatabaseDataProvider } from '../support/data/database.provider';
import { ServiciosExternosStub } from '../support/mocks/servicios-externos.stub';
import { LoginPage } from '../pages/login.page';
import { ConsultaPage } from '../pages/consulta.page';
import { ResultadosPage } from '../pages/resultados.page';
import { AutenticacionFlow } from '../flows/autenticacion.flow';
import { BusquedaFlow } from '../flows/busqueda.flow';
import { ExportacionFlow } from '../flows/exportacion.flow';

// Registra aquí, por secciones, cada Page Object, flujo y cliente de API nuevo.
type MisFixtures = {
  // ---------- Pages ----------
  loginPage: LoginPage;
  consultaPage: ConsultaPage;
  resultadosPage: ResultadosPage;
  // ---------- Flows ----------
  autenticacionFlow: AutenticacionFlow;
  busquedaFlow: BusquedaFlow;
  exportacionFlow: ExportacionFlow;
  // ---------- API clients ----------
  // ---------- Soporte ----------
  serviciosExternosStub: ServiciosExternosStub;
  evidenceRecorder: EvidenceRecorder;
  csvDataProvider: CsvDataProvider;
  databaseDataProvider: DatabaseDataProvider;
};

export const test = base.extend<MisFixtures>({
  // ---------- Pages ----------
  loginPage: async ({ page }, use) => { await use(new LoginPage(page)); },
  consultaPage: async ({ page }, use) => { await use(new ConsultaPage(page)); },
  resultadosPage: async ({ page }, use) => { await use(new ResultadosPage(page)); },
  // ---------- Flows ----------
  autenticacionFlow: async ({ page }, use) => { await use(new AutenticacionFlow(page)); },
  busquedaFlow: async ({ page }, use) => { await use(new BusquedaFlow(page)); },
  exportacionFlow: async ({ page }, use) => { await use(new ExportacionFlow(page)); },
  // ---------- API clients ----------
  // scopusClient: async ({ request }, use) => { await use(new ScopusClient(request, environment.apiBaseUrl)); },
  // ---------- Soporte ----------
  serviciosExternosStub: async ({ page }, use) => { await use(new ServiciosExternosStub(page)); },
  evidenceRecorder: async ({}, use) => {
    await use(new EvidenceRecorder());
  },
  csvDataProvider: async ({}, use) => {
    await use(new CsvDataProvider());
  },
  databaseDataProvider: async ({}, use) => {
    const provider = new DatabaseDataProvider();
    await use(provider);
    provider.cerrar();
  },
});

export const { Given, When, Then } = createBdd(test);
