/* Smakprovet: Klokrs "Första provet" på webben. Åtta frågor ur appens motor, två per förmåga; andra varvet
   läggs efter svaren. Allt räknas i webbläsaren och inget skickas. Bilderna ritas som i appen (Pictures.kt). */
import * as R from "./rakna.js";

const BLACK = "#EEF2FF", FARGER = ["var(--logic)", "var(--numeric)", "var(--spatial)", "var(--verbal)"];
let nr = 0;
const f1 = (x) => x.toFixed(1);

// ---------- Bilderna, i en ruta på 100 × 100 ----------
const VRIDS = new Set([1, 6]); // triangel och pil
const PLATSER = { 1: [[50, 50]], 2: [[30, 50], [70, 50]], 3: [[50, 28], [28, 72], [72, 72]], 4: [[28, 28], [72, 28], [28, 72], [72, 72]], 5: [[25, 25], [75, 25], [50, 50], [25, 75], [75, 75]] };
const HORN = [[27.5, 27.5], [72.5, 27.5], [72.5, 72.5], [27.5, 72.5]];
const punkter = (l, c, r) => "M" + l.map(([x, y]) => f1(c[0] + x * r) + " " + f1(c[1] + y * r)).join("L") + "Z";
const manghorn = (n, s = 0) => Array.from({ length: n }, (_, i) => { const a = -Math.PI / 2 + s + 2 * Math.PI * i / n; return [Math.cos(a), Math.sin(a)]; });
function form(k, c, r) {
  switch (k) {
    case 0: return `M${f1(c[0] - r)} ${f1(c[1])}a${f1(r)} ${f1(r)} 0 1 1 ${f1(2 * r)} 0a${f1(r)} ${f1(r)} 0 1 1 ${f1(-2 * r)} 0Z`;
    case 1: return punkter(manghorn(3), c, r);
    case 2: return punkter(manghorn(4, Math.PI / 4), c, r);
    case 3: return punkter(manghorn(5), c, r);
    case 4: return punkter(manghorn(6), c, r);
    case 5: return punkter(manghorn(4), c, r);
    case 6: return punkter([[0, -1], [.95, .05], [.42, .05], [.42, 1], [-.42, 1], [-.42, .05], [-.95, .05]], c, r);
    case 7: return punkter(Array.from({ length: 10 }, (_, i) => { const a = -Math.PI / 2 + Math.PI * i / 5, q = i % 2 ? .45 : 1; return [q * Math.cos(a), q * Math.sin(a)]; }), c, r);
    default: { const w = .34; return punkter([[-w, -1], [w, -1], [w, -w], [1, -w], [1, w], [w, w], [w, 1], [-w, 1], [-w, w], [-1, w], [-1, -w], [-w, -w]], c, r * .95); }
  }
}
function ritaForm(k, c, r, fyll, grader) {
  const d = form(k, c, r), s = Math.max(2.2, r * .1), id = "k" + nr++;
  let ut = `<path d="${d}" fill="none" stroke="var(--c)" stroke-opacity=".25" stroke-width="${f1(s * 3)}"/>`;
  if (fyll === 1) ut += `<path d="${d}" fill="${BLACK}"/>`;
  if (fyll > 1) {
    let inre = "";
    if (fyll === 2) { const st = Math.max(3.5, r * .3); for (let x = c[0] - 2 * r; x < c[0] + 2 * r; x += st) inre += `M${f1(x)} ${f1(c[1] - 2 * r)}L${f1(x + 4 * r)} ${f1(c[1] + 2 * r)}`; inre = `<path d="${inre}" stroke="var(--c)" stroke-width="${f1(s * .85)}"/>`; }
    else { const st = Math.max(4, r * .42); let rad = 0; for (let y = c[1] - 2 * r; y < c[1] + 2 * r; y += st * .85, rad++) for (let x = c[0] - 2 * r + (rad % 2 ? st / 2 : 0); x < c[0] + 2 * r; x += st) if (Math.hypot(x - c[0], y - c[1]) < r * 1.5) inre += `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(Math.max(1, st * .2))}"/>`; inre = `<g fill="var(--c)">${inre}</g>`; }
    ut += `<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><g transform="rotate(${-grader} ${c[0]} ${c[1]})">${inre}</g></g>`;
  }
  return ut + `<path d="${d}" fill="none" stroke="${BLACK}" stroke-width="${f1(s)}" stroke-linejoin="round"/>`;
}
function figur([k, antal, fyll, stor, vrid, inre, plats]) {
  const horn = plats >= 0, sk = horn ? .55 : 1, m = horn ? HORN[plats] : [50, 50];
  const r = ({ 1: 46, 2: 24 }[antal] || 22) * sk * (horn ? .6 + .2 * stor : .36 + .32 * stor), g = VRIDS.has(k) ? vrid * 90 : 0;
  return PLATSER[Math.min(5, Math.max(1, antal))].map(([x, y]) => { const c = [m[0] + (x - 50) * sk, m[1] + (y - 50) * sk]; return `<g transform="rotate(${g} ${c[0]} ${c[1]})">${ritaForm(k, c, r, fyll, g)}${inre >= 0 ? ritaForm(inre, c, r * .42, 1, g) : ""}</g>`; }).join("");
}
function mosaik([tanda, prickar], u, n) {
  const sp = 84 / n, t = sp * .86, h = t / 2; let ut = "";
  for (let i = 0; i < n * n; i++) {
    const c = [8 + sp * (i % n + .5), 8 + sp * (Math.floor(i / n) + .5)], pa = tanda >> i & 1;
    const d = u === 0 ? `<rect x="${f1(c[0] - h)}" y="${f1(c[1] - h)}" width="${f1(t)}" height="${f1(t)}" rx="${f1(t * .18)}"` : `<path d="${u === 1 ? form(0, c, h * .92) : punkter(manghorn(4), c, h * 1.08)}"`;
    ut += pa ? `${d} fill="var(--c)"/>` : `${d} fill="${BLACK}" fill-opacity=".06" stroke="${BLACK}" stroke-opacity=".18" stroke-width="1.2"/>`;
    if (prickar >> i & 1) ut += `<circle cx="${f1(c[0])}" cy="${f1(c[1])}" r="${f1(t * .16)}" fill="${pa ? "#070B1A" : BLACK}"/>`;
  }
  return ut;
}
function rutform(p) {
  const w = Math.max(...p.filter((_, i) => !(i % 2))) + 1, h = Math.max(...p.filter((_, i) => i % 2)) + 1, s = 100 / Math.max(w, h), ox = (100 - s * w) / 2, oy = (100 - s * h) / 2, g = s * .07; let ut = "";
  for (let i = 0; i < p.length; i += 2) { const x = ox + p[i] * s + g, y = oy + p[i + 1] * s + g, b = s - 2 * g; ut += `<rect x="${f1(x - 1.5)}" y="${f1(y - 1.5)}" width="${f1(b + 3)}" height="${f1(b + 3)}" rx="${f1(s * .14)}" fill="var(--c)" fill-opacity=".3"/><rect x="${f1(x)}" y="${f1(y)}" width="${f1(b)}" height="${f1(b)}" rx="${f1(s * .1)}" fill="${BLACK}"/>`; }
  return ut;
}
/* Kubfigurer, med samma kamera som appen (SolidView i motorn): ovansidan, framsidan och högersidan har alltid samma tre toner.
   Alla figurer i en fråga ritas i samma skala. */
