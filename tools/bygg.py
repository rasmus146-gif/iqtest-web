#!/usr/bin/env python3
"""Bygger klokr.se: / och /sv/ (börjar i Klokr), /femirad/ och /sv/femirad/ (samma sida, börjar i Fem i rad).

    python3 tools/bygg.py

Skriver bara de fyra sidorna och assets/kanter.css. Juridiksidorna, /challenge/, /iqtest/, app-ads.txt
och .well-known skrivs för hand och rörs aldrig härifrån. Apparna och Google Play länkar till dem.
3D-brädet buntas för sig med tools/brade/bunta.sh.

Texterna är butikstexterna (Klokr/docs/BUTIK.md, Klokr/design/play/lista_*.json, Femirad/play/texter.md,
Femirad/play/grafik/skarmbilder.py) och appens egna ord (strings.xml). Ändras de där: ändra här också.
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
# ---------- Texterna ----------
T = {
 "sv": dict(
  titel=("Klokr – IQ-test och hjärnträning", "Fem i rad – luffarschack"),
  besk=("Klokr mäter hur du tänker och tränar dig att tänka skarpare. IQ-test per förmåga, dagliga utmaningar och dueller mot vänner.",
        "Klassiskt luffarschack på rutat papper. Mot datorn, en kompis eller online."),
  namn=("Klokr", "Fem i rad"), hoppa="Till innehållet", appar="Apparna", sprak="Språk", villkor="Villkor", play="Hämta på Google Play",
  h=("Mät din IQ på tio minuter", "Få fem i rad och vinn"),
  p=("Klokr mäter hur du tänker och tränar dig att tänka skarpare. Alla frågor skapas av appen, så du får aldrig samma fråga två gånger.",
     "Det klassiska luffarschacket från skolbänken, ritat med penna på rutat papper. Eller spela på ett träbräde i 3D."),
  gratis=("Gratis med annonser · Svenska och engelska", "Gratis med annonser mellan partierna · Från 13 år"),
  spel=dict(du="Du", dator="Datorn", tur="Din tur", tanker="Tänker …", vann="Fem i rad!", forlorade="Datorn vann", lika="Oavgjort", vidare="Tryck för att fortsätta"),
  bradet="Träbrädet i 3D. Tryck där du vill lägga din sten.",
  bilder="Bilder ur appen",
  k_bilder=[("fraga", "Fyra förmågor", "Nya frågor varje gång"), ("analys", "Förmågeanalys", "Se var du är starkast"), ("klattra", "Klättra", "Svårare ju bättre det går"),
            ("dagens", "Dagens utmaning", "Fem frågor, samma för alla"), ("utmana", "Utmana en vän", "Samma tolv frågor. Högst IQ vinner."), ("topplista", "Topplista", "Ta en plats på veckans pall")],
  f_bilder=[("start", "Spela ensam, med en kompis eller online"), ("vinst", "Få fem i rad och vinn"), ("travinst", "Eller spela på ett träbräde i 3D"),
            ("turnering", "Turneringsregler eller dina egna"), ("lobby", "Hitta ett ledigt bord eller öppna ett eget"), ("ranker", "Klättra från Nybörjare till Stormästare")],
  k_text=[("Mät", ["IQ-test: 24 frågor på 10 minuter. Du får ett IQ-värde och en profil över fyra förmågor: spatial, numerisk, verbal och logisk.",
                   "Utökat test: 40 frågor med alla 17 frågetyper och en rapport om dina styrkor, ditt tempo och dina felmönster.",
                   "Förmågeanalys: se hur du utvecklas över tid och var du är starkast och svagast."]),
          ("Klättra", ["Tolv blandade frågor som blir svårare ju bättre det går. Hur högt når du?",
                       "Dagens utmaning: fem frågor, samma för alla i dag.",
                       "Veckans utmaning: ett försök, samma för alla, och en topplista med pall.",
                       "Träna på fel: ta om frågorna du har missat, med förklaringar och bilder som visar lösningen."]),
          ("Spela", ["Utmana en vän: samma tolv frågor till er båda. Högst IQ vinner.",
                     "Fyra spel som öppnas när du klättrar: Blixtnät, Talström, Minnesmatris och Nätbyggaren."])],
  k_not="Klokr Pro tar bort alla annonser med ett engångsköp. Klokr är ett spel och ett träningsverktyg, inte ett kliniskt eller psykologiskt test.",
  f_text=[("Spela på ditt sätt", ["Mot datorn på tio nivåer, från lugn nybörjare till en nivå 10 som sällan missar ett hot. Slår du den får du en pokal bredvid ditt namn.",
                                  "Två på samma telefon, perfekt på bussen eller vid köksbordet.",
                                  "Online mot spelare på din nivå: snabbmatch med en minut per drag, eller långsamt parti där du drar när du har tid.",
                                  "Med en kompis bredvid dig: skapa en QR-kod och låt kompisen skanna den."]),
          ("Välj regler", ["Klassiskt: oändligt bräde, fem eller fler i rad vinner.",
                           "Turnering: 19×19, exakt fem i rad, öppningen Swap2 och betänketid med byo-yomi.",
                           "Egna regler: välj bräde, öppning och klocka, och spara dem till nästa gång.",
                           "Öppna ett bord i lobbyn med dina regler eller sätt dig vid någon annans."]),
          ("Klättra i rank", ["Samla poäng och klättra från Nybörjare via Brons, Silver, Guld och Diamant till Mästare och Stormästare.",
                              "Spara spelare du har mött som rivaler och utmana dem igen.",
                              "Inget konto behövs – du väljer bara ett namn.",
                              "Saknar du något? Skriv i förslagslådan i appen, så får du svar där."])],
  jur="Integritet och villkor",
  jur_lank=[("Integritetspolicy", "Hur vi hanterar dina uppgifter"), ("Användarvillkor", "Regler för att använda appen"), ("Radera konto", "Ta bort din profil och data")],
  foten="Support", copy="&copy; 2026 Rasmus Johansson (Enskild firma)"),
 "en": dict(
  titel=("Klokr – IQ test and brain training", "Five in a Row – Gomoku"),
  besk=("Klokr measures how you think and trains you to think sharper. IQ test by ability, daily puzzles and duels with friends.",
        "Classic Gomoku on squared paper. Play the computer, a friend or online."),
  namn=("Klokr", "Five in a Row"), hoppa="Skip to content", appar="The apps", sprak="Language", villkor="Terms", play="Get it on Google Play",
  h=("Measure your IQ in ten minutes", "Get five in a row to win"),
  p=("Klokr measures how you think and trains you to think sharper. Every question is generated by the app, so you never get the same question twice.",
     "The classic pen-and-paper game, also known as Gomoku, drawn in ink on squared paper. Or play on a wooden board in 3D."),
  gratis=("Free with ads · English and Swedish", "Free, with ads between games · Ages 13 and up"),
  spel=dict(du="You", dator="Computer", tur="Your turn", tanker="Thinking …", vann="Five in a row!", forlorade="Computer won", lika="Draw", vidare="Tap to continue"),
  bradet="The wooden board in 3D. Tap where you want to place your stone.",
  bilder="Pictures from the app",
  k_bilder=[("fraga", "Four abilities", "Fresh questions every time"), ("analys", "Ability analysis", "See where you’re strongest"), ("klattra", "Climb", "Gets harder as you improve"),
            ("dagens", "Daily puzzle", "Five questions, the same for everyone"), ("utmana", "Challenge a friend", "Same questions. Highest IQ wins."), ("topplista", "Leaderboard", "Make this week’s podium")],
  f_bilder=[("start", "Play solo, with a friend or online"), ("vinst", "Get five in a row to win"), ("travinst", "Or play on a wooden board in 3D"),
            ("turnering", "Tournament rules or your own"), ("lobby", "Find an open table or open your own"), ("ranker", "Climb from Beginner to Grandmaster")],
  k_text=[("Measure", ["IQ test: 24 questions in 10 minutes. You get an IQ score and a profile of four abilities: spatial, numerical, verbal and logical.",
                       "Extended test: 40 questions covering all 17 question types, with a report on your strengths, your pace and your error patterns.",
                       "Ability analysis: follow your progress over time and see where you are strongest and weakest."]),
          ("Climb", ["Twelve mixed questions that get harder the better you do. How high can you climb?",
                     "Daily puzzle: five questions, the same for everyone today.",
                     "Weekly challenge: one attempt, the same for everyone, and a leaderboard with a podium.",
                     "Train on mistakes: retry the questions you missed, with explanations and pictures that show the solution."]),
          ("Play", ["Challenge a friend: the same twelve questions for both of you. Highest IQ wins.",
                    "Four games that unlock as you climb: Flash Grid, Number Stream, Memory Matrix and Net Builder."])],
  k_not="Klokr Pro removes all ads with a one-time purchase. Klokr is a game and a training tool, not a clinical or psychological test.",
  f_text=[("Play your way", ["Against the computer on ten levels, from a relaxed beginner to a level 10 that rarely misses a threat. Beat it and you get a trophy next to your name.",
                             "Two players on one phone, perfect on the bus or at the kitchen table.",
                             "Online against players at your level: a quick match with one minute per move, or a slow game where you move when you have time.",
                             "With a friend next to you: create a QR code and let your friend scan it."]),
          ("Choose your rules", ["Classic: endless board, five or more in a row wins.",
                                 "Tournament: 19×19, exactly five in a row, Swap2 opening and byo-yomi time.",
                                 "Custom rules: pick the board, the opening and the clock, and save them for next time.",
                                 "Open a table in the lobby with your rules, or sit down at someone else’s."]),
          ("Climb the ranks", ["Earn points and climb from Beginner through Bronze, Silver, Gold and Diamond to Master and Grandmaster.",
                               "Save players you have met as rivals and challenge them again.",
                               "No account needed – just pick a name.",
                               "Missing something? Write in the suggestion box in the app and get your answer there."])],
  jur="Privacy and terms",
  jur_lank=[("Privacy Policy", "How we handle your data"), ("Terms of Use", "Rules for using the app"), ("Delete account", "Remove your profile and data")],
  foten="Support", copy="&copy; 2026 Rasmus Johansson (Sole Proprietorship)"),
}

# Länkarna som apparna, Google Play och gamla mejl använder. Ändra dem aldrig.
JUR = {"klokr": {"sv": ["/sv/privacy_policy.html", "/sv/terms.html", "/radera_konto.html?lang=sv"],
                 "en": ["/privacy_policy.html", "/terms.html", "/radera_konto.html?lang=en"]},
       "femirad": {l: [f"/femirad/{s}.html#{l}" for s in ("integritet", "villkor", "radera")] for l in ("sv", "en")}}
APPAR = ("klokr", "femirad")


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

    def punkter(kant_, extra):
        n = len(kant_) - 1
        brus = [r.uniform(1.5, 6.5) if extra else 0 for _ in kant_]
        ut = []
        for i, (k, b) in enumerate(zip(kant_, brus)):
            a, d = f"{100 * i / n:.2f}%", k + b
            ut.append(f"{d:.1f}px {a}")
        return ut
    bred, smal = kant(110, lambda t: 46 - 34 * t, 3.2), kant(110, lambda t: 13 - 5 * t, 1.8)

    def poly(*delar):
        return "polygon(" + ",".join(p for d in delar for p in d) + ")"
    ut = {}
    for namn, extra in (("fiber", False), ("blad", True)):
        V, S = punkter(bred, extra), punkter(smal, extra)
        ut[namn] = {"vanster": poly(["100% 0"], V, ["100% 100%"]), "vanster_smal": poly(["100% 0"], S, ["100% 100%"]),
                    }
    css = "/* Skapad av tools/bygg.py */\n"
    for namn, k in ut.items():
        css += f".ark.vanster .{namn}{{clip-path:{k['vanster_smal']}}}\n"
    css += f".rivduk{{clip-path:{ut['blad']['vanster_smal']}}}\n"
    css += "@media (min-width:900px){\n" + "".join(f".ark.vanster .{namn}{{clip-path:{k['vanster']}}}\n" for namn, k in ut.items())
    css += f".rivduk{{clip-path:{ut['blad']['vanster']}}}\n}}\n"
    (ROT / "assets/kanter.css").write_text(css)


def ark(k):
    return f'<div class="ark {k}" aria-hidden="true"><i class="fiber"></i><i class="blad"></i></div>'


# ---------- Delarna ----------
def adress(l, app):
    return ("/sv/" if l == "sv" else "/") + ("femirad/" if app else "")


def lank(l, app):
    """Engelskan ligger i roten och väljs uttryckligen, annars skickas svenska webbläsare till /sv/."""
    return adress(l, app) + ("" if l == "sv" else "?lang=en")


def huvud(l, app):
    t = T[l]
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
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{t["titel"][app]}</title>
  <meta name="description" content="{t["besk"][app]}">
  <meta name="theme-color" content="{("#070C26", "#F5EEDF")[app]}">
  <link rel="canonical" href="https://klokr.se{adress(l, app)}">
  <link rel="alternate" hreflang="sv" href="https://klokr.se{adress("sv", app)}">
  <link rel="alternate" hreflang="en" href="https://klokr.se{adress("en", app)}">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/icon-192.webp">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://klokr.se{adress(l, app)}">
  <meta property="og:title" content="{t["titel"][app]}">
  <meta property="og:description" content="{t["besk"][app]}">
  <meta property="og:image" content="https://klokr.se/assets/dela-{APPAR[app]}-{l}.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta property="og:locale" content="{"sv_SE" if l == "sv" else "en_US"}">{omdirigera}
  <link rel="preload" href="/assets/fonts/Kalam-Bold.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/SpaceGrotesk.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/klokr.css">
  <link rel="stylesheet" href="/assets/hem.css">
  <link rel="stylesheet" href="/assets/kanter.css">
  <script src="/assets/neural.js" defer></script>
  <script src="/assets/hem.js" defer></script>
</head>
<body data-app="{app}">
  <a class="hoppa" href="#innehall">{t["hoppa"]}</a>
  <div class="bg" aria-hidden="true"><div class="orb orb-1"></div><div class="orb orb-2"></div><div class="orb orb-3"></div></div>
'''


def topp(l, app):
    t = T[l]
    sprak = "".join(f'<a href="{lank(x, app)}" hreflang="{x}" lang="{x}"{' aria-current="true"' if x == l else ""} data-lang="{x}">{x.upper()}</a>' for x in ("sv", "en"))
    return f'''<header class="topp">
    <a class="brand" data-ton href="{lank(l, 0)}" data-till="0"><span data-brain-logo></span>Klokr</a>
    <div class="val"><a data-ton href="#villkor">{t["villkor"]}</a><nav class="lang" data-ton aria-label="{t["sprak"]}">{sprak}</nav></div>
  </header>'''


def ord_(l, i, tagg):
    t = T[l]
    knapp = ("btn btn-primary", "knapp gron")[i]
    return f'''<div class="ord">
          <p class="vilken"><img src="/assets/spel/{APPAR[i]}-ikon.webp" width="44" height="44" alt="">{t["namn"][i]}</p>
          <{tagg} class="rubrik">{t["h"][i]}</{tagg}>
          <p class="pitch">{t["p"][i]}</p>
          <a class="{knapp}" href="{PLAY[APPAR[i]]}">{TRE}{t["play"]}</a>
          <p class="fine">{t["gratis"][i]}</p>
        </div>'''


HJARNA = '''<div class="brain-stage" data-brain>
            <div class="halo"></div><div class="iris"></div><div class="iris2"></div>
            <div class="spark" style="--dx:70px;--dy:-60px"></div>
            <div class="spark" style="--dx:-80px;--dy:-30px;animation-delay:1.2s"></div>
            <div class="spark" style="--dx:40px;--dy:80px;animation-delay:2.4s"></div>
          </div>'''


def scen(l, app):
    """De två världarna. Klokrs natt ligger still och papperet med brädet dras in över den."""
    t = T[l]
    s = t["spel"]
    text = json.dumps(s, ensure_ascii=False).replace("'", "&#39;")
    return f'''<section class="svep" id="svep" data-start="{app}" data-andra="{t["titel"][1 - app]}" aria-label="{t["appar"]}">
      <div class="bana">
        <i class="stopp"></i><i class="stopp"></i>
        <article class="varld natt" id="varld-0" aria-label="{t["namn"][0]}">
          <div class="inre">{ord_(l, 0, "h1" if not app else "h2")}<div class="figur">{HJARNA}</div></div>
        </article>
        <article class="varld papper" id="varld-1" aria-label="{t["namn"][1]}">
          {ark("vanster")}
          <div class="rivduk"><canvas id="brade" data-text='{text}' role="img" aria-label="{t["bradet"]}"></canvas></div>
          <div class="inre">{ord_(l, 1, "h1" if app else "h2")}</div>
          <div class="status" id="status" role="status"><span class="spelare"><i class="sten bla"></i>{s["du"]}</span><b>{s["tur"]}</b><span class="spelare">{s["dator"]}<i class="sten rod"></i></span></div>
        </article>
      </div>
    </section>'''


def docka(l, app):
    t = T[l]
    return f'<nav class="docka" aria-label="{t["appar"]}"><i class="glid" aria-hidden="true"></i>' + "".join(
        f'<a href="{lank(l, i)}" data-till="{i}"{' aria-current="page"' if i == app else ""}><img src="/assets/spel/{a}-ikon.webp" width="28" height="28" alt="">{t["namn"][i]}</a>'
        for i, a in enumerate(APPAR)) + "</nav>"


def tele(l, spel, bild, alt):
    return (f'<span class="tele"><img src="/assets/spel/{spel}-{bild}-{l}.webp" width="520" height="{1101 if spel == "klokr" else 1167}" '
            f'alt="{alt}" loading="lazy"></span>')


def innehall(l, app):
    t = T[l]
    k = "".join(f'<figure><figcaption><small>{e}</small>{h}</figcaption>{tele(l, "klokr", b, h)}</figure>' for b, e, h in t["k_bilder"])
    f = "".join(f'<figure><figcaption>{h}</figcaption>{tele(l, "femirad", b, h)}</figure>' for b, h in t["f_bilder"])
    kt = "".join(f'<section class="glass" style="--c:var(--{c})"><h3>{h}</h3><ul>{"".join(f"<li>{x}</li>" for x in p)}</ul></section>'
                 for c, (h, p) in zip(("numeric", "core", "logic"), t["k_text"]))
    ft = "".join(f'<section><h3><span class="over">{h}</span></h3><ul>{"".join(f"<li>{x}</li>" for x in p)}</ul></section>' for h, p in t["f_text"])
    return f'''<div class="om om-natt" data-for="0"{" hidden" if app else ""}>
      <div class="remsa" tabindex="0" role="region" aria-label="{t["bilder"]}: {t["namn"][0]}">{k}</div>
      <div class="wrap tre">{kt}</div>
      <p class="wrap not">{t["k_not"]}</p>
    </div>
    <div class="om om-papper" data-for="1"{"" if app else " hidden"}>
      <div class="lager">
        <div class="remsa" tabindex="0" role="region" aria-label="{t["bilder"]}: {t["namn"][1]}">{f}</div>
        <div class="wrap tre">{ft}</div>
      </div>
    </div>'''


def jurkort(l, i):
    t = T[l]
    spel = APPAR[i]
    rader = "".join(f'<a href="{h}">{ik}<span>{a}<small>{b}</small></span></a>' for h, ik, (a, b) in zip(JUR[spel][l], (SKOLD, DOK, KORG), t["jur_lank"]))
    return (f'<nav class="{("natten", "lappen")[i]} legal" aria-label="{t["jur"]}: {t["namn"][i]}">'
            f'<h3 class="vems"><img src="/assets/spel/{spel}-ikon.webp" width="36" height="36" alt=""><span>{t["namn"][i]}</span></h3>{rader}</nav>')


def sidan(l, app):
    t = T[l]
    return huvud(l, app) + f'''
  {topp(l, app)}
  <main id="innehall">
    {scen(l, app)}
    {innehall(l, app)}
    <div class="slut">
      <section class="wrap" id="villkor">
        <h2>{t["jur"]}</h2>
        <div class="par">{jurkort(l, 0)}{jurkort(l, 1)}</div>
      </section>
      <footer class="wrap foot" aria-label="{t["foten"]}"><a href="mailto:support@klokr.se">support@klokr.se</a><small>{t["copy"]}</small></footer>
    </div>
  </main>
  {docka(l, app)}
</body>
</html>
'''


if __name__ == "__main__":
    kanter()
    for l in ("sv", "en"):
        for app in (0, 1):
            fil = ROT / adress(l, app).strip("/") / "index.html"
            fil.parent.mkdir(parents=True, exist_ok=True)
            fil.write_text(sidan(l, app))
            print(fil.relative_to(ROT))
