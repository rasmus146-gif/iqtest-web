#!/bin/bash
# Skapar assets/iq/fragor.json med Klokrs motor och kontrollerar webbens uträkning mot den.
# Motorn läses bara. Kör om när motorns svårigheter eller generatorer har ändrats. Tar ett par minuter.
set -e
cd "$(dirname "$0")/../.."
M=${MOTOR:-/DATA/AppData/Klokr/engine/src/main/kotlin}; K=${KOTLINC:-$HOME/opt/kotlinc}
T=$(mktemp -d); trap 'rm -r "$T"' EXIT
"$K/bin/kotlinc" -J-Xmx1500m -nowarn "$M" tools/iq/Export.kt -d "$T/ut" 2>&1 | grep -v "^warning" || true
java -Xmx1g -cp "$T/ut:$K/lib/kotlin-stdlib.jar" ExportKt assets/iq/fragor.json "$T/prov.json"
ls -la assets/iq/fragor.json; gzip -c assets/iq/fragor.json | wc -c
node tools/iq/kontroll.mjs "$T/prov.json"
cp "$T/prov.json" "${SPARA:-/dev/null}" 2>/dev/null || true
