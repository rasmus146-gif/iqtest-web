#!/bin/bash
# Buntar tools/brade/brade.js med three.js (MIT, samma kopia som Femirads 3D-prov) till assets/brade.js.
# esbuild: npm i esbuild någonstans och peka ut den med ESBUILD.
set -e
cd "$(dirname "$0")/../.."
V=${THREE:-/DATA/AppData/Femirad/design/mockup/3d/vendor}
T=$(mktemp -d); trap 'rm -r "$T"' EXIT
mkdir -p "$T/node_modules/three" "$T/node_modules/rounded"
cp "$V"/three.*.js "$T/node_modules/three/"; cp "$V/RoundedBoxGeometry.js" "$T/node_modules/rounded/index.js"
echo '{"name":"three","version":"0.188.0","type":"module","main":"three.module.js","sideEffects":false}' > "$T/node_modules/three/package.json"
echo '{"name":"rounded","type":"module","main":"index.js"}' > "$T/node_modules/rounded/package.json"
cp tools/brade/brade.js "$T/brade.js"
"${ESBUILD:-esbuild}" "$T/brade.js" --bundle --minify --format=esm --target=es2020 --legal-comments=inline --outfile=assets/brade.js
gzip -c assets/brade.js | wc -c
