#!/bin/bash
# Skapar assets/iq/fragor.json med Klokrs motor och kontrollerar webbens uträkning mot den.
# Motorn läses bara. Kör om när motorns svårigheter eller generatorer har ändrats. Tar ett par minuter, nästan allt är motorns
# kompilering: JAR=motor.jar återanvänder en färdig (byggs där om den saknas; ta bort den när motorn har ändrats).
set -e
cd "$(dirname "$0")/../.."
M=${MOTOR:-/DATA/AppData/Klokr/engine/src/main/kotlin}; K=${KOTLINC:-$HOME/opt/kotlinc}
T=$(mktemp -d); trap 'rm -r "$T"' EXIT
JAR=${JAR:-$T/motor.jar}
[ -f "$JAR" ] || "$K/bin/kotlinc" -J-Xmx1500m -nowarn "$M" -d "$JAR"
"$K/bin/kotlinc" -J-Xmx1g -nowarn -cp "$JAR" tools/iq/Export.kt -d "$T/ut"
java -Xmx1g -cp "$T/ut:$JAR:$K/lib/kotlin-stdlib.jar" ExportKt assets/iq/fragor.json "$T/prov.json"
ls -la assets/iq/fragor.json; gzip -c assets/iq/fragor.json | wc -c
node tools/iq/kontroll.mjs "$T/prov.json"
cp "$T/prov.json" "${SPARA:-/dev/null}" 2>/dev/null || true
