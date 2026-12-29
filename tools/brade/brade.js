/* Fem i rads träbräde i 3D för webben. Trä, linjer och stenar är desamma som i appen från 1.3: inskannat fanér (assets/tra/ask.webp
   och bord.webp ur Femirad/app/src/main/assets/3d), lagt som i Femirad/tools/3d/material/tra.mat. Likaså bordet, skålarna, ritblocket
   och pennan (Femirad/design/mockup/3d). Bunta med tools/brade/bunta.sh. */
import {
  ACESFilmicToneMapping, BoxGeometry, CanvasTexture, CapsuleGeometry, Color, ConeGeometry, CylinderGeometry, DirectionalLight, Fog, Group,
  LatheGeometry, MathUtils, Mesh, MeshBasicMaterial, MeshPhysicalMaterial, MeshStandardMaterial, PCFSoftShadowMap, PerspectiveCamera,
  Plane, PlaneGeometry, PMREMGenerator, Raycaster, RepeatWrapping, Scene, SphereGeometry, SpotLight, SRGBColorSpace,
  TextureLoader, TorusGeometry, Vector2, Vector3, WebGLRenderer,
} from "three";
import { RoundedBoxGeometry } from "rounded";

const N = 19, HALV = 9, R = .478, HOJD = .205, TJOCK = 2.6, SIDA = 19.9, GOLV = -TJOCK - 1;
const RIKT = [[1, 0], [0, 1], [1, 1], [1, -1]];
// Ställningen från början: svart har fyra i rad och ett drag kvar till vinst på (12, 12).
const START = [[9, 9], [10, 9], [8, 8], [9, 10], [10, 10], [8, 10], [11, 11], [7, 7], [11, 8], [10, 7]], VINST = [12, 12];

const BRUS = `
  float h31(vec3 p){ p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
  float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
    return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x), mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x), f.y),
               mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x), mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x), f.y), f.z); }
  vec3 fan(vec2 p, float k){ vec3 c = texture2D(uFan, p * k).rgb; float px = length(fwidth(p));
    return c * (1. + .22 * (n3(vec3(p * vec2(.9, 26.), 3.)) - .5) * (1. - smoothstep(.012, .05, px))); }`;
const LINJER = `
  if (vP.y > ${(TJOCK / 2 - .004).toFixed(3)}) {
    vec2 g = vP.xz + 9.; vec2 nr = clamp(floor(g + .5), 0., 18.), d = abs(g - nr), fw = fwidth(g) * .75;
    vec2 kant = step(vec2(17.5), abs(nr * 2. - 18.)); vec2 lw = mix(vec2(.02), vec2(.036), kant);
    vec2 a = (1. - smoothstep(lw - fw, lw + fw, d)) * min(vec2(1.), lw / fw * 2.4);
    a.x *= step(-.03, g.y) * step(g.y, 18.03); a.y *= step(-.03, g.x) * step(g.x, 18.03);
    vec2 st = clamp(floor((g - 3.) / 6. + .5), 0., 2.) * 6. + 3.;
    float punkt = 1. - smoothstep(.095 - fw.x, .095 + fw.x, length(g - st));
    gL = max(max(a.x, a.y), punkt);
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.018, .009, .004), gL * .93);
  }`;

