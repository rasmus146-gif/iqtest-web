/* Språkvalet sparas, och hjärnan följer musen lite på galleriets framsida. */
(function () {
  "use strict";
  document.querySelectorAll("[data-lang]").forEach(function (a) {
    a.addEventListener("click", function () { try { localStorage.setItem("klokr-lang", a.dataset.lang); } catch (e) {} });
  });
  var natt = document.querySelector("[data-natt]"), scen = natt && natt.querySelector(".brain-stage");
  if (!scen || !matchMedia("(hover: hover) and (prefers-reduced-motion: no-preference)").matches) return;
  natt.addEventListener("pointermove", function (e) {
    var r = natt.getBoundingClientRect();
    scen.style.setProperty("--px", ((e.clientX - r.left) / r.width - .5) * 26 + "px");
    scen.style.setProperty("--py", ((e.clientY - r.top) / r.height - .5) * 20 + "px");
  });
})();
