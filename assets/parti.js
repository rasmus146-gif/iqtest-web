/* Fem i rad på det rutade papperet: hela papperet är brädet. Spelaren har kryss, datorn ringar.
   Rutor under text och nära den rivna kanten går inte att spela på. */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg", RIKT = [[1, 0], [0, 1], [1, 1], [1, -1]];
  // Första ställningen: ett kryss till på (2, 2) eller (2, 0) räcker. Offset från mitten, kryss och ring
  // varannan gång. Den liggande används när papperet är lågt.
  var START = [
    { drag: [[0, 0], [1, 0], [-1, -1], [0, 1], [1, 1], [2, 0], [-2, -2], [-3, -3]], vinst: [2, 2] },
    { drag: [[0, 0], [0, -1], [-1, 0], [1, 1], [1, 0], [-1, 1], [-2, 0], [-3, 0]], vinst: [2, 0] }
  ];

  function Parti(host) {
    var svg = host.querySelector("svg"), status = document.querySelector(host.dataset.status);
    var T = JSON.parse(host.dataset.text), plan = document.querySelector(host.dataset.plan);
    var C, spelbar, brade, slut, min, W, tider = [], markor = null, forsta = true;
    var lager = ["ljus", "over", "drag"].map(function (n) { return ny("g", { class: n }, svg); });

    function ny(namn, attr, till) {
      var e = document.createElementNS(NS, namn);
      for (var k in attr) e.setAttribute(k, attr[k]);
      if (till) till.appendChild(e);
      return e;
    }
    function nyckel(x, y) { return x + "," + y; }
    function sag(t) { if (status) status.textContent = t; }
    function sen(f, ms) { tider.push(setTimeout(f, ms)); }

    function mat() {
      var r = host.getBoundingClientRect();
      C = parseFloat(getComputedStyle(host).getPropertyValue("--ruta")) || 38;
      W = r.width;
      svg.setAttribute("viewBox", "0 0 " + r.width + " " + r.height);
      var hinder = [].map.call(document.querySelectorAll(host.dataset.hinder), function (e) {
        var b = e.getBoundingClientRect();
        return [b.left - r.left - 6, b.top - r.top - 6, b.right - r.left + 6, b.bottom - r.top + 6];
      });
      var kant = { v: +host.dataset.v || 0, u: 34, n: 44 };
      if (matchMedia("(max-width: 899px)").matches) kant.v = 0;
      spelbar = new Set();
      for (var x = 0; (x + 1) * C <= r.width; x++) for (var y = 0; (y + 1) * C <= r.height; y++) {
        var a = x * C, b = y * C;
        if (a < kant.v || b < kant.u || b + C > r.height - kant.n) continue;
        if (hinder.some(function (h) { return a < h[2] && a + C > h[0] && b < h[3] && b + C > h[1]; })) continue;
        spelbar.add(nyckel(x, y));
      }
      var p = (plan || host).getBoundingClientRect();
      min = [Math.floor((p.left + p.width / 2 - r.left) / C), Math.floor((p.top + p.height / 2 - r.top) / C)];
    }

    // Lite ojämna streck, som med penna. Alla streck har längden 1 så att de kan ritas fram.
    function sk() { return (Math.random() - .5) * C * .13; }
    function streck(d, klass, dr) { var p = ny("path", { d: d, pathLength: 1, class: "streck " + klass }, lager[2]); p.style.animationDelay = dr + "ms"; }
    function rita(x, y, vem) {
      var a = x * C + C / 2, b = y * C + C / 2, r = C * .29;
      if (vem === 1) {
        streck("M" + (a - r + sk()) + " " + (b - r + sk()) + "Q" + (a + sk()) + " " + (b + sk()) + " " + (a + r + sk()) + " " + (b + r + sk()), "kryss", 0);
        streck("M" + (a + r + sk()) + " " + (b - r + sk()) + "Q" + (a + sk()) + " " + (b + sk()) + " " + (a - r + sk()) + " " + (b + r + sk()), "kryss", 170);
      } else {
        var d = "", v0 = -1.9 + Math.random() * .5, rx = r * 1.06, ry = r * (.96 + Math.random() * .08);
        for (var i = 0; i <= 26; i++) {
          var v = v0 + i / 26 * 6.62, w = 1 + i / 26 * .05;
          d += (i ? "L" : "M") + (a + Math.cos(v) * rx * w).toFixed(1) + " " + (b + Math.sin(v) * ry * w).toFixed(1);
        }
        streck(d, "ring", 0);
      }
    }
    function stryk(rad) {
      var a = rad[0], b = rad[rad.length - 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), dx = (b[0] - a[0]) / l * C * .5, dy = (b[1] - a[1]) / l * C * .5;
      ny("path", { class: "streck penna", pathLength: 1, style: "stroke-width:" + C * .72,
        d: "M" + (a[0] * C + C / 2 - dx) + " " + (a[1] * C + C / 2 - dy) + "L" + (b[0] * C + C / 2 + dx) + " " + (b[1] * C + C / 2 + dy) }, lager[0]);
    }

    function fem(x, y, vem) {
      for (var i = 0; i < 4; i++) {
        var rad = [[x, y]], dx = RIKT[i][0], dy = RIKT[i][1], n;
        for (n = 1; brade.get(nyckel(x + dx * n, y + dy * n)) === vem; n++) rad.push([x + dx * n, y + dy * n]);
        for (n = 1; brade.get(nyckel(x - dx * n, y - dy * n)) === vem; n++) rad.unshift([x - dx * n, y - dy * n]);
        if (rad.length >= 5) return rad;
      }
      return null;
    }
    function lagg(x, y, vem) {
      brade.set(nyckel(x, y), vem);
      rita(x, y, vem);
      var rad = fem(x, y, vem);
      if (rad) { slut = true; sen(function () { stryk(rad); }, 380); sag(vem === 1 ? T.vann : T.forlorade); }
      else if (brade.size >= spelbar.size) { slut = true; sag(T.lika); }
      return slut;
    }

    // Datorn: varje möjlig femma genom rutan ger poäng efter hur många egna eller andras den redan har.
    var EGNA = [1, 12, 120, 1600, 1e6], ANDRAS = [1, 10, 100, 1300, 1e5];
    function varde(x, y) {
      var s = Math.random();
      RIKT.forEach(function (d) {
        for (var f = -4; f <= 0; f++) {
          var m = 0, o = 0, ok = true;
          for (var i = 0; i < 5; i++) {
            var k = nyckel(x + d[0] * (f + i), y + d[1] * (f + i)), v = brade.get(k);
            if (v === 2) m++; else if (v === 1) o++; else if (!spelbar.has(k)) { ok = false; break; }
          }
          if (ok && !o) s += EGNA[m];
          if (ok && !m) s += ANDRAS[o];
        }
      });
      return s;
    }
    function datorn() {
      var bast = -1, val = null;
      spelbar.forEach(function (k) {
        if (brade.has(k)) return;
        var p = k.split(","), v = varde(+p[0], +p[1]);
        if (v > bast) { bast = v; val = p; }
      });
      if (val && !lagg(+val[0], +val[1], 2)) { sag(T.tur); tankar = false; }
    }

    var tankar = false;
    /* Den första ställning som ryms, i mitten eller någon ruta därifrån (då flyttas mitten). */
    function passande() {
      var flytt = [[0, 0], [0, -1], [0, 1], [1, 0], [1, -1], [-1, 0], [2, 0], [0, 2], [0, -2]];
      for (var i = 0; i < START.length; i++) for (var j = 0; j < flytt.length; j++) {
        var m = [min[0] + flytt[j][0], min[1] + flytt[j][1]];
        if (START[i].drag.concat([START[i].vinst]).every(function (p) { return spelbar.has(nyckel(m[0] + p[0], m[1] + p[1])); })) {
          min = m;
          return START[i];
        }
      }
      return null;
    }
    function nytt() {
      tider.forEach(clearTimeout); tider = [];
      lager.forEach(function (g) { g.textContent = ""; });
      brade = new Map(); slut = false; tankar = false; visaMarkor(null);
      mat();
      var start = forsta && passande();
      if (start) {
        tankar = true;
        start.drag.forEach(function (p, i) { sen(function () { lagg(min[0] + p[0], min[1] + p[1], i % 2 ? 2 : 1); }, 500 + i * 230); });
        sen(function () { tankar = false; }, 500 + start.drag.length * 230);
        sag(T.start);
      } else sag(T.borja);
      forsta = false;
    }
    function drag(x, y) {
      if (slut) { nytt(); return; }
      if (tankar || !spelbar.has(nyckel(x, y)) || brade.has(nyckel(x, y))) return;
      visaMarkor(null);
      if (lagg(x, y, 1)) return;
      tankar = true; sag(T.tanker); sen(datorn, 620);
    }

    function ruta(e) { var r = host.getBoundingClientRect(); return [Math.floor((e.clientX - r.left) / C), Math.floor((e.clientY - r.top) / C)]; }
    function visaMarkor(p) {
      markor = p; lager[1].textContent = "";
      var ok = p && !slut && !tankar && spelbar.has(nyckel(p[0], p[1])) && !brade.has(nyckel(p[0], p[1]));
      host.classList.toggle("kan", !!(ok || (p && slut)));
      if (ok) ny("rect", { x: p[0] * C + 2, y: p[1] * C + 2, width: C - 3, height: C - 3, rx: 3 }, lager[1]);
    }
    host.addEventListener("click", function (e) { var p = ruta(e); drag(p[0], p[1]); });
    host.addEventListener("pointermove", function (e) { if (e.pointerType === "mouse") visaMarkor(ruta(e)); });
    host.addEventListener("pointerleave", function () { visaMarkor(null); });
    host.addEventListener("keydown", function (e) {
      var d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
      if (d) { var m = markor || min; visaMarkor([m[0] + d[0], m[1] + d[1]]); }
      else if (e.key === "Enter" || e.key === " ") { var p = markor || min; drag(p[0], p[1]); if (!slut) visaMarkor(p); }
      else return;
      e.preventDefault();
    });
    addEventListener("resize", function () { if (Math.abs(host.getBoundingClientRect().width - W) > 2) { forsta = true; nytt(); } });
    nytt();
  }

  function init() { document.querySelectorAll("[data-parti]").forEach(function (h) { new Parti(h); }); }
  // Vänta in typsnitten: de avgör vilka rutor som ligger under texten.
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(init);
})();