/* fan: fanéret (ådringen längs x). farg: GLSL som ger färgen ur vP och vN. ton: som "ton" i appens wood(). */
function tramaterial(fan, farg, o = {}) {
  const m = new MeshPhysicalMaterial({ roughness: .5, clearcoat: o.lack ?? .3, clearcoatRoughness: o.lackR ?? .32 });
  m.onBeforeCompile = (s) => {
    s.uniforms.uFan = { value: fan };
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vP, vN;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvP = position; vN = normal;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vP, vN; uniform sampler2D uFan; float gT = .5, gL = 0.;${BRUS}`)
      .replace("#include <map_fragment>", `diffuseColor.rgb = (${farg}) * vec3(${(o.ton || [1, 1, 1]).map(x => x.toFixed(2))}); gT = clamp(dot(diffuseColor.rgb, vec3(.33)) * 1.6, 0., 1.); ${o.extra || ""}`)
      .replace("#include <roughnessmap_fragment>", "float roughnessFactor = mix(roughness + (.5 - gT) * .2, .6, gL);");
  };
  m.customProgramCacheKey = () => JSON.stringify(o) + farg;
  return m;
}
const FAN_BRADE = "abs(vN.y) > .6 ? fan(vP.xz + vec2(3., 6.), .033) : abs(vN.z) > abs(vN.x) ? fan(vec2(vP.x + 3., vP.y + 14.5), .033) : fan(vec2(vP.y * .5 + 21., vP.z + 6.), .033)";
const FAN_BORD = "mix(fan(vP.xy, .0242), fan(vP.xy * vec2(1., -1.) + vec2(17., 9.), .0242), smoothstep(.35, .65, n3(vec3(vP.xy * vec2(.03, .05), 1.))))";
const FAN_RUND = "fan(vec2(vP.x + .3 * vP.z, vP.z + vP.y * .8), .09)";
const klam = (v, a, b) => Math.min(b, Math.max(a, v));
const mjuk = (t) => { t = klam(t, 0, 1); return t * t * (3 - 2 * t); };
const slump = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };

/* duk: canvas som fyller papperet. lage(namn): "tur" | "tanker" | "vann" | "forlorade" | "lika". */
export async function skapa(duk, { lage, zoomad = () => {}, lugn = false }) {
  const [ask, valnot] = await Promise.all(["ask", "bord"].map(async (n) => { const t = await new TextureLoader().loadAsync(`/assets/tra/${n}.webp`); t.colorSpace = SRGBColorSpace; t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = 8; return t; }));
  const r3 = new WebGLRenderer({ canvas: duk, antialias: true, powerPreference: "high-performance" });
  let skarpa = Math.min(devicePixelRatio || 1, 2);
  r3.toneMapping = ACESFilmicToneMapping; r3.toneMappingExposure = 1.12;
  r3.shadowMap.enabled = true; r3.shadowMap.type = PCFSoftShadowMap; r3.shadowMap.autoUpdate = false;
  const scen = new Scene(); scen.background = new Color("#120a06"); scen.fog = new Fog("#120a06", 70, 150);
  const kam = new PerspectiveCamera(30, 1, .5, 260);

  // Ljuset: varm lampa bakifrån, svalt fönster och bordets återsken
  {
    const s = new Scene(); s.background = new Color("#1a120d");
    const yta = (w, h, x, y, z, farg, k) => { const m = new Mesh(new PlaneGeometry(w, h), new MeshBasicMaterial({ color: new Color(farg).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
    yta(4.2, 3, -6, 9, -6, "#ffdcae", 20);
    for (const dx of [-2.1, 2.1]) for (const dy of [-1.6, 1.6]) yta(3.6, 2.7, 13 + dx * .2, 7 + dy, 3 + dx, "#bcd4ff", 3.4);
    yta(30, 30, 0, -9, 0, "#5a3a22", .55); yta(26, 9, 0, 4, 16, "#6b4a30", .5);
    const p = new PMREMGenerator(r3); scen.environment = p.fromScene(s, .02).texture; scen.environmentIntensity = .62; p.dispose();
  }
  const lampa = new SpotLight("#ffe2ba", 5200, 0, .62, .75, 2);
  lampa.position.set(-17, 36, -17); lampa.target.position.set(1, 0, 2); lampa.castShadow = true;
  const sk = innerWidth < 900 ? 2048 : 4096;
  lampa.shadow.mapSize.set(sk, sk); lampa.shadow.camera.near = 18; lampa.shadow.camera.far = 80; lampa.shadow.bias = -.0003; lampa.shadow.normalBias = .02; lampa.shadow.radius = 5;
  const fyll = new DirectionalLight("#a9c4ff", .35); fyll.position.set(20, 16, 10);
  scen.add(lampa, lampa.target, fyll);

  // Brädet
  const brade = new Mesh(new RoundedBoxGeometry(SIDA, TJOCK, SIDA, 5, .13), tramaterial(ask, FAN_BRADE, { extra: LINJER, lack: .16, lackR: .42 }));
  brade.position.y = -TJOCK / 2; brade.castShadow = brade.receiveShadow = true; scen.add(brade);
  const fotM = tramaterial(valnot, FAN_RUND, { ton: [1.6, 1.5, 1.4] });
  for (const x of [-1, 1]) for (const z of [-1, 1]) { const f = new Mesh(new CylinderGeometry(1.15, .8, 1, 32), fotM); f.position.set(x * 7.4, -TJOCK - .5, z * 7.4); f.castShadow = true; scen.add(f); }

  // Bordet: valnöt
  const bord = new Mesh(new PlaneGeometry(190, 190), tramaterial(valnot, FAN_BORD, { lack: .22, lackR: .45 }));
  bord.rotation.x = -Math.PI / 2; bord.position.y = GOLV; bord.receiveShadow = true; scen.add(bord);

  // Stenarna
  const klot = new SphereGeometry(1, 48, 24), klotLitet = new SphereGeometry(1, 20, 10);
  const stenM = (color, roughness, clearcoat, clearcoatRoughness) => new MeshPhysicalMaterial({ color, roughness, clearcoat, clearcoatRoughness });
  const FARG = [null, stenM("#0b0c0e", .42, .55, .28), stenM("#f1ece0", .34, .7, .16)]; // skiffer och snäcka, som i appen
  const kontakt = (() => { const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d"), s = g.createRadialGradient(64, 64, 20, 64, 64, 64); s.addColorStop(0, "rgba(22,8,0,.85)"); s.addColorStop(.55, "rgba(22,8,0,.5)"); s.addColorStop(1, "rgba(22,8,0,0)"); g.fillStyle = s; g.fillRect(0, 0, 128, 128);
    return new MeshBasicMaterial({ map: new CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }); })();
  const kontaktG = new PlaneGeometry(1.24, 1.24).rotateX(-Math.PI / 2);
  const ringM = new MeshStandardMaterial({ color: "#e2ab3c", metalness: 1, roughness: .2 });
  const grupp = new Group(), ringar = new Group(); scen.add(grupp, ringar);
  const marke = new Mesh(new TorusGeometry(.17, .024, 12, 40).rotateX(Math.PI / 2), new MeshBasicMaterial({ color: "#fff3d6" })); marke.visible = false; scen.add(marke);
  const spoke = new Mesh(klot, new MeshPhysicalMaterial({ color: "#1a1b1e", transparent: true, opacity: .45, roughness: .3 })); spoke.scale.set(R, HOJD, R); spoke.visible = false; scen.add(spoke);

  // Skålarna och pennan
  const skalG = new LatheGeometry([[0, 0], [1.7, 0], [2.0, .12], [2.75, 1.1], [2.95, 2.1], [2.7, 2.75], [2.52, 2.78], [2.42, 2.6], [2.6, 2], [2.4, 1.1], [1.7, .5], [0, .42]].map(p => new Vector2(...p)), 72);
  const skalM = tramaterial(valnot, FAN_RUND, { ton: [1.7, 1.35, 1.1], lack: .7, lackR: .16 }); skalM.side = 2;
  for (const [x, z, v] of [[-7.2, 14.6, 1], [7.4, -14.8, 2]]) {
    const g = new Group(), s = new Mesh(skalG, skalM); s.castShadow = s.receiveShadow = true; g.add(s);
    for (let i = 0; i < 46; i++) { const a = i * 2.399, r = 2.05 * Math.sqrt(slump(i, v)), m = new Mesh(klotLitet, FARG[v]); m.scale.set(R, HOJD, R); m.position.set(Math.cos(a) * r, 1.5 + .75 * slump(i, 2 + v) + .25 * (1 - r / 2), Math.sin(a) * r); m.rotation.set((slump(i, 7) - .5) * 1.1, slump(i, 2) * 6, (slump(i, 8) - .5) * 1.1); m.castShadow = m.receiveShadow = true; g.add(m); }
    g.position.set(x, GOLV, z); scen.add(g);
  }
  { // Ritblocket med ett uppritat parti, spiralen och pennan
    const c = document.createElement("canvas"); c.width = 1024; c.height = 1400; const g = c.getContext("2d");
    g.fillStyle = "#f5eedf"; g.fillRect(0, 0, 1024, 1400); g.strokeStyle = "#dccdb0"; g.lineWidth = 3; for (let i = 40; i < 1400; i += 82) { g.beginPath(); g.moveTo(0, i); g.lineTo(1024, i); g.moveTo(i, 0); g.lineTo(i, 1400); g.stroke(); }
    g.lineCap = "round"; const cell = (x, y) => [40 + 82 * (x + .5), 40 + 82 * (y + .5)];
    g.save(); g.translate(...cell(3, 5)); g.rotate(Math.PI / 4); g.fillStyle = "rgba(127,216,168,.75)"; g.fillRect(-46, -28, 82 * 1.414 * 4 + 92, 56); g.restore();
    g.lineWidth = 9; g.strokeStyle = "#1f4aa0"; for (const p of [[3, 5], [4, 6], [5, 7], [6, 8], [7, 9], [4, 8]]) { const [x, y] = cell(...p); g.beginPath(); g.moveTo(x - 25, y - 26); g.lineTo(x + 26, y + 24); g.moveTo(x + 26, y - 25); g.lineTo(x - 24, y + 26); g.stroke(); }
    g.strokeStyle = "#cc3a32"; for (const p of [[4, 5], [5, 6], [3, 7], [6, 7], [5, 9]]) { const [x, y] = cell(...p); g.beginPath(); g.ellipse(x, y, 26, 25, .3, .2, 6.35); g.stroke(); }
    const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace; t.anisotropy = 8;
    const b = new Group(), papper = new MeshStandardMaterial({ color: "#efe6d3", roughness: .95 }), topp = new MeshStandardMaterial({ map: t, roughness: .92 });
    const k = new Mesh(new BoxGeometry(9, .5, 12.3), [papper, papper, topp, papper, papper, papper]); k.position.y = .37;
    const parm = new Mesh(new RoundedBoxGeometry(9.3, .12, 12.6, 2, .05), new MeshStandardMaterial({ color: "#b98f5b", roughness: .9 })); parm.position.y = .06;
    k.castShadow = k.receiveShadow = parm.castShadow = true; b.add(k, parm);
    const tr = new MeshStandardMaterial({ color: "#c9ccd2", metalness: 1, roughness: .25 }), tg = new TorusGeometry(.4, .055, 10, 28);
    for (let i = 0; i < 15; i++) { const r = new Mesh(tg, tr); r.position.set(-4.1 + i * .586, .42, -6.15); r.rotation.y = Math.PI / 2 - .12; r.castShadow = true; b.add(r); }
    b.position.set(6.2, GOLV, 18.4); b.rotation.y = -.2; scen.add(b);
    const penna = new Group(), pl = new MeshPhysicalMaterial({ color: "#14305f", roughness: .25, clearcoat: 1 });
    const kr = new Mesh(new CapsuleGeometry(.24, 6, 8, 24), pl), sp = new Mesh(new ConeGeometry(.22, .9, 24), tr), kl = new Mesh(new BoxGeometry(.1, 1.8, .1), tr);
    sp.position.y = -3.6; sp.rotation.x = Math.PI; kl.position.set(.27, 2.2, 0); penna.add(kr, sp, kl); penna.traverse(o => o.castShadow = true);
    penna.rotation.set(Math.PI / 2, 0, .75); penna.position.set(-1.2, GOLV + .26, 17.4); scen.add(penna);
  }

  // ---- Partiet: spelaren har svart, datorn vitt ----
  const stenar = new Map(), anim = new Set(); let slut = false, upptagen = false, forsta = true, senaste = null, klockor = [];
  const nyckel = (x, y) => x + "," + y, inne = (x, y) => x >= 0 && y >= 0 && x < N && y < N, vem = (x, y) => stenar.get(nyckel(x, y))?.vem || 0;
  const sen = (f, ms) => klockor.push(setTimeout(f, ms));
  function fem(x, y, v) {
    for (const [a, b] of RIKT) { const l = [[x, y]]; for (const t of [-1, 1]) for (let i = 1; vem(x + a * i * t, y + b * i * t) === v; i++) t < 0 ? l.unshift([x + a * i * t, y + b * i * t]) : l.push([x + a * i * t, y + b * i * t]); if (l.length >= 5) return l; }
    return null;
  }
  function lagg(x, y, v, direkt) {
    const px = x - HALV + (slump(x, y) - .5) * .035, pz = y - HALV + (slump(y, x + 5) - .5) * .035;
    const s = new Mesh(klot, FARG[v]); s.scale.set(R, HOJD, R); s.rotation.y = slump(x, y) * 6.28; s.position.set(px, HOJD, pz); s.castShadow = s.receiveShadow = true;
    const k = new Mesh(kontaktG, kontakt); k.position.set(px + .03, .004, pz + .03);
    grupp.add(s, k); stenar.set(nyckel(x, y), { vem: v, s }); senaste = nyckel(x, y); marke.visible = spoke.visible = false;
    const rad = fem(x, y, v); if (rad) slut = true;
    const landad = () => { if (senaste === nyckel(x, y) && !slut) { marke.position.set(px, HOJD * 2 - .012, pz); marke.material.color.set(v === 1 ? "#fff3d6" : "#26140a"); marke.visible = true; } r3.shadowMap.needsUpdate = true; };
    if (direkt) return landad();
    const t0 = performance.now(); k.visible = false;
    anim.add(() => {
      const t = (performance.now() - t0) / 1000; let h = 0;
      if (t < .24) h = 4.2 * (1 - (t / .24) ** 2); else if (t < .36) h = .3 * (1 - ((t - .3) / .06) ** 2);
      if (t >= .24 && !s.userData.slog) { s.userData.slog = true; if (v === 1) try { navigator.vibrate?.(14); } catch {} }
      s.position.y = HOJD + Math.max(0, h); k.visible = h < .6; r3.shadowMap.needsUpdate = true;
      if (t < .36) return true; s.position.y = HOJD; landad(); if (rad) sen(() => vinst(rad), 220); return false;
    });
    vack();
    if (rad) lage(v === 1 ? "vann" : "forlorade");
  }
  function vinst(l) {
    l.forEach(([x, y], i) => {
      const p = stenar.get(nyckel(x, y)).s.position, m = new Mesh(new TorusGeometry(R + .012, .042, 20, 64).rotateX(Math.PI / 2), ringM); m.position.set(p.x, HOJD, p.z); m.castShadow = true; ringar.add(m);
      m.scale.setScalar(.01); const t0 = performance.now() + i * 130; anim.add(() => { const t = klam((performance.now() - t0) / 420, 0, 1); m.scale.setScalar(Math.max(.01, 1 + 1.6 * (t - 1) ** 3 + .6 * (t - 1) ** 2)); r3.shadowMap.needsUpdate = true; return t < 1; });
    });
    if (lugn) return;
    const a = l[0], b = l.at(-1); nara = { x: (a[0] + b[0]) / 2 - HALV, z: (a[1] + b[1]) / 2 - HALV }; vill(); sen(() => { nara = null; vill(); }, 3600);
  }
  // Datorn: varje möjlig femma genom punkten ger poäng efter hur många egna eller andras den redan har.
  const EGNA = [1, 12, 120, 1600, 1e6], ANDRAS = [1, 10, 100, 1300, 1e5];
  function datorn() {
    let bast = -1, val = null;
    for (let x = 0; x < N; x++) for (let y = 0; y < N; y++) {
      if (vem(x, y)) continue; let s = Math.random() - (Math.abs(x - 9) + Math.abs(y - 9)) * .05;
      for (const [a, b] of RIKT) for (let f = -4; f <= 0; f++) {
        if (!inne(x + a * f, y + b * f) || !inne(x + a * (f + 4), y + b * (f + 4))) continue;
        let m = 0, o = 0; for (let i = 0; i < 5; i++) { const v = vem(x + a * (f + i), y + b * (f + i)); if (v === 2) m++; else if (v === 1) o++; }
        if (!o) s += EGNA[m]; if (!m) s += ANDRAS[o];
      }
      if (s > bast) { bast = s; val = [x, y]; }
    }
    upptagen = false;
    if (!val) { slut = true; return lage("lika"); }
    lagg(...val, 2); if (!slut) lage("tur");
  }
  function nytt() {
    klockor.forEach(clearTimeout); klockor = []; anim.clear(); grupp.clear(); ringar.clear(); stenar.clear(); marke.visible = false; slut = upptagen = false; nara = null; vill();
    if (forsta) START.forEach(([x, y], i) => lagg(x, y, i % 2 ? 2 : 1, true));
    r3.shadowMap.needsUpdate = true; lage("tur");
  }
  function drag(x, y) {
    if (upptagen) return; if (slut) { forsta = false; return nytt(); }
    if (!inne(x, y) || vem(x, y)) return;
    forsta = false; lagg(x, y, 1); if (slut) return;
    if (stenar.size === N * N) { slut = true; return lage("lika"); }
    upptagen = true; lage("tanker"); sen(datorn, 760);
  }

  // ---- Kameran ----
  let w = 1, h = 1, smal = false, p = 1, vrid = 0, lut = 0, nara = null, behov = 3, zoom = 1, mitt = null;
  const MAX = 3.6;
  const nu = { x: 0, z: 0, d: 40, lut: 1, vrid: 0 }, mal = { ...nu };
  function hem() {
    // Pixlar per ruta vid brädets mitt avgör avståndet: på telefonen närmare, så att det går att träffa.
    const ppr = smal ? Math.min(w / 18, h / 37) : Math.min(w * .5 / 27, h / 31), d = h / 2 / Math.tan(MathUtils.degToRad(15)) / ppr;
    return smal ? { x: 2.2, z: 1.4, d, lut: .7, vrid: -.3 } : { x: 0, z: 0, d, lut: .9, vrid: -.44 };
  }
  function vill() {
    const a = hem(), t = lugn ? 1 : mjuk(p); // sveps papperet in börjar kameran nere vid stenarna
    if (nara) Object.assign(mal, { x: nara.x, z: nara.z, d: a.d * .62, lut: 1.02, vrid: a.vrid - .3 });
    else Object.assign(mal, { x: (mitt?.x ?? a.x) + (1 - t) * 2, z: (mitt?.z ?? a.z) + (1 - t) * 2, d: a.d * (.5 + .5 * t) / zoom, lut: a.lut + (1 - t) * .24 + lut, vrid: a.vrid + (1 - t) * 1.5 + vrid });
    behov = 2; vack();
  }
  /* Zoom 1 är hela brädet, som när sidan öppnas. vid: punkten på brädet som ska ligga stilla under fingrarna. */
  function zooma(z, vid) {
    const forr = zoom, a = hem(); zoom = klam(z, 1, MAX);
    if (zoom < 1.02) { zoom = 1; mitt = null; }
    else { mitt ??= { x: a.x, z: a.z }; if (vid) { const k = 1 - forr / zoom; mitt.x += (vid.x - mitt.x) * k; mitt.z += (vid.z - mitt.z) * k; } hall(); }
    if ((forr > 1) !== (zoom > 1) || zoom === MAX || forr === MAX) zoomad(zoom, MAX);
    spoke.visible = false; vill();
  }
  const hall = () => { mitt.x = klam(mitt.x, -9, 9); mitt.z = klam(mitt.z, -9, 9); };
  function flytta(fran, till) { if (fran && till && mitt) { mitt.x += klam(fran.x - till.x, -4, 4); mitt.z += klam(fran.z - till.z, -4, 4); hall(); vill(); Object.assign(nu, { x: mal.x, z: mal.z }); } }
  /* Knappen zoomar mot partiet: mitten av stenarna. */
  function tyngd() { let x = 0, z = 0; for (const k of stenar.keys()) { const [a, b] = k.split(","); x += a - HALV; z += b - HALV; } const n = stenar.size || 1; return { x: x / n, z: z / n }; }
  function storlek() {
    const r = duk.parentElement.getBoundingClientRect(); w = Math.max(1, r.width); h = Math.max(1, r.height); smal = w < 900;
    r3.setPixelRatio(skarpa); r3.setSize(w, h, false); kam.aspect = w / h;
    const cx = smal ? .5 : .72, cy = smal ? .27 : .42; kam.setViewOffset(w, h, (.5 - cx) * w, (.5 - cy) * h, w, h);
    vill(); Object.assign(nu, mal);
  }
  function stall() { scen.fog.near = nu.d * 1.15; scen.fog.far = nu.d * 1.15 + 85; const s = Math.sin(nu.lut), c = Math.cos(nu.lut); kam.position.set(nu.x + Math.sin(nu.vrid) * s * nu.d, c * nu.d, nu.z + Math.cos(nu.vrid) * s * nu.d); kam.up.set(0, 1, 0); kam.lookAt(nu.x, 0, nu.z); }

  // Ritar bara när något rör sig. Går det trögt sänks skärpan.
  let igang = false, forra = 0, sega = 0;
  function vack() { if (!igang) { igang = true; forra = 0; requestAnimationFrame(bild); } }
  function bild(t) {
    const ms = forra ? t - forra : 16, dt = Math.min(.05, ms / 1000); forra = t;
    if (ms > 34 && ms < 400) { if (++sega > 14 && skarpa > 1) { sega = 0; skarpa = Math.max(1, skarpa - .5); r3.setPixelRatio(skarpa); r3.setSize(w, h, false); } } else sega = Math.max(0, sega - .5);
    for (const a of [...anim]) if (!a()) anim.delete(a);
    const k = 1 - Math.exp(-dt * (nara ? 2.4 : 8)); let rest = 0; for (const n in mal) { const s = mal[n] - nu[n]; nu[n] += s * k; rest += Math.abs(s); }
    stall(); r3.render(scen, kam);
    if (rest > .002 || anim.size || behov-- > 0) requestAnimationFrame(bild); else igang = false;
  }

  // ---- Fingrar och mus: tryck lägger en sten, dra med musen vrider. Svep med fingret hör till sidan. ----
  const strale = new Raycaster(), plan = new Plane(new Vector3(0, 1, 0), -.1), traff = new Vector3();
  function punkt(e) {
    const r = duk.getBoundingClientRect(); stall(); kam.updateMatrixWorld();
    strale.setFromCamera(new Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), kam);
    return strale.ray.intersectPlane(plan, traff) ? { x: traff.x, z: traff.z } : null;
  }
  function ruta(e) {
    if (!punkt(e)) return null;
    const fx = traff.x + HALV, fy = traff.z + HALV;
    if (forsta && !slut && e.pointerType !== "mouse" && Math.hypot(fx - VINST[0], fy - VINST[1]) < 1.7) return VINST; // tummen får missa lite
    const x = Math.round(fx), y = Math.round(fy); return inne(x, y) ? [x, y] : null;
  }
  let nere = null;
  duk.addEventListener("pointerdown", (e) => { nere = { x: e.clientX, y: e.clientY, v: vrid, l: lut, dragit: false, vrider: zoom === 1 || e.shiftKey, sist: e }; if (e.pointerType === "mouse") duk.setPointerCapture(e.pointerId); });
  duk.addEventListener("pointermove", (e) => {
    if (e.pointerType !== "mouse") return;
    if (nere) { const dx = e.clientX - nere.x, dy = e.clientY - nere.y; if (Math.hypot(dx, dy) > 6) nere.dragit = true; if (nere.dragit && !nere.vrider) { flytta(punkt(nere.sist), punkt(e)); nere.sist = e; } else if (nere.dragit) { vrid = nere.v - dx * .006; lut = klam(nere.l - dy * .004, -.75, .36); spoke.visible = false; vill(); } return; }
    const r = !slut && !upptagen && ruta(e), ok = r && !vem(...r); if (ok) spoke.position.set(r[0] - HALV, HOJD, r[1] - HALV);
    if (ok || spoke.visible) { behov = 1; vack(); } spoke.visible = !!ok; duk.style.cursor = ok || slut ? "pointer" : "grab";
  });
  duk.addEventListener("pointerleave", () => { spoke.visible = false; behov = 1; vack(); });
  duk.addEventListener("pointerup", () => { if (nere?.dragit) sen(() => { nere = null; }, 0); });
  duk.addEventListener("click", (e) => { const dragit = nere?.dragit; nere = null; if (dragit) return; const r = ruta(e); if (r || slut) drag(...(r || [0, 0])); });

  // Två fingrar zoomar och flyttar. När brädet är inzoomat flyttar ett finger det i stället för att byta app.
  let nyp = null, finger = null;
  const par = (t) => { const [a, b] = t; return { l: Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY), m: { clientX: (a.clientX + b.clientX) / 2, clientY: (a.clientY + b.clientY) / 2 } }; };
  duk.addEventListener("touchstart", (e) => { if (e.touches.length === 2) { e.preventDefault(); nyp = par(e.touches); finger = null; } else if (zoom > 1 && e.touches.length === 1) finger = e.touches[0]; }, { passive: false });
  duk.addEventListener("touchmove", (e) => {
    if (nyp && e.touches.length === 2) {
      e.preventDefault(); const n = par(e.touches), vid = punkt(n.m); if (zoom > 1) flytta(punkt(nyp.m), vid); zooma(zoom * n.l / nyp.l, vid); Object.assign(nu, mal); nyp = n;
    } else if (finger && e.touches.length === 1) { if (e.cancelable) e.preventDefault(); flytta(punkt(finger), punkt(e.touches[0])); finger = e.touches[0]; }
  }, { passive: false });
  duk.addEventListener("touchend", (e) => { if (nyp && e.touches.length < 2) { e.preventDefault(); nyp = null; } finger = zoom > 1 && e.touches.length === 1 ? e.touches[0] : null; }, { passive: false });
  duk.addEventListener("touchcancel", () => { nyp = finger = null; });
  duk.addEventListener("wheel", (e) => { if (!e.ctrlKey && !e.metaKey) return; e.preventDefault(); zooma(zoom * Math.exp(-e.deltaY * .008), punkt(e)); }, { passive: false }); // nyp på styrplattan

  new ResizeObserver(storlek).observe(duk.parentElement);
  storlek(); nytt();
  return { svep(v) { if (Math.abs(v - p) > .0005) { p = v; vill(); } }, vinn: () => drag(...VINST), zooma(k) { if (k > 1 && zoom === 1) mitt = tyngd(); zooma(k ? zoom * k : 1); }, get zoom() { return zoom; } };
}
