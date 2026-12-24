#!/usr/bin/env python3
"""Bygger galleriet (/, /sv/) och spelsidorna (/klokr/, /femirad/ och /sv/…).

    python3 tools/bygg.py

Skriver bara de sex sidorna och assets/kanter.css. Juridiksidorna, /challenge/, /iqtest/, app-ads.txt
och .well-known skrivs för hand och rörs aldrig härifrån. Apparna och Google Play länkar till dem.
"""
import json
import random
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent
PLAY = {"klokr": "https://play.google.com/store/apps/details?id=se.klokr.app",
        "femirad": "https://play.google.com/store/apps/details?id=com.klokr.femirad"}

# ---------- Ikoner ----------
def ikon(d):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{d}</svg>')

TRE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M4.2 2.4c-.3.3-.4.7-.4 1.3v16.6c0 .6.1 1 .4 1.3l9.3-9.6-9.3-9.6Zm10.6 10.9 2.8 2.9-11.1 6.3c-.5.3-1 .3-1.4.1l9.7-9.3Zm0-2.6L5.1 1.4c.4-.2.9-.2 1.4.1l11.1 6.3-2.8 2.9Zm3.9-2.2 3 1.7c.9.5.9 1.4 0 1.9l-3 1.7-3-3.1 3-2.2Z"/></svg>'
SKOLD = ikon('<path d="M12 3 4 6v6c0 4.5 3.4 8.3 8 9 4.6-.7 8-4.5 8-9V6l-8-3Z"/><path d="m9 12 2 2 4-4"/>')
DOK = ikon('<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>')
KORG = ikon('<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>')
KORT_IKON = [ikon('<path d="M3 17l5-5 4 4 8-9"/><path d="M15 7h5v5"/>'), ikon('<path d="M4 20h4v-5h4v-5h4V5h4"/>'),
             ikon('<path d="M8 4h8v5a4 4 0 0 1-8 0V4Z"/><path d="M8 6H5a3 3 0 0 0 3 4M16 6h3a3 3 0 0 1-3 4M12 13v4M8 20h8"/>'),
             ikon('<path d="M14.5 17.5 3 6V3h3l11.5 11.5M13 19l6-6M16 16l4 4M19 21l2-2"/><path d="M14.5 6.5 18 3h3v3l-3.5 3.5M5 14l4 4M7 17l-3 3M3 19l2 2"/>')]

