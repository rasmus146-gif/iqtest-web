// Finns appen öppnas den på köpsidan med skolpriset, annars Google Play. Skolans namn ur adressen (?s=) följer med till Play.
(function () {
  "use strict";
  var knapp = document.getElementById("hamta"), skola = new URLSearchParams(location.search).get("s") || "";
  if (!/^[a-z0-9-]{1,40}$/.test(skola)) skola = "";
  var fran = "utm_source=skola&utm_medium=affisch" + (skola ? "&utm_campaign=" + skola : "");
  var butik = "https://play.google.com/store/apps/details?id=se.klokr.lastbil&referrer=" + encodeURIComponent(fran);
  var android = /Android/i.test(navigator.userAgent);
  knapp.href = android
    ? "intent://klokr.se/lastbil/skola/#Intent;scheme=https;package=se.klokr.lastbil;S.market_referrer=" + encodeURIComponent(fran) + ";S.browser_fallback_url=" + encodeURIComponent(butik) + ";end"
    : butik;
  document.getElementById("annan").hidden = android;
})();