const KA = 56 * Math.PI / 180, KB = 24 * Math.PI / 180;
const HOGER = [Math.cos(KB), 0, -Math.sin(KB)], UPP = [-Math.sin(KB) * Math.cos(KA), Math.sin(KA), -Math.cos(KB) * Math.cos(KA)], MOT = [Math.sin(KB) * Math.sin(KA), Math.cos(KA), Math.cos(KB) * Math.sin(KA)];
const prick = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const SIDOR = [[[1, 0, 0], [1, 1, 0], [1, 1, 1], [1, 0, 1]], [[0, 1, 0], [1, 1, 0], [1, 1, 1], [0, 1, 1]], [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]]], TONER = [38, 100, 68];
const kuber = (p) => Array.from({ length: p.length / 3 }, (_, i) => p.slice(3 * i, 3 * i + 3));
const lage = (p) => [100 * prick(p, HOGER), -100 * prick(p, UPP)];
function ram(p) {
  const h = kuber(p).flatMap((c) => SIDOR.flat().concat([[0, 0, 0]]).map((d) => lage(c.map((v, k) => v + d[k])))), x = h.map((q) => q[0]), y = h.map((q) => q[1]);
  return [Math.min(...x), Math.min(...y), Math.max(...x), Math.max(...y)];
}
function kubfigur(p, alla) {
  const r = alla.map(ram), b = Math.max(...r.map((q) => q[2] - q[0])) + 12, h = Math.max(...r.map((q) => q[3] - q[1])) + 12, m = ram(p), k = kuber(p), finns = new Set(k.map(String));
  const ut = k.sort((a, c) => prick(a, MOT) - prick(c, MOT)).map((c) => SIDOR.map((s, a) => finns.has(String(c.map((v, i) => v + (i === a ? 1 : 0)))) ? "" :
    `<path d="M${s.map((d) => lage(c.map((v, i) => v + d[i])).map(f1).join(" ")).join("L")}Z" fill="color-mix(in srgb, ${BLACK} ${TONER[a]}%, #14305a)"/>`).join("")).join("");
  return `<svg viewBox="${f1((m[0] + m[2] - b) / 2)} ${f1((m[1] + m[3] - h) / 2)} ${f1(b)} ${f1(h)}" aria-hidden="true"><g stroke="#0d1b3a" stroke-width="6" stroke-linejoin="round">${ut}</g></svg>`;
}
const svg = (inne) => `<svg viewBox="0 0 100 100" aria-hidden="true">${inne}</svg>`;
const sakert = (s) => String(s).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);
const tal = (n) => String(n).replace("-", "−");