# ---------- Texterna ----------
T = {
 "sv": dict(
  titel="Klokr – spel för kloka huvuden",
  besk="Appar från Klokr: IQ-testet Klokr och luffarschacket Fem i rad. Gratis för Android.",
  h1=("Spel för", "kloka huvuden"), hoppa="Till innehållet", alla="Alla spel", sprak="Språk", villkor="Villkor",
  play="Hämta på Google Play", gratis="Gratis för Android · Svenska och engelska",
  k_pitch="IQ-test och hjärnträning. Alla frågor skapas av appen, så du får aldrig samma fråga två gånger.",
  f_pitch="Luffarschack på rutat papper, eller på ett träbräde i 3D. Mot datorn, en kompis eller online.",
  k_mer="Mer om Klokr", f_mer="Mer om Fem i rad", f_namn="Fem i rad",
  parti=dict(start="Din tur. Ett kryss till räcker!", borja="Du börjar. Sätt ett kryss.", tur="Din tur.", tanker="Datorn tänker …",
             vann="Fem i rad! Tryck för ett nytt parti.", forlorade="Datorn fick fem. Tryck för revansch.", lika="Papperet är fullt. Tryck för ett nytt."),
  parti_namn="Spelbart parti luffarschack. Piltangenterna flyttar, Enter sätter ett kryss.",
  k_h2="Se hur du tänker",
  k_fakta=[("Mät", "IQ-test med 24 frågor på 10 minuter. Du får ett IQ-värde och en profil över fyra förmågor."),
           ("Klättra", "Tolv frågor som blir svårare ju bättre det går, och nya utmaningar varje dag och vecka."),
           ("Spela", "Utmana en vän på samma tolv frågor. Högst IQ vinner.")],
  f_h2="Från skolbänken till <span class=\"over\">träbrädet</span>",
  f_fakta=[("Tio nivåer mot datorn", "Nivå 10 missar sällan ett hot. Slår du den får du en pokal bredvid ditt namn."),
           ("Dina egna regler", "Klassiskt på oändligt papper, turnering på 19×19, eller din egen variant."),
           ("Online med rank", "Sätt dig vid ett ledigt bord och klättra från Nybörjare till Stormästare.")],
  jur="Integritet och villkor",
  jur_lank=[("Integritetspolicy", "Hur vi hanterar dina uppgifter"), ("Användarvillkor", "Regler för att använda appen"),
            ("Radera konto", "Ta bort din profil och data")],
  copy="&copy; 2026 Rasmus Johansson (Enskild firma)", foten="Juridiskt och support",
  # Klokrs sida
  kt="Klokr – IQ-test och hjärnträning", kb="Klokr är ett IQ-test och hjärnträning för Android. Testa ditt IQ, träna hjärnan och utmana dina vänner.",
  k_etikett="IQ-test och hjärnträning", k_h1='Hur klok är du <span class="gradient-text">egentligen?</span>',
  k_lead="Testa ditt IQ, träna hjärnan och se vem av dina vänner som är klokast.",
  k_kort_h="Fyra sätt att bli klokare",
  k_kort=[("IQ-test", "24 frågor på 10 minuter. Du får ett IQ-värde och ser hur stark du är med rum, tal, ord och logik."),
          ("Klättra", "Tolv blandade frågor som blir svårare ju bättre det går. Hur högt når du?"),
          ("Topplistor", "Dagens och veckans utmaning är samma för alla. Se var du hamnar på pallen."),
          ("Utmana en vän", "Skicka en länk. Ni får samma tolv frågor, och högst IQ vinner.")],
  k_bild_h="Så ser det ut", k_not="Klokr är ett spel och ett träningsverktyg, inte ett kliniskt eller psykologiskt test.",
  k_alt=dict(hem="Klokrs startsida med hjärnan och ditt IQ", fraga="Fråga med ett mönster där en bit saknas", analys="Förmågeanalys med IQ-kurva och styrkor",
             dagens="Resultatet av dagens utmaning", klattra="Fråga där ett mönster viks till en kub", topplista="Veckans topplista med pall"),
  # Fem i rads sida
  ft="Fem i rad – luffarschack för Android", fb="Klassiskt luffarschack på rutat papper eller på ett träbräde i 3D. Mot datorn, en kompis eller online. Gratis för Android.",
  f_lead="Klassiskt luffarschack, ritat med penna på rutat papper som aldrig tar slut. Prova direkt här på sidan.",
  bord_h="Eller på ett träbräde i 3D", bord_p="Zooma in, vrid och luta. Välj svarta och vita stenar, eller blå och röda.",
  regel_h='Välj <span class="over">reglerna</span>',
  regler=[("Klassiskt", "Oändligt bräde. Fem eller fler i rad vinner."),
          ("Turnering", "19×19 och exakt fem i rad, med öppningen Swap2 och betänketid."),
          ("Egna regler", "Välj bräde, öppning och klocka, och spara till nästa gång.")],
  f_bild_h="Ensam, med en kompis eller online",
  f_alt=dict(vinst="Fem kryss i rad på rutat papper, överstrukna med grönt", turnering="Turneringsparti på träbrädet med svarta och vita stenar",
             travinst="Fem blå stenar i rad på träbrädet", lobby="Lobbyn med lediga bord", start="Startsidan med din rank", ranker="Rankerna från Nybörjare till Stormästare"),
  tra_alt="Träbräde i 3D där fem blå stenar i rad har guldringar", f_not="Gratis med annonser mellan partierna. För spelare från 13 år.",
  fler="Fler spel från Klokr"),
 "en": dict(
  titel="Klokr – games for sharp minds",
  besk="Apps from Klokr: the IQ test Klokr and the Gomoku game Five in a Row. Free for Android.",
  h1=("Games for", "sharp minds"), hoppa="Skip to content", alla="All games", sprak="Language", villkor="Terms",
  play="Get it on Google Play", gratis="Free for Android · English and Swedish",
  k_pitch="IQ test and brain training. Every question is generated by the app, so you never get the same one twice.",
  f_pitch="Gomoku on squared paper, or on a wooden board in 3D. Play the computer, a friend or online.",
  k_mer="More about Klokr", f_mer="More about Five in a Row", f_namn="Five in a Row",
  parti=dict(start="Your turn. One more cross wins!", borja="You start. Place a cross.", tur="Your turn.", tanker="The computer is thinking …",
             vann="Five in a row! Tap for a new game.", forlorade="The computer got five. Tap for a rematch.", lika="The paper is full. Tap for a new one."),
  parti_namn="Playable game of five in a row. Arrow keys move, Enter places a cross.",
  k_h2="See how you think",
  k_fakta=[("Measure", "An IQ test with 24 questions in 10 minutes. You get an IQ score and a profile of four abilities."),
           ("Climb", "Twelve questions that get harder the better you do, and new challenges every day and week."),
           ("Play", "Challenge a friend to the same twelve questions. Highest IQ wins.")],
  f_h2="From the school desk to the <span class=\"over\">wooden board</span>",
  f_fakta=[("Ten computer levels", "Level 10 rarely misses a threat. Beat it and you get a trophy next to your name."),
           ("Your own rules", "Classic on endless paper, tournament on 19×19, or your own variant."),
           ("Online with ranks", "Sit down at an open table and climb from Beginner to Grandmaster.")],
  jur="Privacy and terms",
  jur_lank=[("Privacy Policy", "How we handle your data"), ("Terms of Use", "Rules for using the app"),
            ("Delete account", "Remove your profile and data")],
  copy="&copy; 2026 Rasmus Johansson (Sole Proprietorship)", foten="Legal and support",
  kt="Klokr – IQ test and brain training", kb="Klokr is an IQ test and brain trainer for Android. Test your IQ, train your brain and challenge your friends.",
  k_etikett="IQ test and brain training", k_h1='How smart are you <span class="gradient-text">really?</span>',
  k_lead="Test your IQ, train your brain and find out which of your friends is the smartest.",
  k_kort_h="Four ways to get sharper",
  k_kort=[("IQ test", "24 questions in 10 minutes. You get an IQ score and see how strong you are with space, numbers, words and logic."),
          ("Climb", "Twelve mixed questions that get harder the better you do. How high can you climb?"),
          ("Leaderboards", "The daily and weekly challenges are the same for everyone. See if you make the podium."),
          ("Challenge a friend", "Send a link. You both get the same twelve questions, and the highest IQ wins.")],
  k_bild_h="What it looks like", k_not="Klokr is a game and a training tool, not a clinical or psychological test.",
  k_alt=dict(hem="Klokr's home screen with the brain and your IQ", fraga="A pattern question with one piece missing", analys="Ability analysis with an IQ curve and strengths",
             dagens="The result of the daily puzzle", klattra="A question where a pattern folds into a cube", topplista="The weekly leaderboard with a podium"),
  ft="Five in a Row – Gomoku for Android", fb="Classic Gomoku on squared paper or on a wooden board in 3D. Play the computer, a friend or online. Free for Android.",
  f_lead="The classic pen-and-paper game, also known as Gomoku, on squared paper that never runs out. Try it right here on the page.",
  bord_h="Or on a wooden board in 3D", bord_p="Zoom in, turn and tilt. Choose black and white stones, or blue and red.",
  regel_h='Choose the <span class="over">rules</span>',
  regler=[("Classic", "Endless board. Five or more in a row wins."),
          ("Tournament", "19×19 and exactly five in a row, with the Swap2 opening and a clock."),
          ("Custom rules", "Pick the board, the opening and the clock, and save them for next time.")],
  f_bild_h="Alone, with a friend or online",
  f_alt=dict(vinst="Five crosses in a row on squared paper, highlighted in green", turnering="A tournament game on the wooden board with black and white stones",
             travinst="Five blue stones in a row on the wooden board", lobby="The lobby with open tables", start="The home screen with your rank", ranker="The ranks from Beginner to Grandmaster"),
  tra_alt="A wooden board in 3D where five blue stones in a row have gold rings", f_not="Free, with ads between games. For players aged 13 and up.",
  fler="More games from Klokr"),
}

