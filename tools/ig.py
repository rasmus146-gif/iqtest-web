#!/usr/bin/env python3
"""Bygger /ig/: sidan som Instagramkontot klokr.games länkar till i profilen (Femirad/docs/PLAN-FILMER.md).

    python3 tools/ig.py

Besökaren kommer från en kortfilm i telefonen, ofta en iPhone, och apparna finns bara för Android.
Därför står spelet i webbläsaren först och butiken sedan. Butikslänkarna är märkta med utm_source=instagram,
så att Play Console visar installationerna därifrån. Sidan är på engelska, ligger inte i sitemap.xml och ska inte in i sökmotorerna.
"""
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent
UTM = "&amp;utm_source=instagram&amp;utm_campaign=profil"
PLAY = {"femirad": "https://play.google.com/store/apps/details?id=com.klokr.femirad" + UTM,
        "klokr": "https://play.google.com/store/apps/details?id=se.klokr.app" + UTM}
TRE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M4.2 2.4c-.3.3-.4.7-.4 1.3v16.6c0 .6.1 1 .4 1.3l9.3-9.6-9.3-9.6Zm10.6 10.9 2.8 2.9-11.1 6.3c-.5.3-1 .3-1.4.1l9.7-9.3Zm0-2.6L5.1 1.4c.4-.2.9-.2 1.4.1l11.1 6.3-2.8 2.9Zm3.9-2.2 3 1.7c.9.5.9 1.4 0 1.9l-3 1.7-3-3.1 3-2.2Z"/></svg>'

CSS = """
@font-face { font-family: "Space Grotesk"; src: url("/assets/fonts/SpaceGrotesk.woff2") format("woff2"); font-weight: 300 700; font-display: swap; }
@font-face { font-family: "Kaisei Bran"; src: url("/assets/fonts/Kaisei-Bran.woff2") format("woff2"); font-display: swap; }
@font-face { font-family: "Kaisei"; src: url("/assets/fonts/Kaisei-Text.woff2") format("woff2"); font-weight: 500; font-display: swap; }
* { box-sizing: border-box; }
html { background: #04061A; -webkit-text-size-adjust: 100%; }
body { margin: 0; min-height: 100vh; min-height: 100dvh; display: flex; flex-direction: column; }
a { color: inherit; }
section { flex: 1 0 auto; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 26px 26px 30px; }
.huvud { display: flex; align-items: center; gap: 14px; margin: 0 0 14px; }
.huvud img { width: 60px; height: 60px; border-radius: 14px; }
h1, h2 { margin: 0; font-size: 31px; line-height: 1.05; font-weight: 500; }
p { margin: 0 auto 22px; max-width: 21em; font-size: 17.5px; line-height: 1.45; text-wrap: balance; }
.butik { display: inline-flex; align-items: center; gap: 9px; min-height: 44px; margin-top: 14px; padding: 0 10px; font-size: 15.5px; text-underline-offset: 4px; }
.butik svg { width: 17px; height: 17px; flex: none; }
:focus-visible { outline: 2px solid currentColor; outline-offset: 4px; }

/* Fem i rad: valnötsbordet och träknappen med bränd text, som i appen */
.tra { background: #1D110A url("/assets/tra/bord.webp") 50% 50% / 720px; color: #F3E8D4; font-family: "Kaisei", Georgia, serif; font-weight: 500; padding-top: 36px; }
.tra .fran { margin: 0 0 18px; font-size: 13px; letter-spacing: .16em; text-transform: uppercase; color: #CDB899; }
.tra p { text-shadow: 0 1px 2px rgba(0, 0, 0, .6); }
.tra .butik { position: relative; z-index: 1; color: #F3E8D4; margin-top: 30px; }
.knapp { position: relative; isolation: isolate; display: inline-flex; align-items: center; justify-content: center; min-width: 284px; min-height: 56px; padding: 0 24px;
  color: #24140C; font-family: "Kaisei Bran", Georgia, serif; font-size: 20px; line-height: 1.1; text-decoration: none;
  text-shadow: 0 0 1px rgba(70, 28, 6, .75), 0 0 4px rgba(120, 58, 16, .42); transition: transform .12s ease; }
.knapp::before { content: ""; position: absolute; z-index: -1; pointer-events: none; inset: -28.6% -20.7% -135.7% -5.5%; background: url("/assets/tra/knapp.webp") 0 0 / 100% 100% no-repeat; }
.knapp:active { transform: translateY(2px) scale(.992); }

/* Klokr: natten och den ljusblå knappen */
.natt { background: linear-gradient(180deg, #0E1640 0%, #070C26 55%, #04061A 100%); color: #EEF2FF; font-family: "Space Grotesk", system-ui, sans-serif; }
.natt h2 { font-weight: 600; letter-spacing: -.01em; }
.natt p { color: #C9D1EA; }
.natt .butik { color: #A3ACC8; }
.lys { display: inline-flex; align-items: center; justify-content: center; min-width: 284px; min-height: 56px; padding: 0 24px; border-radius: 28px;
  background: #4FE3FF; color: #070B1A; font-size: 18.5px; font-weight: 600; text-decoration: none; box-shadow: 0 10px 34px rgba(79, 227, 255, .3); transition: transform .12s ease; }
.lys:active { transform: scale(.97); }
footer { padding: 6px 20px 26px; background: #04061A; color: #A3ACC8; font: 14px "Space Grotesk", system-ui, sans-serif; text-align: center; }
@media (prefers-reduced-motion: reduce) { .knapp, .lys { transition: none; } }
"""

SIDA = f"""<!DOCTYPE html>
<!-- Skapad av tools/ig.py. Ändra där, inte här. -->
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>Klokr Games – play Five in a Row and Klokr</title>
  <meta name="description" content="Play Five in a Row against the machine, or take a free IQ test, right in your browser.">
  <meta name="robots" content="noindex">
  <meta name="theme-color" content="#1D110A">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="/assets/fonts/Kaisei-Text.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/Kaisei-Bran.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/tra/knapp.webp" as="image">
  <style>{CSS}</style>
</head>
<body>
<main>
  <section class="tra">
    <div class="fran">Klokr Games</div>
    <div class="huvud"><img src="/assets/spel/femirad-ikon.webp" alt="" width="60" height="60"><h1>Five in a Row</h1></div>
    <p>Face the machine yourself. Get five in a row before it does, on a wooden board in 3D.</p>
    <a class="knapp" href="/gomoku/">Play in your browser</a>
    <a class="butik" href="{PLAY['femirad']}">{TRE}<span>Free app on Google Play</span></a>
  </section>
  <section class="natt">
    <div class="huvud"><img src="/assets/spel/klokr-ikon.webp" alt="" width="60" height="60"><h2>Klokr</h2></div>
    <p>How do you think? Eight questions on logic, numbers, shapes and words. No sign-up.</p>
    <a class="lys" href="/free-iq-test/">Take the free test</a>
    <a class="butik" href="{PLAY['klokr']}">{TRE}<span>Free app on Google Play</span></a>
  </section>
</main>
<footer><a href="/">klokr.se</a></footer>
</body>
</html>
"""

(ROT / "ig").mkdir(exist_ok=True)
(ROT / "ig" / "index.html").write_text(SIDA, encoding="utf-8")
print("skrev ig/index.html,", len(SIDA.encode()), "byte")
