const { generate } = require('multiple-cucumber-html-reporter');
const path = require('path');

async function main() {
  generate({
    jsonDir: 'reports/json',
    reportPath: 'reports/html-report',

    metadata: {
      browser: {
        name: 'chromium / firefox / webkit',
        version: 'latest'
      },
      device: 'Local test machine',
      platform: {
        name: process.platform,
        version: ''
      },
    },

    customData: {
      title: 'Info del proyecto',
      data: [
        {
          label: 'Proyecto',
          value: 'Novus Technology - Formulario de Registro'
        },
        {
          label: 'Ejecutado',
          value: new Date().toLocaleString()
        },
      ],
    },
  });

  try {
    const open = (await import('open')).default;

    await open(
      path.join(
        process.cwd(),
        'reports',
        'html-report',
        'index.html'
      )
    );
  } catch (err) {
    console.warn(
      'No se pudo abrir el navegador automáticamente:',
      err.message
    );
  }
}

main();