# Länkarna som apparna, Google Play och gamla mejl använder. Ändra dem aldrig.
JUR = {"klokr": {"sv": ["/sv/privacy_policy.html", "/sv/terms.html", "/radera_konto.html?lang=sv"],
                 "en": ["/privacy_policy.html", "/terms.html", "/radera_konto.html?lang=en"]},
       "femirad": {l: [f"/femirad/{s}.html#{l}" for s in ("integritet", "villkor", "radera")] for l in ("sv", "en")}}


# ---------- Den rivna kanten ----------
def kanter():
    """Polygoner för papperets rivna kanter. Bladet är lite mindre än fibern, så att en ljus rivkant syns."""
    r = random.Random(7)

    def kant(n, bas, sving):
        """n+1 mjukt vandrande avstånd från kanten, i px."""
        v, ut = 0.0, []
        for i in range(n + 1):
            v = v * .82 + r.uniform(-1, 1) * sving
            ut.append(max(1.0, bas(i / n) + v + r.uniform(-1.2, 1.2)))
        return ut

    def punkter(kant_, var, extra):
        n = len(kant_) - 1
        brus = [r.uniform(1.5, 6.5) if extra else 0 for _ in kant_]
        ut = []
        for i, (k, b) in enumerate(zip(kant_, brus)):
            a, d = f"{100 * i / n:.2f}%", k + b
            ut.append({"v": f"{d:.1f}px {a}", "u": f"{a} {d:.1f}px", "n": f"{a} calc(100% - {d:.1f}px)"}[var])
        return ut
    v, u, n = kant(110, lambda t: 46 - 34 * t, 3.2), kant(90, lambda t: 9, 2.0), kant(90, lambda t: 9, 2.0)

    def poly(*delar):
        return "polygon(" + ",".join(p for d in delar for p in d) + ")"
    ut = {}
    for namn, extra in (("fiber", False), ("blad", True)):
        V, U, N = punkter(v, "v", extra), punkter(u, "u", extra), punkter(n, "n", extra)
        ut[namn] = {"bred": poly(["100% 0"], V[:-3], [p for p in N if float(p.split("%")[0]) > 1.5]),
                    "smal": poly(U, N[::-1]), "nere": poly(["0 0", "100% 0"], N[::-1])}
    css = "/* Skapad av tools/bygg.py */\n"
    for namn, k in ut.items():
        css += f".ark .{namn}{{clip-path:{k['smal']}}}\n.ark.bara-nere .{namn}{{clip-path:{k['nere']}}}\n"
    css += "@media (min-width:900px){\n" + "".join(f".ark.hoger .{n}{{clip-path:{k['bred']}}}\n" for n, k in ut.items()) + "}\n"
    (ROT / "assets/kanter.css").write_text(css)


