/* Klokrs svarsmodell (Irt, FirstTrial och Daily.likely i appens motor), översatt till JavaScript.
   tools/iq/kontroll.mjs jämför med motorns egna svar. */
export const ORDNING = ["LOGICAL", "NUMERICAL", "SPATIAL", "VERBAL"];
export const START = ["matrix", "series", "rotation", "syllogism"];
export const ANDRA = [["mosaic"], ["numgrid"], ["oddoneout"], ["order", "letters"]];
const GISSA = .25, SKALA_SE = .3, ANKARE_SD = 2, FORMAGA_SD = 1, STEG = .02;

const pRatt = (t, b, c) => c + (1 - c) / (1 + Math.exp(b - t));
export function eap(svar, medel = 0, sd = 1) {
  const g = Array.from({ length: 81 }, (_, i) => -4 + i * .1);
  const l = g.map((t) => svar.reduce((s, o) => s + Math.log(o.ratt ? pRatt(t, o.b, o.c) : 1 - pRatt(t, o.b, o.c)), -.5 * ((t - medel) / sd) ** 2));
  const m = Math.max(...l), w = l.map((x) => Math.exp(x - m)), s = w.reduce((a, b) => a + b);
  return w.reduce((a, x, i) => a + x * g[i], 0) / s;
}
export const forankrad = (egna, andra) => eap(egna, eap(andra, 0, ANKARE_SD), FORMAGA_SD);
export const bastaSvarighet = (t) => t - Math.log((1 + Math.sqrt(1 + 8 * GISSA)) / 2);
export const niva = (b, mal) => b.reduce((n, x, i) => (Math.abs(x - mal) < Math.abs(b[n] - mal) ? i : n), 0) + 1;

/* Warms viktade likelihoodskattning: krymper inte mot medel. */
export function wle(svar) {
  const n = 401, L = new Float64Array(n), I = new Float64Array(n), J = new Float64Array(n), T = (i) => -4 + i * STEG;
  const del = (t, o) => { const l = 1 / (1 + Math.exp(o.b - t)), p = o.c + (1 - o.c) * l, p1 = (1 - o.c) * l * (1 - l); return { l, p, p1 }; };
  for (const o of svar) for (let i = 0; i < n; i++) {
    const { l, p, p1 } = del(T(i), o), q = 1 - p, r = p1 / (p * q);
    L[i] += Math.log(o.ratt ? p : q); I[i] += p1 * r; J[i] += p1 * (1 - 2 * l) * r;
  }
  const f = new Float64Array(n); f[0] = L[0]; let kum = 0, forr = J[0] / (2 * I[0]), k = 0;
  for (let i = 1; i < n; i++) { const g = J[i] / (2 * I[i]); kum += .5 * (forr + g) * STEG; forr = g; f[i] = L[i] + kum; if (f[i] > f[k]) k = i; }
  let theta = T(k);
  if (k > 0 && k < n - 1) { const d = f[k - 1] - 2 * f[k] + f[k + 1]; if (d < 0) theta += STEG * .5 * (f[k - 1] - f[k + 1]) / d; }
  return { theta, se: 1 / Math.sqrt(svar.reduce((s, o) => { const { p, p1 } = del(theta, o); return s + p1 * p1 / (p * (1 - p)); }, 0)) };
}
export const iq = (t) => Math.min(145, Math.max(55, Math.round(100 + 15 * t)));
/* Spannet "troligen": ett standardfel åt vardera hållet, med skalans osäkerhet. Under fyra rätt ges inget. */
export function resultat(svar) {
  const e = wle(svar), h = Math.sqrt(e.se ** 2 + SKALA_SE ** 2), ratt = svar.filter((s) => s.ratt).length;
  return { ...e, ratt, finns: ratt >= 4, lag: iq(e.theta - h), hog: iq(e.theta + h),
    formagor: ORDNING.map((_, f) => forankrad(svar.filter((s) => s.f === f), svar.filter((s) => s.f !== f))) };
}
export const mal = (svar, f) => bastaSvarighet(forankrad(svar.filter((s) => s.f === f), svar.filter((s) => s.f !== f)));
