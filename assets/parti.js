/* Brädet på de egna spelsidorna (/sv/luffarschack/ och /gomoku/). Samma bräde som på startsidan, men utan svepet (hem.js). */
(function () {
  "use strict";
  var duk = document.getElementById("brade"), status = document.getElementById("status"), knappar = document.getElementById("zoom");
  var T = JSON.parse(duk.dataset.text), sp = status.querySelectorAll(".spelare"), ord = status.querySelector("b"), brade = null;
  function lage(n) {
    ord.textContent = T[n];
    if (n === "vann" || n === "forlorade" || n === "lika") { var s = document.createElement("small"); s.textContent = T.vidare; ord.appendChild(s); }
    sp[0].classList.toggle("vila", n === "tanker" || n === "forlorade");
    sp[1].classList.toggle("vila", n === "tur" || n === "vann");
  }
  function zoomad(z, max) { knappar.classList.toggle("nara", z > 1); knappar.querySelector('[data-z="1.7"]').disabled = z >= max; duk.classList.toggle("nara", z > 1); }
  knappar.addEventListener("click", function (e) { var b = e.target.closest("button"); if (b && brade) brade.zooma(+b.dataset.z); });
  import("/assets/brade.js").then(function (m) {
    return m.skapa(duk, { lage: lage, zoomad: zoomad, lugn: matchMedia("(prefers-reduced-motion: reduce)").matches });
  }).then(function (b) { brade = b; duk.classList.add("klar"); window.klokrBrade = b; })
    .catch(function () { duk.remove(); status.hidden = knappar.hidden = true; }); // ingen WebGL: stillbilden får vara kvar
})();
