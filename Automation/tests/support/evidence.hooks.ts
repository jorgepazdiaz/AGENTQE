import { createBdd } from 'playwright-bdd';
import { test } from '../fixtures/fixture';

const { AfterStep } = createBdd(test);

// Escenarios web: captura de pantalla por paso. Los @api adjuntan request/response en sus steps (sin navegador).
AfterStep({ tags: 'not @api' }, async ({ page, $testInfo, $step, evidenceRecorder }) => {
    await evidenceRecorder.capturarPaso(page, $testInfo, $step.title);
});