// ---------- Provet ----------
function starta(host) {
  const T = JSON.parse(host.dataset.text), l = document.documentElement.lang === "sv" ? "sv" : "en";
  let bank, svar, sedda = new Set(), fraga, vald, typ, steg, forsta = true;

  const bild = (t, q, o) => (t === "matrix" ? svg(figur(o)) : t === "mosaic" ? svg(mosaik(o, q.u, q.n)) : t === "rotation" || t === "oddoneout" ? (q.d ? kubfigur(o, q.s ? [q.s, ...q.o] : q.o) : svg(rutform(o))) : null);

  function nasta() {
    steg = svar.length;
    if (steg === 8) return klar();
    const f = steg % 4, listan = R.ANDRA[f];
    typ = steg < 4 ? R.START[f] : listan[Math.floor(Math.random() * listan.length)];
    const nivaer = bank.q[typ], n = steg < 4 ? Object.keys(nivaer)[0] : R.niva(bank.b[typ], R.mal(svar, f));
    let l_ = nivaer[n].filter((q) => !sedda.has(q)); if (!l_.length) l_ = nivaer[n];
    fraga = l_[Math.floor(Math.random() * l_.length)]; sedda.add(fraga);
    fraga.f = f; fraga.b = bank.b[typ][n - 1]; fraga.c = bank.c[typ]; vald = null;
    visa();
  }

  function visa() {
    const q = fraga, f = q.f, ord = q[l]; let stam = "", fragan = "", val, sort = "ord";
    if (typ === "matrix" || typ === "mosaic") { fragan = T.q.matrix; stam = `<div class="p-nat">${q.s.map((c) => `<div class="p-ruta${c ? "" : " tom"}">${c ? bild(typ, q, c) : "<span>?</span>"}</div>`).join("")}</div>`; sort = "bild"; val = q.o.map((o) => bild(typ, q, o)); }
    else if (typ === "rotation") { fragan = q.d ? (q.m ? T.q.solidMirror : T.q.solid) : q.m ? T.q.mirror : T.q.rotation; stam = `<div class="p-ensam">${bild(typ, q, q.s)}</div>`; sort = "bild"; val = q.o.map((o) => bild(typ, q, o)); }
    else if (typ === "oddoneout") { fragan = q.d ? T.q.solidOdd : T.q.odd; sort = "bild"; val = q.o.map((o) => bild(typ, q, o)); }
    else if (typ === "numgrid") { fragan = T.q.numgrid; stam = `<div class="p-nat p-tal">${q.s.map((c) => `<div class="p-ruta${c === null ? " tom" : ""}"><span>${c === null ? "?" : tal(c)}</span></div>`).join("")}</div>`; sort = "tal"; val = q.o.map(tal); }
    else if (typ === "series" || typ === "letters") { const sist = q.s.at(-1) === null; fragan = T.q[(typ === "series" ? "number" : "letter") + (sist ? "" : "Gap")]; stam = `<p class="p-serie">${q.s.map((c) => c === null ? "<b>?</b>" : `<span>${typ === "series" ? tal(c) : c}</span>`).join("")}</p>`; sort = "tal"; val = q.o.map((o) => typ === "series" ? tal(o) : o); }
    else { stam = `<div class="p-rader">${ord.l.map((x) => `<p>${sakert(x)}</p>`).join("")}</div>`; fragan = ord.p; val = ord.o.map(sakert); }
    host.style.setProperty("--c", FARGER[f]);
    host.innerHTML = `<div class="p-topp"><span>${T.fraga.replace("%1", steg + 1).replace("%2", 8)}</span><span class="p-formaga">${T.formagor[f]}</span></div>
      <div class="p-steg" aria-hidden="true">${Array.from({ length: 8 }, (_, i) => `<i class="${i < steg ? "klar" : i === steg ? "nu" : ""}"></i>`).join("")}</div>
      <div class="p-inne"><div class="p-stam"><h3 tabindex="-1" id="p-fraga">${sakert(fragan)}</h3>${stam}</div>
      <div class="p-val p-${sort}" role="radiogroup" aria-labelledby="p-fraga">${val.map((v, i) => `<button type="button" role="radio" aria-checked="false" data-i="${i}"${sort === "bild" ? ` aria-label="${T.alt} ${"ABCD"[i]}"` : ""}><em aria-hidden="true">${"ABCD"[i]}</em>${sort === "bild" ? v : `<span>${v}</span>`}</button>`).join("")}</div></div>
      <button type="button" class="btn btn-primary p-svara" disabled>${T.svara}</button>`;
    if (!forsta) host.querySelector("h3").focus({ preventScroll: true });
    forsta = false;
  }

  host.addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    if (b.dataset.i !== undefined) {
      vald = +b.dataset.i;
      host.querySelectorAll("[data-i]").forEach((x) => x.setAttribute("aria-checked", x === b));
      host.querySelector(".p-svara").disabled = false;
      const tom = host.querySelector(".p-ruta.tom"); if (tom) tom.innerHTML = `<div class="p-prova">${b.querySelector("svg")?.outerHTML || b.querySelector("span").outerHTML}</div>`;
    } else if (b.classList.contains("p-svara")) {
      svar.push({ f: fraga.f, b: fraga.b, c: fraga.c, ratt: vald === fraga.k }); nasta(); ihop();
    } else if (b.classList.contains("p-om")) { svar = []; nasta(); ihop(); }
  });
  host.addEventListener("keydown", (e) => { // piltangenterna väljer, som i en vanlig radiogrupp
    const b = e.target.closest("[data-i]"), d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: 3, ArrowUp: 3 }[e.key]; if (!b || !d) return;
    e.preventDefault(); e.stopPropagation(); const n = host.querySelector(`[data-i="${(+b.dataset.i + d) % 4}"]`); n.focus(); n.click();
  });
  /* Nästa fråga ska börja överst, även när den förra var lång. */
  function ihop() { const y = host.getBoundingClientRect().top; if (y < 0 || y > innerHeight * .6) scrollTo({ top: scrollY + y - 16, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth" }); }

  // ---------- Resultatet ----------
  function klar() {
    const r = R.resultat(svar), n = T.antal.replace("%1", r.ratt).replace("%2", 8);
    const prickar = `<div class="p-prickar" aria-hidden="true">${svar.map((s) => `<i class="${s.ratt ? "ratt" : ""}" style="--c:${FARGER[s.f]}"></i>`).join("")}</div>`;
    let inne;
    if (r.finns) {
      const x = (iq) => 20 + (iq - 55) / 90 * 560, y = (iq) => 150 - 128 * Math.exp(-(((iq - 100) / 15) ** 2) / 2);
      const kurva = (a, b) => { let d = ""; for (let q = a; q <= b; q++) d += (q === a ? "M" : "L") + f1(x(q)) + " " + f1(y(q)); return d; };
      const starkast = r.formagor.indexOf(Math.max(...r.formagor)), jamnt = Math.max(...r.formagor) - Math.min(...r.formagor) < .25;
      inne = `<p class="label">${T.uppskattning}</p><h3 tabindex="-1" class="p-iq"><small>${T.troligen}</small> ${r.lag}–${r.hog}</h3><p class="p-antal">${n}</p>${prickar}
        <svg class="p-kurva" viewBox="0 0 600 182" role="img" aria-label="${T.troligen} ${r.lag}–${r.hog}"><defs><linearGradient id="p-g" x1="0" x2="1"><stop offset="0" stop-color="#4FE3FF"/><stop offset="1" stop-color="#8B5CF6"/></linearGradient></defs>
        <path d="${kurva(55, 145)}L580 150L20 150Z" fill="#fff" fill-opacity=".05"/><path d="${kurva(r.lag, r.hog)}L${f1(x(r.hog))} 150L${f1(x(r.lag))} 150Z" fill="url(#p-g)" fill-opacity=".55"/><path d="${kurva(55, 145)}" fill="none" stroke="#9BEFFF" stroke-width="2.5"/>
        ${[70, 85, 100, 115, 130].map((q) => `<text x="${f1(x(q))}" y="174" text-anchor="middle">${q}</text>`).join("")}</svg>
        <div class="p-formagor"><p>${T.grov}</p>${r.formagor.map((t, i) => `<div style="--c:${FARGER[i]}"><span>${T.formagor[i]}${i === starkast && !jamnt ? ` <em>${T.starkast}</em>` : ""}</span><i><b style="width:${f1(Math.min(96, Math.max(6, 50 + t * 22)))}%"></b></i></div>`).join("")}</div>
        <p class="p-not">${T.not}</p>`;
    } else inne = `<p class="label">${T.uppskattning}</p><h3 tabindex="-1" class="p-iq p-ingen">${T.ingen}</h3><p class="p-antal">${n}</p>${prickar}<p class="p-not">${T.ingenNot}</p>`;
    host.style.setProperty("--c", "var(--cyan)");
    host.innerHTML = `<div class="p-resultat">${inne}<div class="p-knappar"><a class="btn btn-primary" href="${T.play}">${T.hela}</a><button type="button" class="btn btn-ghost p-om">${T.om}</button></div><p class="p-fin">${T.fin}</p></div>`;
    host.querySelector("h3").focus({ preventScroll: true });
  }

  fetch(new URL("fragor.json?v=2", import.meta.url)).then((r) => { if (!r.ok) throw r.status; return r.json(); }).then((b) => { bank = b; svar = []; nasta(); })
    .catch(() => { host.innerHTML = `<p class="p-not">${T.fel}</p>`; });
}

document.querySelectorAll("[data-prov]").forEach((h) => {
  if (!("IntersectionObserver" in window)) return starta(h);
  const o = new IntersectionObserver((e) => { if (e.some((x) => x.isIntersecting)) { o.disconnect(); starta(h); } }, { rootMargin: "700px" });
  o.observe(h);
});