ARK = '<div class="ark {k}" aria-hidden="true"><i class="fiber"></i><i class="blad"></i></div>'


# ---------- Delarna ----------
def adress(l, sida):
    """Sidans adress på språket. Engelskan ligger i roten och väljs uttryckligen med ?lang=en."""
    return ("/sv/" if l == "sv" else "/") + (sida + "/" if sida else "")


def lank(l, sida):
    return adress(l, sida) + ("" if l == "sv" else "?lang=en")


def topp(l, sida, klass=""):
    t = T[l]
    har = {"": "", "klokr": "", "femirad": t["f_namn"]}[sida]
    stig = f'<span class="har">{har}</span>' if har else ""
    tillbaka = f'<a href="{lank(l, "")}">{t["alla"]}</a>' if sida else ""
    sprak = "".join(f'<a href="{lank(x, sida)}" hreflang="{x}" lang="{x}"{" aria-current=" + chr(34) + "true" + chr(34) if x == l else ""} data-lang="{x}">{x.upper()}</a>'
                    for x in ("sv", "en"))
    return f'''<header class="topp {klass}">
    <div class="stig"><a class="brand" href="{lank(l, "")}"><span data-brain-logo></span>Klokr</a>{stig}</div>
    <div class="val">{tillbaka}<a href="#villkor">{t["villkor"]}</a><nav class="lang" aria-label="{t["sprak"]}">{sprak}</nav></div>
  </header>'''


