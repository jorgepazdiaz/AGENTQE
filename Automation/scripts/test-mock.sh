#!/usr/bin/env bash
# Ejecuta las pruebas web de una HU contra su mock temporal (.mock/<HU>/).
# Uso: HU=APQ-2 npm run test:mock          (opcional: PUERTO=4173, TAGS="@TC-APQ-2-041")
set -e
HU="${HU:?Indica la HU, por ejemplo: HU=APQ-2 npm run test:mock}"
PUERTO="${PUERTO:-4173}"
TAGS="${TAGS:-@$HU and @web}"
[ -f ".mock/$HU/index.html" ] || { echo "No existe .mock/$HU/index.html (el mock ya fue borrado o no se generó)"; exit 1; }
python3 -m http.server "$PUERTO" -d ".mock/$HU" >/dev/null 2>&1 &
SERVIDOR=$!
trap 'kill $SERVIDOR 2>/dev/null' EXIT
sleep 1
export BASE_URL="http://localhost:$PUERTO" DB_PATH="${DB_PATH:-tests/resources/data/registros.dev.db}"
echo "Mock de $HU en $BASE_URL · tags: $TAGS"
npx bddgen --tags "$TAGS"
npx playwright test --project=chromium "$@"
