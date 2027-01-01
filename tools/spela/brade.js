// Brädet: trä, brända linjer och stenar på en 2D-duk. Dra för att flytta, nyp eller hjul för att zooma, tryck för att välja.
const ZONES = { CENTER: 1, NEAR: 3, INSIDE: 5, OUTSIDE: 5, SEVEN: 7, NINE: 9 };
const MIN = 15, MAX = 76;
const LINE = "#24140C", GREEN = "#1E6B3A", RED = "#9E1B12";
const calm = matchMedia("(prefers-reduced-motion: reduce)");

const load = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });

/** Fyra speglade kopior, så att träets ådring går ihop i skarvarna. */
function mirrored(img) {
  const w = img.width, h = img.height, c = Object.assign(document.createElement("canvas"), { width: 2 * w, height: 2 * h }), g = c.getContext("2d");
  for (const [sx, sy] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) { g.setTransform(sx, 0, 0, sy, w, h); g.drawImage(img, 0, 0); }
  return c;
}

/**
 * `view` (sätts med show): { size, stones: Map, last, line, proposals, forbidden, zone, color, canPlay }. `onPick(x, y)` får rutan.
 * `insets()` ger höjden som skyltarna täcker uppe och nere.
 */
export async function createBoard(canvas, pictures, { onPick, insets }) {
  const [wood, table, black, white, blackRing, whiteRing] = await Promise.all(pictures.map(load));
  const g = canvas.getContext("2d", { alpha: false });
  const woodFill = g.createPattern(mirrored(wood), "repeat"), tableFill = g.createPattern(mirrored(table), "repeat");
  const cam = { x: 0, y: 0, c: 38 };
  let w = 0, h = 0, view = { size: 0, stones: new Map(), proposals: [], forbidden: [] }, mark = null, fresh = null, frame = 0, touched = false;

  const mid = () => { const { top, bottom } = insets(); return [w / 2, top + (h - top - bottom) / 2]; };
  const toScreen = (x, y) => { const [mx, my] = mid(); return [mx + (x - cam.x) * cam.c, my + (y - cam.y) * cam.c]; };
  const toCell = (sx, sy) => { const [mx, my] = mid(); return [cam.x + (sx - mx) / cam.c, cam.y + (sy - my) / cam.c]; };
  const redraw = () => { frame ||= requestAnimationFrame(draw); };
  const inside = (x, y) => view.size === 0 || Math.max(Math.abs(x), Math.abs(y)) <= (view.size - 1) / 2;

  function keep() {
    cam.c = Math.min(MAX, Math.max(MIN, cam.c));
    let far = (view.size - 1) / 2;
    if (!view.size) far = [...view.stones.keys()].reduce((m, k) => Math.max(m, ...k.split(",").map((n) => Math.abs(Number(n)))), 0) + 12;
    cam.x = Math.min(far, Math.max(-far, cam.x));
    cam.y = Math.min(far, Math.max(-far, cam.y));
  }

  /** Visar hela brädet, eller på det oändliga alla stenar. */
  function fit() {
    const { top, bottom } = insets();
    let x1 = -4, x2 = 4, y1 = -4, y2 = 4;
    if (view.size) { x2 = y2 = view.size / 2; x1 = y1 = -x2; }
    else for (const k of view.stones.keys()) { const [x, y] = k.split(",").map(Number); x1 = Math.min(x1, x - 2); x2 = Math.max(x2, x + 2); y1 = Math.min(y1, y - 2); y2 = Math.max(y2, y + 2); }
    Object.assign(cam, { x: (x1 + x2) / 2, y: (y1 + y2) / 2, c: Math.min((w - 16) / (x2 - x1 + .5), (h - top - bottom - 16) / (y2 - y1 + .7), view.size ? MAX : 46) });
    touched = false;
    keep(); redraw();
  }

  function stone(x, y, color, { ring = false, alpha = 1, scale = 1 } = {}) {
    const [sx, sy] = toScreen(x, y), img = color === 1 ? (ring ? blackRing : black) : (ring ? whiteRing : white);
    const iw = cam.c * 1.72 * scale, ih = iw * img.height / img.width;
    g.globalAlpha = alpha;
    g.drawImage(img, sx - iw / 2, sy - ih / 2, iw, ih);
    g.globalAlpha = 1;
  }

  function draw(now) {
    frame = 0;
    const c = cam.c, dpr = canvas.width / w, half = (view.size - 1) / 2;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.imageSmoothingQuality = "high";
    const [ox, oy] = toScreen(0, 0);
    woodFill.setTransform(new DOMMatrix([c / 46, 0, 0, c / 46, ox, oy]));
    let x1 = Math.ceil(toCell(0, 0)[0]), y1 = Math.ceil(toCell(0, 0)[1]), x2 = Math.floor(toCell(w, h)[0]), y2 = Math.floor(toCell(w, h)[1]);
    let left = 0, up = 0, right = w, down = h;
    if (view.size) {
      tableFill.setTransform(new DOMMatrix([.8, 0, 0, .8, 0, 0]));
      g.fillStyle = tableFill; g.fillRect(0, 0, w, h);
      const [bx, by] = toScreen(-half - .72, -half - .72), side = (view.size + .44) * c, edge = c * .34;
      g.save();
      Object.assign(g, { shadowColor: "rgba(8,3,0,.7)", shadowBlur: c * .7 * dpr, shadowOffsetX: c * .3 * dpr, shadowOffsetY: c * .42 * dpr, fillStyle: "#6b3f16" });
      g.fillRect(bx, by, side, side + edge);
      g.restore();
      g.fillStyle = woodFill; g.fillRect(bx, by, side, side + edge);
      g.fillStyle = "rgba(74,34,4,.5)"; g.fillRect(bx, by + side, side, edge); // framkanten ligger i skugga
      x1 = Math.max(x1, -half); y1 = Math.max(y1, -half); x2 = Math.min(x2, half); y2 = Math.min(y2, half);
      [left, up] = toScreen(-half, -half); [right, down] = toScreen(half, half);
    } else { g.fillStyle = woodFill; g.fillRect(0, 0, w, h); }

    g.strokeStyle = LINE; g.lineWidth = Math.max(1, c * .032);
    g.beginPath();
    for (let x = x1; x <= x2; x++) { const sx = toScreen(x, 0)[0]; g.moveTo(sx, up); g.lineTo(sx, down); }
    for (let y = y1; y <= y2; y++) { const sy = toScreen(0, y)[1]; g.moveTo(left, sy); g.lineTo(right, sy); }
    g.stroke();
    if (view.size) {
      const d = view.size === 19 ? 6 : 4;
      g.fillStyle = LINE;
      for (const x of [-d, 0, d]) for (const y of [-d, 0, d]) if (view.size === 19 || !(x === 0) === !(y === 0)) { g.beginPath(); g.arc(...toScreen(x, y), c * .09, 0, 7); g.fill(); }
    }
    if (ZONES[view.zone]) {
      const r = (ZONES[view.zone] - 1) / 2 + .46, [zx, zy] = toScreen(-r, -r);
      g.strokeStyle = GREEN; g.lineWidth = Math.max(2.5, c * .09); g.strokeRect(zx, zy, 2 * r * c, 2 * r * c);
    }
    g.strokeStyle = RED; g.lineWidth = Math.max(2, c * .075); g.lineCap = "round";
    g.beginPath();
    for (const [x, y] of view.forbidden) { const [sx, sy] = toScreen(x, y), r = c * .2; g.moveTo(sx - r, sy - r); g.lineTo(sx + r, sy + r); g.moveTo(sx + r, sy - r); g.lineTo(sx - r, sy + r); }
    g.stroke();

    const won = new Set();
    if (view.line) {
      const [[ax, ay], [bx, by]] = view.line, n = Math.max(Math.abs(bx - ax), Math.abs(by - ay));
      for (let i = 0; i <= n; i++) won.add(`${ax + (bx - ax) / n * i},${ay + (by - ay) / n * i}`);
    }
    // Raderna uppifrån, så att skuggan faller på stenen nedanför.
    const all = [...view.stones].map(([k, color]) => [...k.split(",").map(Number), color, k]).sort((a, b) => a[1] - b[1] || a[0] - b[0]);
    for (const [x, y, color, k] of all) {
      const t = fresh?.key === k ? Math.min(1, (now - fresh.at) / 170) : 1;
      if (t < 1) redraw();
      stone(x, y, color, { ring: won.size ? won.has(k) : view.last?.join() === k, scale: 1 + .28 * (1 - t) ** 2, alpha: .35 + .65 * t });
    }
    for (const [x, y] of view.proposals) stone(x, y, 1, { alpha: .62, ring: true });
    if (mark) {
      const [sx, sy] = toScreen(...mark), r = c * .62;
      if (view.canPlay === "PICK") stone(...mark, 1, { ring: true }); else stone(...mark, view.color || 1, { alpha: .72 });
      g.strokeStyle = RED; g.lineWidth = Math.max(2, c * .06);
      g.beginPath();
      for (const [dx, dy] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) { g.moveTo(sx + dx * r, sy + dy * r * .45); g.lineTo(sx + dx * r, sy + dy * r); g.lineTo(sx + dx * r * .45, sy + dy * r); }
      g.stroke();
    }
  }

  function zoom(f, sx, sy) {
    const [x, y] = toCell(sx, sy);
    cam.c *= f; keep();
    const [x3, y3] = toCell(sx, sy);
    cam.x += x - x3; cam.y += y - y3; touched = true;
    keep(); redraw();
  }

  // --- Fingrar, mus och tangenter ---
  const down = new Map();
  let moved = false;
  canvas.addEventListener("pointerdown", (e) => { canvas.setPointerCapture(e.pointerId); if (!down.size) moved = false; down.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY }); if (down.size > 1) moved = true; });
  canvas.addEventListener("pointermove", (e) => {
    const p = down.get(e.pointerId);
    if (!p) return;
    const before = [...down.values()].map((q) => [q.x, q.y]);
    p.x = e.clientX; p.y = e.clientY;
    if (Math.hypot(p.x - p.x0, p.y - p.y0) > 9) moved = true;
    if (!moved) return;
    const after = [...down.values()].map((q) => [q.x, q.y]);
    const avg = (l) => [l.reduce((s, q) => s + q[0], 0) / l.length, l.reduce((s, q) => s + q[1], 0) / l.length];
    const a = avg(before), b = avg(after), top = canvas.getBoundingClientRect();
    cam.x -= (b[0] - a[0]) / cam.c; cam.y -= (b[1] - a[1]) / cam.c; touched = true;
    if (after.length === 2) zoom(Math.hypot(after[0][0] - after[1][0], after[0][1] - after[1][1]) / Math.max(20, Math.hypot(before[0][0] - before[1][0], before[0][1] - before[1][1])), b[0] - top.left, b[1] - top.top);
    keep(); redraw();
  });
  const up = (e) => {
    const p = down.get(e.pointerId);
    down.delete(e.pointerId);
    if (!p || moved || e.type !== "pointerup") return;
    const box = canvas.getBoundingClientRect(), [x, y] = toCell(e.clientX - box.left, e.clientY - box.top).map(Math.round);
    if (inside(x, y)) onPick(x + 0, y + 0);
  };
  canvas.addEventListener("pointerup", up);
  canvas.addEventListener("pointercancel", up);
  canvas.addEventListener("wheel", (e) => { e.preventDefault(); const b = canvas.getBoundingClientRect(); zoom(Math.exp(-e.deltaY * (e.ctrlKey ? .01 : .0016)), e.clientX - b.left, e.clientY - b.top); }, { passive: false });
  canvas.addEventListener("keydown", (e) => {
    const step = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (e.key === "+" || e.key === "-") return zoom(e.key === "+" ? 1.2 : 1 / 1.2, ...mid());
    if ((e.key === "Enter" || e.key === " ") && mark) { e.preventDefault(); return onPick(...mark); }
    if (!step) return;
    e.preventDefault();
    const from = mark || view.last || [0, 0], to = [from[0] + step[0], from[1] + step[1]];
    if (inside(...to)) { onPick(...to, true); reveal(to); }
  });

  /** Flyttar brädet om rutan ligger utanför det synliga. */
  function reveal([x, y]) {
    const [sx, sy] = toScreen(x, y), { top, bottom } = insets(), m = cam.c;
    if (sx < m || sx > w - m || sy < top + m || sy > h - bottom - m) { cam.x = x; cam.y = y; keep(); redraw(); }
  }

  new ResizeObserver(() => {
    w = canvas.clientWidth; h = canvas.clientHeight;
    if (!w || !h) return;
    const dpr = Math.min(3, devicePixelRatio || 1);
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
    if (touched) { keep(); draw(performance.now()); } else { fit(); draw(performance.now()); }
  }).observe(canvas);

  return {
    fit, at: toScreen,
    /** Ytan runt brädet har ändrats (valrutan kom eller gick). */
    resettle() { if (!touched && w) fit(); },
    zoom: (f) => zoom(f, ...mid()),
    setMark(m) { mark = m; redraw(); },
    /** Visar ett nytt läge. En ny sten faller på plats, och brädet följer med om den ligger utanför. */
    show(next) {
      const first = view.stones.size === 0 && next.stones.size > 1, newBoard = next.size !== view.size, key = next.last?.join();
      const added = key && !view.stones.has(key) && next.stones.size === view.stones.size + 1;
      view = next;
      if (added && !calm.matches) fresh = { key, at: performance.now() };
      if (w && (newBoard || first || next.stones.size === 0)) fit();
      else if (w && added) reveal(next.last);
      redraw();
    },
  };
}