def huvud(l, sida, titel, besk, farg, parti):
    omdirigera = "" if l == "sv" else '''
  <script>
    // Svenska webbläsare går till den svenska sidan, om engelska inte har valts.
    (function () {
      var pick = null;
      try { pick = localStorage.getItem("klokr-lang"); } catch (e) {}
      if (/[?&]lang=en\\b/.test(location.search)) {
        pick = "en";
        try { localStorage.setItem("klokr-lang", "en"); } catch (e) {}
      }
      var lang = (navigator.language || navigator.userLanguage || "").toLowerCase();
      if (pick === "sv" || (pick !== "en" && lang.indexOf("sv") === 0)) location.replace("/sv" + location.pathname + location.hash);
    })();
  </script>'''
    return f'''<!DOCTYPE html>
<!-- Skapad av tools/bygg.py. Ändra där, inte här. -->
<html lang="{l}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{titel}</title>
  <meta name="description" content="{besk}">
  <meta name="theme-color" content="{farg}">
  <link rel="canonical" href="https://klokr.se{adress(l, sida)}">
  <link rel="alternate" hreflang="sv" href="https://klokr.se{adress("sv", sida)}">
  <link rel="alternate" hreflang="en" href="https://klokr.se{adress("en", sida)}">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/icon-192.webp">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://klokr.se{adress(l, sida)}">
  <meta property="og:title" content="{titel}">
  <meta property="og:description" content="{besk}">
  <meta property="og:image" content="https://klokr.se/assets/dela-{l}.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta property="og:locale" content="{"sv_SE" if l == "sv" else "en_US"}">{omdirigera}
  <link rel="preload" href="/assets/fonts/Kalam-Bold.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/SpaceGrotesk.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/klokr.css">
  <link rel="stylesheet" href="/assets/hem.css">
  <link rel="stylesheet" href="/assets/kanter.css">
  <script src="/assets/neural.js" defer></script>
  <script src="/assets/hem.js" defer></script>{'<script src="/assets/parti.js" defer></script>' if parti else ""}
</head>
<body>
  <a class="hoppa" href="#innehall">{T[l]["hoppa"]}</a>
  <div class="bg" aria-hidden="true"><div class="orb orb-1"></div><div class="orb orb-2"></div><div class="orb orb-3"></div></div>
'''


def fot(l):
    t = T[l]
    return f'''
  <footer class="wrap foot">
    <nav aria-label="{t["foten"]}">
      <a href="{lank(l, "")}">{t["alla"]}</a>
      <a href="{lank(l, "klokr")}">Klokr</a>
      <a href="{lank(l, "femirad")}">{t["f_namn"]}</a>
      <a href="mailto:support@klokr.se">support@klokr.se</a>
    </nav>
    <small>{t["copy"]}</small>
  </footer>
</body>
</html>
'''


def tele(l, spel, bild, lat=True):
    w, h = (520, 1101) if spel == "klokr" else (520, 1167)
    alt = T[l]["k_alt" if spel == "klokr" else "f_alt"][bild]
    return f'<span class="tele"><img src="/assets/spel/{spel}-{bild}-{l}.webp" width="{w}" height="{h}" alt="{alt}"{" loading=" + chr(34) + "lazy" + chr(34) if lat else ""}></span>'


def fakta(rader, farger=None):
    return '<dl class="fakta">' + "".join(
        f'<div{f" style={chr(34)}--c:var(--{farger[i]}){chr(34)}" if farger else ""}><dt>{a}</dt><dd>{b}</dd></div>'
        for i, (a, b) in enumerate(rader)) + "</dl>"


def jurkort(l, spel, ankare=False):
    t = T[l]
    namn = "Klokr" if spel == "klokr" else t["f_namn"]
    rader = "".join(f'<a href="{h}">{i}<span>{a}<small>{b}</small></span></a>' for h, i, (a, b) in zip(JUR[spel][l], (SKOLD, DOK, KORG), t["jur_lank"]))
    return (f'<nav class="{"glass" if spel == "klokr" else "lappen"} legal"{" id=" + chr(34) + "villkor" + chr(34) if ankare else ""} aria-label="{t["jur"]}: {namn}">'
            f'<h3 class="vems"><img src="/assets/spel/{spel}-ikon.webp" width="36" height="36" alt=""><span>{namn}</span></h3>{rader}</nav>')


def parti(l, status, plan, hinder, v=0):
    t = T[l]
    text = json.dumps(t["parti"], ensure_ascii=False).replace("'", "&#39;")
    return (f'<div class="parti" data-parti data-status="{status}" data-plan="{plan}" data-hinder="{hinder}" data-v="{v}" data-text=\'{text}\' '
            f'tabindex="0" role="application" aria-label="{t["parti_namn"]}"><svg aria-hidden="true"></svg></div>')


