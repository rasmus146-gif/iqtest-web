/* Svepet mellan apparna. Allt på sidan styrs av hur långt träet är draget (--p, 0 till 1). */
(function () {
  "use strict";
  var rot = document.documentElement, kropp = document.body, svep = document.getElementById("svep");
  var varldar = [document.getElementById("varld-0"), document.getElementById("varld-1")];
  var duk = document.getElementById("brade"), status = document.getElementById("status");
  var toner = [].slice.call(document.querySelectorAll("[data-ton]")), lankar = [].slice.call(document.querySelectorAll(".docka [data-till]"));
  var lugn = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var app = svep ? +svep.dataset.start : 0, p = app, brade = null, hamtat = false, titlar = {};

  document.querySelectorAll("[data-lang]").forEach(function (a) {
    a.addEventListener("click", function () { try { localStorage.setItem("klokr-lang", a.dataset.lang); } catch (e) {} });
  });

  if (!svep) return; // provets egen sida har bara språkvalet

  function langst() { return svep.scrollWidth - svep.clientWidth; }

  function rita() {
    p = Math.min(1, Math.max(0, svep.scrollLeft / (langst() || 1)));
    rot.style.setProperty("--p", p.toFixed(4));
    var kant = varldar[1].getBoundingClientRect().left + 24; // toppen byter ton när kanten når den
    toner.forEach(function (e) { var r = e.getBoundingClientRect(); e.classList.toggle("ljus", r.left + r.width * .4 > kant); });
    if (brade) brade.svep(p);
    if (p > .02) hamta();
    var nu = p > .5 ? 1 : 0;
    if (nu !== app) { byt(nu); if (!nu && brade && brade.zoom > 1) brade.zooma(0); }
  }

  /* Byter app: innehållet under svepet, färgerna, adressen och språklänkarna. */
  function byt(nu) {
    app = nu;
    kropp.dataset.app = nu;
    document.querySelectorAll("[data-for]").forEach(function (e) { e.hidden = +e.dataset.for !== nu; });
    varldar.forEach(function (v, i) { v.querySelector(".ord").inert = i !== nu; });
    lankar.forEach(function (a, i) { if (i === nu) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
    document.querySelectorAll("[data-lang]").forEach(function (a) {
      a.setAttribute("href", a.getAttribute("href").replace(/femirad\//, "").replace(/(\?|$)/, (nu ? "femirad/" : "") + "$1"));
    });
    var farg = document.querySelector('meta[name="theme-color"]');
    if (farg) farg.content = nu ? "#1D110A" : "#070C26";
    clearTimeout(byt.t);
    byt.t = setTimeout(function () { // först när svepet har lagt sig, så att adressen inte hoppar
      var h = lankar[nu].getAttribute("href");
      if (location.pathname !== h.split("?")[0]) history.replaceState(null, "", h);
      document.title = titlar[nu] || (titlar[nu] = document.title);
    }, 350);
  }

  function till(i, mjukt) {
    svep.scrollTo({ left: i ? langst() : 0, behavior: mjukt && !lugn ? "smooth" : "instant" });
  }
  document.querySelectorAll("[data-till]").forEach(function (a) {
    a.addEventListener("click", function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      if (scrollY > 40) scrollTo({ top: 0, behavior: lugn ? "instant" : "smooth" });
      till(+a.dataset.till, true);
    });
  });
  addEventListener("keydown", function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey || (e.key !== "ArrowLeft" && e.key !== "ArrowRight")) return;
    if (e.target.closest && e.target.closest(".remsa")) return;
    e.preventDefault(); till(e.key === "ArrowRight" ? 1 : 0, true);
  });

  // Mus: dra i natten eller i träkanten. (På brädet vrider musen kameran i stället.)
  var tag = null;
  svep.addEventListener("pointerdown", function (e) {
    if (e.pointerType !== "mouse" || e.button || e.target.closest("a") || (app === 1 && e.target === duk)) return;
    tag = { x: e.clientX, s: svep.scrollLeft, drog: false };
    e.preventDefault();
  });
  addEventListener("pointermove", function (e) {
    if (!tag) return;
    if (Math.abs(e.clientX - tag.x) > 5) { tag.drog = true; svep.classList.add("drar"); }
    if (tag.drog) svep.scrollLeft = tag.s - (e.clientX - tag.x) * 1.25;
  });
  addEventListener("pointerup", function (e) {
    if (!tag) return;
    var t = tag, dx = e.clientX - t.x; tag = null;
    if (t.drog) { till(dx < -60 ? 1 : dx > 60 ? 0 : app, true); setTimeout(function () { svep.classList.remove("drar"); }, lugn ? 0 : 520); }
  });
  // Tryck på träkanten som sticker fram, eller på natten bakom den
  svep.addEventListener("click", function (e) {
    var kant = varldar[1].getBoundingClientRect().left;
    if (app === 0 && e.clientX > kant && !e.target.closest("a")) { e.stopPropagation(); till(1, true); }
  }, true);

  // ---- Brädet i 3D hämtas när sidan är klar, eller så fort den dras ----
  var T = JSON.parse(duk.dataset.text), sp = status.querySelectorAll(".spelare"), ord = status.querySelector("b");
  function lage(n) {
    ord.textContent = T[n];
    if (n === "vann" || n === "forlorade" || n === "lika") { var s = document.createElement("small"); s.textContent = T.vidare; ord.appendChild(s); }
    sp[0].classList.toggle("vila", n === "tanker" || n === "forlorade");
    sp[1].classList.toggle("vila", n === "tur" || n === "vann");
  }
  // Zoomen: två fingrar på brädet, eller knapparna
  var knappar = document.getElementById("zoom");
  function zoomad(z, max) { knappar.classList.toggle("nara", z > 1); knappar.querySelector('[data-z="1.7"]').disabled = z >= max; duk.classList.toggle("nara", z > 1); }
  knappar.addEventListener("click", function (e) { var b = e.target.closest("button"); if (b && brade) brade.zooma(+b.dataset.z); });
  function hamta() {
    if (hamtat) return;
    hamtat = true;
    import("/assets/brade.js").then(function (m) {
      return m.skapa(duk, { lage: lage, lugn: lugn, zoomad: zoomad }); // väntar in träet, så att brädet tonas in färdigt
    }).then(function (b) {
      brade = b; brade.svep(p); duk.classList.add("klar"); window.klokrBrade = brade;
    }).catch(function () { // ingen WebGL: stillbilden bakom får vara kvar
      duk.remove(); status.hidden = document.getElementById("zoom").hidden = true;
    });
  }

  // ---- Hjärnan följer musen lite ----
  var hjarna = varldar[0].querySelector(".brain-stage");
  if (!lugn && matchMedia("(hover: hover)").matches) varldar[0].addEventListener("pointermove", function (e) {
    hjarna.style.setProperty("--px", (e.clientX / innerWidth - .5) * 26 + "px");
    hjarna.style.setProperty("--py", (e.clientY / innerHeight - .5) * 20 + "px");
  });

  var vantar = false;
  svep.addEventListener("scroll", function () { if (!vantar) { vantar = true; requestAnimationFrame(function () { vantar = false; rita(); }); } }, { passive: true });
  addEventListener("resize", function () { till(app, false); rita(); });

  titlar[app] = document.title;
  titlar[1 - app] = svep.dataset.andra;
  varldar.forEach(function (v, i) { v.querySelector(".ord").inert = i !== app; });
  till(app, false); rita();
  // I Fem i rad hämtas brädet genast. I Klokr väntar det tills sidan är klar och ingen rör den, och med datasparläge tills man sveper.
  if (app) hamta();
  else if (!(navigator.connection && navigator.connection.saveData)) addEventListener("load", function () { setTimeout(function () { (window.requestIdleCallback || setTimeout)(hamta, { timeout: 4000 }); }, 1500); });
  // En liten vink från träet, så att man förstår att det går att dra fram
  if (!app && !lugn) setTimeout(function () { if (!app && p < .01 && !tag) { varldar[1].classList.add("vink"); varldar[1].addEventListener("animationend", function () { varldar[1].classList.remove("vink"); }); } }, 2600);
})();
