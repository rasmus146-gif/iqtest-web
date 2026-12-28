// Gör frågorna på sidan till ett prov, en fråga i taget. Allt räknas här, inget sparas och inget skickas.
(function () {
  var prov = document.getElementById("provet");
  if (!prov) return;
  var fragor = Array.prototype.slice.call(prov.querySelectorAll("article.fraga"));
  if (!fragor.length) return;
  var vag = prov.querySelector(".vagen"), slut = prov.querySelector(".resultat");
  var plats = 0, ratt = 0, missar = [];
  prov.classList.add("js");

  function el(tagg, text, klass) {
    var e = document.createElement(tagg);
    if (text) e.textContent = text;
    if (klass) e.className = klass;
    return e;
  }

  fragor.forEach(function (f) {
    var lista = f.querySelector(".svar"), facit = f.querySelector("details"), inne = facit.querySelector(".facit");
    var status = el("p", "", "status");
    status.setAttribute("role", "status");
    var nasta = el("button", "", "knapp");
    nasta.type = "button";
    nasta.hidden = true;
    var svaret = el("div", "", "svaret");
    svaret.hidden = true;
    svaret.appendChild(inne);
    facit.replaceWith(status, svaret, nasta);
    Array.prototype.forEach.call(lista.children, function (li) {
      var knapp = el("button", li.textContent);
      knapp.type = "button";
      li.textContent = "";
      li.appendChild(knapp);
      knapp.addEventListener("click", function () { svara(f, li); });
    });
    nasta.addEventListener("click", function () { visa(plats + 1); });
    lasvy(inne);
  });

  // Hänvisningen öppnar källans text med det citerade stället framrullat.
  function lasvy(inne) {
    var ruta = inne.querySelector("dialog.kalla"), ref = inne.querySelector("a.ref");
    if (!ruta || !ruta.showModal) return;
    ref.setAttribute("role", "button");
    ref.addEventListener("click", function (h) {
      h.preventDefault();
      ruta.showModal();
      var text = ruta.querySelector(".text"), m = ruta.querySelector("mark");
      text.focus({ preventScroll: true });
      if (m) text.scrollTop += m.getBoundingClientRect().top - text.getBoundingClientRect().top - Math.max(16, (text.clientHeight - m.offsetHeight) / 3);
    });
    ref.addEventListener("keydown", function (h) { if (h.key === " ") { h.preventDefault(); ref.click(); } });
    ruta.querySelector("button").addEventListener("click", function () { ruta.close(); });
    ruta.addEventListener("click", function (h) { if (h.target === ruta) ruta.close(); });
  }

  function svara(f, valt) {
    var alla = f.querySelector(".svar").children, traff = valt.hasAttribute("data-ratt");
    Array.prototype.forEach.call(alla, function (li) {
      var knapp = li.firstChild;
      knapp.disabled = true;
      if (li.hasAttribute("data-ratt")) {
        li.classList.add("ratt");
        knapp.prepend(el("b", li === valt ? "Ditt svar, rätt" : "Rätt svar"));
      } else if (li === valt) {
        li.classList.add("fel");
        knapp.prepend(el("b", "Ditt svar, fel"));
      }
    });
    if (traff) ratt++; else missar.push(f.querySelector("h3").textContent);
    f.querySelector(".status").textContent = traff ? "Rätt." : "Fel.";
    f.querySelector(".svaret").hidden = false;
    var nasta = f.querySelector(".knapp");
    nasta.textContent = plats === fragor.length - 1 ? "Se resultatet" : "Nästa fråga";
    nasta.hidden = false;
    vag.children[plats].classList.add("gjord");
  }

  function visa(n, utanFokus) {
    plats = n;
    fragor.forEach(function (f, i) { f.hidden = i !== n; });
    var klart = n === fragor.length;
    slut.hidden = !klart;
    if (klart) resultat();
    if (utanFokus) return;
    var mal = klart ? slut : fragor[n];
    mal.setAttribute("tabindex", "-1");
    mal.focus({ preventScroll: true });
    prov.scrollIntoView();
  }

  function resultat() {
    slut.textContent = "";
    slut.appendChild(el("h3", ratt + " av " + fragor.length + " rätt"));
    if (missar.length) {
      slut.appendChild(el("p", "De här frågorna blev fel:"));
      var ul = el("ul");
      missar.forEach(function (m) { ul.appendChild(el("li", m)); });
      slut.appendChild(ul);
    } else slut.appendChild(el("p", "Alla rätt."));
    slut.appendChild(el("p", "Det här är ett smakprov. Det säger inte hur det går på det riktiga provet."));
    var om = el("button", "Gör om frågorna", "knapp ljus");
    om.type = "button";
    om.addEventListener("click", function () { location.hash = "prova"; location.reload(); });
    slut.appendChild(om);
  }

  vag.hidden = false;
  visa(0, true);
})();