HJARNA = '''<div class="brain-stage" data-brain>
          <div class="halo"></div><div class="iris"></div><div class="iris2"></div>
          <div class="spark" style="--dx:70px;--dy:-60px"></div>
          <div class="spark" style="--dx:-80px;--dy:-30px;animation-delay:1.2s"></div>
          <div class="spark" style="--dx:40px;--dy:80px;animation-delay:2.4s"></div>
        </div>'''


def syskon(l, spel):
    t = T[l]
    namn, text, klass = (("Klokr", t["k_pitch"], "natten") if spel == "klokr" else (t["f_namn"], t["f_pitch"], "pappret"))
    return f'''<a class="kort {klass}" href="{lank(l, spel)}"><img src="/assets/spel/{spel}-ikon.webp" width="72" height="72" alt=""><span><b>{namn}</b>{text}</span></a>'''


# ---------- Sidorna ----------
def galleriet(l):
    t = T[l]
    return huvud(l, "", t["titel"], t["besk"], "#070C26", True) + f'''
  <main id="innehall">
    <section class="delad">
      {topp(l, "")}
      <h1><span class="gradient-text">{t["h1"][0]}</span> <span class="hand">{t["h1"][1]}</span></h1>
      <div class="sida natt" data-natt>
        <div class="scen">{HJARNA}</div>
        <div class="ord">
          <div class="namn"><img src="/assets/spel/klokr-ikon.webp" width="60" height="60" alt=""><h2>Klokr</h2></div>
          <p class="pitch">{t["k_pitch"]}</p>
          <div class="val-rad"><a class="btn btn-primary" href="{PLAY["klokr"]}">{TRE}{t["play"]}</a><a class="mer" href="{lank(l, "klokr")}">{t["k_mer"]}</a></div>
        </div>
      </div>
      <div class="sida papper">
        {ARK.format(k="hoger")}
        {parti(l, "#status", "#plan", ".delad h1 .hand, .delad .topp .val, .papper .ord > *", 62)}
        <div class="scen" id="plan"></div>
        <div class="ord">
          <div class="status" id="status" role="status">{t["parti"]["start"]}</div>
          <div class="namn"><img src="/assets/spel/femirad-ikon.webp" width="60" height="60" alt=""><h2>{t["f_namn"]}</h2></div>
          <p class="pitch">{t["f_pitch"]}</p>
          <div class="val-rad"><a class="knapp gron" href="{PLAY["femirad"]}">{TRE}{t["play"]}</a><a class="mer" href="{lank(l, "femirad")}">{t["f_mer"]}</a></div>
        </div>
      </div>
    </section>

    <section class="visa natt" id="klokr">
      <div class="wrap">
        <div>
          <h2>{t["k_h2"]}</h2>
          {fakta(t["k_fakta"], ["numeric", "core", "logic"])}
          <a class="mer" href="{lank(l, "klokr")}">{t["k_mer"]}</a>
        </div>
        <div class="trio">{tele(l, "klokr", "klattra")}{tele(l, "klokr", "analys")}{tele(l, "klokr", "fraga")}</div>
      </div>
    </section>

    <section class="visa papper" id="femirad">
      {ARK.format(k="")}
      <div class="wrap lager">
        <figure class="foto"><img src="/assets/spel/tra-vinst.webp" width="1200" height="857" alt="{t["tra_alt"]}" loading="lazy"></figure>
        <div>
          <h2>{t["f_h2"]}</h2>
          {fakta(t["f_fakta"])}
          <a class="mer" href="{lank(l, "femirad")}">{t["f_mer"]}</a>
        </div>
      </div>
    </section>

    <section class="wrap juridik" id="villkor">
      <h2>{t["jur"]}</h2>
      <div class="par">{jurkort(l, "klokr")}{jurkort(l, "femirad")}</div>
    </section>
  </main>
''' + fot(l)


