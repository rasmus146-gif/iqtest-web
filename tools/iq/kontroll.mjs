/* Jämför assets/iq/rakna.js med motorns facit, och kollar att frågebanken är hel. */
import fs from "node:fs";
import { pathToFileURL } from "node:url";
const rot = new URL("../../assets/iq/", import.meta.url), bank = JSON.parse(fs.readFileSync(new URL("fragor.json", rot)));
fs.writeFileSync("/tmp/rakna-prov.mjs", fs.readFileSync(new URL("rakna.js", rot)));
const R = await import(pathToFileURL("/tmp/rakna-prov.mjs"));
const prov = JSON.parse(fs.readFileSync(process.argv[2])); let varst = 0, fel = 0; const nivaer = {};
for (const p of prov) {
  const svar = p.r.map(([t, n, k], i) => ({ f: i % 4, b: bank.b[t][n - 1], c: bank.c[t], ratt: !!k })), r = R.resultat(svar);
  varst = Math.max(varst, Math.abs(r.theta - p.theta), Math.abs(r.se - p.se), ...r.formagor.map((x, i) => Math.abs(x - p.ab[i])), ...p.next.map((x, i) => Math.abs(x - R.mal(svar.slice(0, 4), i))));
  if (r.lag !== p.lo || r.hog !== p.hi || r.finns !== p.ok) fel++;
  p.next.forEach((m, i) => R.ANDRA[i].forEach((t) => { (nivaer[t] ??= new Set()).add(R.niva(bank.b[t], m)); }));
}
console.log(`${prov.length} prov: största avvikelse ${varst.toExponential(1)}, fel spann: ${fel}`);
for (const [t, s] of Object.entries(nivaer)) console.log(t, "nivåer i andra varvet:", [...s].sort((a, b) => a - b).join(" "));
for (const [t, nv] of Object.entries(bank.q)) for (const [n, l] of Object.entries(nv)) { const o = l.map((q) => (q.o || q.sv.o).length); if (o.some((x) => x !== 4) || l.some((q) => !(q.k >= 0 && q.k < 4))) { fel++; console.log("trasig", t, n); } }
console.log("frågor:", Object.entries(bank.q).map(([t, nv]) => `${t} ${Object.values(nv).flat().length}`).join(", "));
if (varst > 1e-6 || fel) { console.error("STÄMMER INTE"); process.exit(1); }