def klokr(l):
    t = T[l]
    kort = "".join(f'<article class="glass card" style="--c:var(--{f})"><div class="dot">{i}</div><h3>{a}</h3><p>{b}</p></article>'
                   for f, i, (a, b) in zip(("numeric", "spatial", "logic", "verbal"), KORT_IKON, t["k_kort"]))
    return huvud(l, "klokr", t["kt"], t["kb"], "#070C26", False) + f'''
  {topp(l, "klokr")}
  <main id="innehall" class="sidhuvud">
    <section class="wrap hero">
      <div class="visual">{HJARNA}</div>
      <div class="copy">
        <div class="label">{t["k_etikett"]}</div>
        <h1>{t["k_h1"]}</h1>
        <p class="lead">{t["k_lead"]}</p>
        <div class="actions"><a class="btn btn-primary" href="{PLAY["klokr"]}">{TRE}{t["play"]}</a></div>
        <p class="fine">{t["gratis"]}</p>
      </div>
    </section>
    <section class="wrap section" id="{"appen" if l == "sv" else "app"}">
      <h2>{t["k_kort_h"]}</h2>
      <div class="cards">{kort}</div>
    </section>
    <section class="section" style="padding-bottom:20px">
      <div class="wrap"><h2>{t["k_bild_h"]}</h2></div>
      <div class="remsa" tabindex="0" role="region" aria-label="{t["k_bild_h"]}">{"".join(tele(l, "klokr", b) for b in ("hem", "fraga", "analys", "klattra", "dagens", "topplista"))}</div>
      <p class="wrap" style="color:var(--muted);font-size:15px;margin:0 auto">{t["k_not"]}</p>
    </section>
    <div class="wrap avslut">
      <section><h2>{t["jur"]}</h2>{jurkort(l, "klokr", True)}</section>
      <section class="syskon"><h2>{t["fler"]}</h2>{syskon(l, "femirad")}</section>
    </div>
  </main>
''' + fot(l)


def femirad(l):
    t = T[l]
    regler = "".join(f"<div><h3>{a}</h3><p>{b}</p></div>" for a, b in t["regler"])
    return huvud(l, "femirad", t["ft"], t["fb"], "#F5EEDF", True) + f'''
  {topp(l, "femirad", "pa-papper")}
  <main id="innehall">
    <section class="spelhuvud papper">
      {ARK.format(k="bara-nere")}
      {parti(l, "#status", "#plan", ".topp > *, .spelhuvud .hall > *")}
      <div class="inre">
        <div class="hall">
          <h1 class="hand">{t["f_namn"]}</h1>
          <p class="lead">{t["f_lead"]}</p>
          <div class="status" id="status" role="status">{t["parti"]["start"]}</div>
          <div class="val-rad"><a class="knapp gron" href="{PLAY["femirad"]}">{TRE}{t["play"]}</a></div>
          <p class="fine">{t["gratis"]}</p>
        </div>
        <div class="scen" id="plan"></div>
      </div>
    </section>
    <section class="bordet" style="margin-top:-24px">
      <picture><source media="(max-width: 899px)" srcset="/assets/spel/tra-bred-liten.webp"><img src="/assets/spel/tra-bred.webp" width="2000" height="1000" alt="{t["f_alt"]["turnering"]}"></picture>
      <div class="wrap"><h2>{t["bord_h"]}</h2><p>{t["bord_p"]}</p></div>
    </section>
    <section class="papper pappersida" style="margin-top:-24px">
      {ARK.format(k="")}
      <div class="lager">
        <div class="wrap"><h2>{t["regel_h"]}</h2><div class="tre">{regler}</div></div>
        <div class="wrap" style="margin-top:76px"><h2>{t["f_bild_h"]}</h2></div>
        <div class="remsa" tabindex="0" role="region" aria-label="{t["f_bild_h"]}">{"".join(tele(l, "femirad", b) for b in ("start", "vinst", "turnering", "lobby", "travinst", "ranker"))}</div>
        <p class="wrap" style="color:var(--blyerts);margin:0 auto">{t["f_not"]}</p>
      </div>
    </section>
    <div class="wrap avslut">
      <section><h2>{t["jur"]}</h2>{jurkort(l, "femirad", True)}</section>
      <section class="syskon"><h2>{t["fler"]}</h2>{syskon(l, "klokr")}</section>
    </div>
  </main>
''' + fot(l)


if __name__ == "__main__":
    kanter()
    for l in ("sv", "en"):
        for sida, bygg in (("", galleriet), ("klokr", klokr), ("femirad", femirad)):
            fil = ROT / adress(l, sida).strip("/") / "index.html"
            fil.parent.mkdir(parents=True, exist_ok=True)
            fil.write_text(bygg(l))
            print(fil.relative_to(ROT))
