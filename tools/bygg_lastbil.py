#!/usr/bin/env python3
"""Bygger klokr.se/lastbil/: startsidan med provfrågorna, integritetspolicyn och villkoren.

    python3 tools/bygg_lastbil.py

Skriver bara lastbil/index.html, lastbil/integritet.html, lastbil/villkor.html och lastbil/skola/index.html (dit QR-koden på
skolornas affisch leder; appen öppnar samma adress, så den får aldrig ändras). Frågorna läses ur
tools/lastbil/fragor.json, som tools/lastbil/exportera.py hämtar ur appens repo.
lastbil/rattelser.json skrivs för hand: appen hämtar den, så adressen får aldrig ändras.
Påståendena i policyn bygger på appens kod (AndroidManifest.xml, Appen.kt, Kop.kt, Rattelser.kt, SpelActivity.kt,
Delar.kt). Ändras det appen sparar eller skickar: ändra här också.
"""
import json
import math
import random
import re
from html import escape
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent
FRAGOR = ROT / "tools/lastbil/fragor.json"
PUNKT = re.compile(r"(\d{1,2}[.)]|[a-zåäö][.)]|[-–—•])\s")
DATUM = "31 december 2026"
# Sätts till butikens adress när appen är släppt: https://play.google.com/store/apps/details?id=se.klokr.lastbil
PLAY = "https://play.google.com/store/apps/details?id=se.klokr.lastbil"

KALLOR = [
    ("Trafikverket, som håller proven", "https://www.trafikverket.se/"),
    ("Transportstyrelsen, som bestämmer vad proven ska mäta", "https://www.transportstyrelsen.se/"),
    ("TSFS 2012:41 om förarprov", "https://transportstyrelsen.se/TSFS/TSFS%202012_41k.pdf"),
    ("Sveriges riksdag, lagar och förordningar", "https://www.riksdagen.se/"),
    ("EUR-Lex, EU:s förordningar", "https://eur-lex.europa.eu/"),
]


def huvud(titel, besk, fil, extra=""):
    adress = "https://klokr.se/lastbil/" + fil
    return f'''<!DOCTYPE html>
<!-- Skapad av tools/bygg_lastbil.py. Ändra där, inte här. -->
<html lang="sv">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{titel}</title>
  <meta name="description" content="{besk}">
  <meta name="theme-color" content="#FFD300">
  <link rel="canonical" href="{adress}">
  <link rel="icon" href="/lastbil/ikon.svg" type="image/svg+xml">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{adress}">
  <meta property="og:title" content="{titel}">
  <meta property="og:description" content="{besk}">
  <meta property="og:locale" content="sv_SE">
  <link rel="preload" href="/lastbil/font/tratex.ttf" as="font" type="font/ttf" crossorigin>
  <link rel="stylesheet" href="/lastbil/stil.css">{extra}
</head>
<body>
  <a class="hoppa" href="#innehall">Till innehållet</a>
'''


MARKE = '<div class="marke wrap"><a href="/lastbil/"><img src="/lastbil/ikon.svg" width="40" height="40" alt="">Lastbilsprovet</a></div>'

FOT = '''  <footer class="wrap">
    <nav aria-label="Villkor och kontakt">
      <a href="/lastbil/integritet.html">Integritetspolicy</a>
      <a href="/lastbil/villkor.html">Villkor</a>
      <a href="mailto:support@klokr.se">support@klokr.se</a>
      <a href="/sv/">Klokr</a>
    </nav>
    <small>&copy; 2026 Rasmus Johansson (Enskild firma). Lastbilsprovet hör inte till Trafikverket eller Transportstyrelsen.</small>
  </footer>
</body>
</html>
'''


# ---------- Skivan ----------
def skiva():
    """Färdskrivarskivan ur skiss 1, med påhittade värden."""
    cx, cy, r0, r1, rr_ = 205, 196, 50, 132, 172
    omr = [("Trafikregler", .9), ("Vikter och mått", .86), ("Last", .84), ("Bromsar", .52), ("Fordonet", .77),
           ("Kör- och vilotider", .88), ("Miljö", .93), ("Föraren", .89)]
    slump = random.Random(7)

    def pt(r, a):
        return f"{cx + r * math.sin(a):.1f},{cy - r * math.cos(a):.1f}"

    h = f'<circle cx="{cx}" cy="{cy}" r="{rr_}" fill="#FFF"/>'
    for k in range(1, 6):
        h += f'<circle cx="{cx}" cy="{cy}" r="{r0 + (r1 - r0) * k / 5:.1f}" fill="none" stroke="#8FA39B" stroke-width="{1.4 if k == 5 else .6}"/>'
    for i in range(96):
        a, m = i / 96 * math.tau, i % 12 == 0
        h += f'<path d="M{pt(r0 if m else r1 - 5, a)}L{pt(rr_ if m else r1, a)}" stroke="#8FA39B" stroke-width="{1.2 if m else .7}"/>'
    for i, (namn, _) in enumerate(omr):
        mitt, ner = (i + .5) / 8 * math.tau, 2 <= i <= 5
        r, w = 158 if ner else 147, .39
        a, b = pt(r, mitt - (-w if ner else w)), pt(r, mitt + (-w if ner else w))
        farg, fet = ("#D9262D", 800) if i == 3 else ("#24282B", 500)
        h += (f'<path id="b{i}" d="M{a}A{r} {r} 0 0 {0 if ner else 1} {b}" fill="none"/>'
              f'<text font-size="{13.2 if len(namn) > 14 else 15}" font-weight="{fet}" fill="{farg}">'
              f'<textPath href="#b{i}" startOffset="50%" text-anchor="middle">{namn}</textPath></text>')
    h += f'<circle cx="{cx}" cy="{cy}" r="{r0 + (r1 - r0) * .8:.1f}" fill="none" stroke="#D9262D" stroke-width="3"/>'
    fore, punkter = .85, []
    for i in range(260):
        mal = omr[i * 8 // 260][1]
        fore = fore * .55 + (mal + (slump.random() - .5) * .3) * .45
        punkter.append(pt(r0 + (r1 - r0) * max(.2, min(1, fore)), i / 260 * math.tau))
    h += f'<path d="M{"L".join(punkter)}Z" fill="none" stroke="#24282B" stroke-width="1.9" stroke-linejoin="round"/>'
    h += (f'<circle cx="{cx}" cy="{cy}" r="{r0 - 3}" fill="#FFD300"/>'
          f'<text x="{cx}" y="{cy + 8}" text-anchor="middle" font-family="Tratex" font-size="42">42</text>'
          f'<text x="{cx}" y="{cy + 27}" text-anchor="middle" font-size="14.5">rätt av 55</text>')
    return ('<svg viewBox="33 24 344 344" role="img" aria-label="Exempel på appens skiva: din andel rätt ritas som en linje '
            f'runt åtta områden. Här ligger bromsarna under den röda gränsen." font-family="Atkinson" fill="#24282B">{h}</svg>')


# ---------- Frågorna ----------
def lasvy(k):
    """Källans text med citatet markerat. Öppnas av prov.js, utan skript går länken till originalet i stället."""
    if not k.get("stycke"):
        return ""
    def stycke(s):
        punkt = ' class="punkt"' if PUNKT.match(s.replace("\u27e6", "", 1)) else ""
        return f'<p{punkt}>{escape(s).replace(chr(0x27e6), "<mark>").replace(chr(0x27e7), "</mark>")}</p>'
    pdf = " (pdf)" if re.search(r"\.pdf($|[?#])", k["url"], re.I) else ""
    return (f'<dialog class="kalla" aria-label="Källan"><div class="overst"><p><b>{escape(k["titel"])}</b>{escape(k["hanvisning"])}</p>'
            f'<button type="button">Stäng</button></div><div class="text" tabindex="0">{"".join(map(stycke, k["stycke"]))}</div>'
            f'<p class="nederst"><a href="{escape(k["url"])}" target="_blank" rel="noopener">Öppna originalet{pdf}</a></p></dialog>')


def fraga(f, n, antal):
    svar = list(enumerate(f["svar"]))
    random.Random(f["id"]).shuffle(svar)   # rätt svar står först i filen
    li = "".join(f'<li{" data-ratt" if i == 0 else ""}>{escape(s)}</li>' for i, s in svar)
    k = f["kalla"]
    bild = f'\n          <div class="bild">{f["bild"]}</div>' if f.get("bild") else ""
    regel = f'<p>{escape(f["regel"])}</p>' if f.get("regel") else ""
    return f'''        <article class="fraga" id="fraga-{f["id"]}">
          <p class="etikett">Fråga {n} av {antal}. {escape(f["omrade"])}</p>
          <h3>{escape(f["fraga"])}</h3>{bild}
          <ul class="svar">{li}</ul>
          <details><summary>Visa svaret</summary><div class="facit">
            <p><b>Rätt svar:</b> {escape(f["svar"][0])}</p>
            <p>{escape(f["forklaring"])}</p>
            <div class="regel"><div><p class="rubrik">Regeln</p>{regel}<p>”{escape(k["citat"])}”</p><p><a class="ref" href="{escape(k["url"])}">Läs i källan: {escape(k["titel"])}, {escape(k["hanvisning"])}</a></p></div></div>
            {lasvy(k)}
          </div></details>
        </article>'''


def start():
    fragor = json.loads(FRAGOR.read_text())
    n = len(fragor)
    if n:
        prov = f'''<section id="prova">
      <h2>{n} frågor att prova direkt</h2>
      <p>Gratis och utan konto. Efter varje svar ser du förklaringen, regeln och var den står. Inget sparas.</p>
      <div id="provet">
        <div class="vagen" hidden aria-hidden="true">{"<i></i>" * n}</div>
{chr(10).join(fraga(f, i, n) for i, f in enumerate(fragor, 1))}
        <div class="fraga resultat" hidden></div>
      </div>
    </section>'''
    else:
        prov = '''<section id="prova">
      <h2>Frågor att prova</h2>
      <p class="kort">Provfrågorna läggs upp här när de är granskade.</p>
    </section>'''
    play = f'<a class="knapp" href="{PLAY}">Hämta på Google Play</a>' if PLAY else '<span class="knapp kommer">Kommer till Google Play</span>'
    las = f'<a class="knapp ljus" href="#prova">Prova {n} frågor</a>' if n else ""
    kallor = "".join(f'<li><a href="{u}">{t}</a></li>' for t, u in KALLOR)
    return huvud("Lastbilsprovet: öva inför C, CE och YKB",
                 "Öva inför teoriprovet för tung lastbil: C, CE och YKB gods. Du ser regeln bakom varje svar. Android-app, 199 kr en gång.",
                 "", '\n  <script src="/lastbil/prov.js" defer></script>') + f'''  <header class="topp">
    {MARKE}
    <div class="wrap hero">
      <div>
        <h1>Öva inför teoriprovet för tung lastbil</h1>
        <p>Lastbilsprovet är en app för C, CE och YKB gods. Du ser regeln bakom varje svar, inte bara vad som var rätt.</p>
        <div class="knappar">{play}{las}</div>
        <p>199 kr en gång. Ingen prenumeration, ingen reklam och inget konto. För Android.</p>
      </div>
      <figure>{skiva()}<figcaption>Skivan i appen ritas av dina svar. Håll linjen utanför den röda ringen. Värdena här är ett exempel.</figcaption></figure>
    </div>
  </header>
  <main id="innehall" class="wrap">
    {prov}
    <section class="tva">
      <div>
        <h2>Det här får du i appen</h2>
        <ul class="lista">
          <li><b>Regeln bakom varje svar</b>Klartext, citat ur källan och länk dit.</li>
          <li><b>76 genomgångar</b>Ett ämne i taget, med exempel. Räknefrågorna visas steg för steg.</li>
          <li><b>76 övningar</b>En till varje genomgång: flytta lasten, hitta felen i bilden och planera dagen.</li>
          <li><b>Fel kommer tillbaka</b>Dagen efter, efter tre dagar och efter en vecka.</li>
          <li><b>Övningsprov</b>Samma längd, tid och gräns som det riktiga provet.</li>
          <li><b>Provdag</b>Välj dag och se hur många frågor om dagen som räcker.</li>
          <li><b>Din chans att klara provet</b>En uppskattning ur dina svar, ingen garanti.</li>
          <li><b>Arbetsveckan</b>Ett spel i 3D där du jobbar en vecka som chaufför.</li>
          <li><b>Utan nät</b>Frågorna finns i telefonen.</li>
        </ul>
      </div>
      <div>
        <h2>Gratis att börja</h2>
        <ul class="lista">
          <li><b>Minst 10 frågor i varje område</b>Med regel och källa, precis som resten.</li>
          <li><b>Ett helt övningsprov</b>Med tid och resultat.</li>
          <li><b>Måndagen i Arbetsveckan</b>Kontrollera bilen, lasta och kör.</li>
          <li><b>199 kr för allt</b>Alla 995 frågor för C, CE och YKB, hur många övningsprov du vill och hela veckan.</li>
        </ul>
      </div>
    </section>
    <section>
      <h2>De riktiga proven</h2>
      <table>
        <thead><tr><th scope="col">Prov</th><th scope="col">Frågor</th><th scope="col">Räknas</th><th scope="col">Godkänt</th><th scope="col">Tid</th></tr></thead>
        <tbody>
          <tr><th scope="row">C och CE</th><td>60</td><td>55</td><td>44</td><td>40 min</td></tr>
          <tr><th scope="row">YKB gods</th><td>65</td><td>60</td><td>48</td><td>50 min</td></tr>
        </tbody>
      </table>
      <p>Uppgifterna är kontrollerade hos <a href="https://www.trafikverket.se/">Trafikverket</a> den 27 december 2026. Kontrollera alltid vad som gäller när du bokar.</p>
    </section>
    <section>
      <div class="fristaende">
        <h2>Fristående från myndigheterna</h2>
        <p>Lastbilsprovet hör inte till Trafikverket eller Transportstyrelsen. Frågorna är våra egna övningsfrågor, skrivna utifrån reglerna. De riktiga provfrågorna är hemliga, och appen kan inte lova att du blir godkänd.</p>
        <p>Källorna:</p>
        <ul>{kallor}</ul>
      </div>
    </section>
  </main>
''' + FOT


def skola():
    fran = "utm_source%3Dskola%26utm_medium%3Daffisch"
    return huvud("Skolpris på Lastbilsprovet", "Lås upp hela Lastbilsprovet för 149 kr via din skola.", "skola/",
                 '\n  <meta name="robots" content="noindex">\n  <script src="/lastbil/skola.js" defer></script>') + f'''  <header class="topp">
    {MARKE}
    <div class="wrap hero"><div>
      <h1>Hela Lastbilsprovet för 149 kr</h1>
      <p>Det är skolpriset. Ordinarie pris är 199 kr. Du betalar en gång i Google Play, utan prenumeration.</p>
      <div class="knappar"><a class="knapp" id="hamta" href="{PLAY}&amp;referrer={fran}">Öppna appen</a></div>
      <p>Har du inte appen kommer du till Google Play. Installera den och öppna den därifrån. Det är gratis att prova.</p>
      <p id="annan" hidden>Du verkar inte läsa det här på en Android-telefon. Appen finns bara för Android.</p>
    </div></div>
  </header>
  <main id="innehall" class="wrap">
    <section>
      <h2>Så får du skolpriset</h2>
      <ol>
        <li>Öppna appen och välj ditt prov.</li>
        <li>Tryck på kugghjulet högst upp till höger och sedan på Lås upp alla frågor.</li>
        <li>Priset ska vara 149 kr. Är det inte det trycker du på Jag har en kod från min skola och skriver <b>SKOLPRIS</b>.</li>
      </ol>
      <h2>Det här ingår</h2>
      <p>Alla 995 frågor för C, CE och YKB gods, med regeln bakom varje svar, hur många övningsprov du vill och hela spelet Arbetsveckan. <a href="/lastbil/">Läs mer och prova frågor</a></p>
    </section>
  </main>
''' + FOT


def dokument(fil, titel, besk, kropp):
    return huvud(titel + " | Lastbilsprovet", besk, fil) + f'''  <header class="topp smal">{MARKE}</header>
  <main id="innehall" class="wrap dok">
    <article>
      <h1>{titel}</h1>
      <p class="etikett">Senast uppdaterad {DATUM}</p>
{kropp}
    </article>
  </main>
''' + FOT


INTEGRITET = '''      <p>Det här gäller appen Lastbilsprovet (se.klokr.lastbil) och sidorna under klokr.se/lastbil. Klokr, Rasmus Johanssons enskilda firma i Sverige, är personuppgiftsansvarig. Frågor om dina uppgifter skickar du till <a href="mailto:support@klokr.se">support@klokr.se</a>.</p>
      <p>Kort sagt: dina svar sparas i telefonen. Flaggar du en fråga, berättar hur provet gick eller skriver till oss skickas det, utan namn. Appen har inget konto, ingen reklam och ingen användningsstatistik.</p>

      <h2>Det som sparas i telefonen</h2>
      <ul>
        <li>Vilket prov du valt, din provdag, dina svar, ett påbörjat övningsprov och resultaten på gjorda prov.</li>
        <li>I spelet Arbetsveckan: hur veckan gått, dina mynt i spelet, hur du utrustat lastbilen och texten du skrivit på takskylten.</li>
        <li>Om köpet är gjort, så att appen fungerar utan nät.</li>
        <li>De senaste filerna från klokr.se, med rättelser av frågor och justeringen av hur din chans räknas ut.</li>
        <li>Frågor du har flaggat, om du har svarat på hur provet gick, dina meddelanden till oss med svaren, och det som väntar på att skickas. Det följer inte med i säkerhetskopian.</li>
      </ul>
      <p>Vi kommer inte åt något av det, utom det du själv väljer att skicka enligt nedan. Har du säkerhetskopiering påslagen i Android kan appens filer kopieras till ditt eget Google-konto och följa med till en ny telefon. Den kopian styr du i telefonens inställningar, och Googles villkor gäller för den.</p>

      <h2>Filer från klokr.se</h2>
      <p>När appen startar hämtar den, högst en gång per dygn, filerna rattelser.json och chans.json under klokr.se/lastbil. Med den första kan vi dölja eller rätta en fråga och med den andra justera hur din chans att klara provet räknas ut, utan att du behöver uppdatera appen. Utan nät försöker appen igen vid en senare start.</p>
      <p>Anropet innehåller inga uppgifter om dig eller dina svar. Appen skickar inga kakor och inga parametrar, och uppger bara namnet Lastbilsprovet som avsändare. Som vid all trafik på internet ser servern din IP-adress och tidpunkten. Sidan ligger på GitHub Pages, och GitHub kan spara sådana uppgifter i sina loggar, bland annat för säkerheten. GitHub kan behandla dem utanför EU och EES. Läs mer i <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHubs integritetsmeddelande</a>. Vi får inte del av loggarna och använder inte adressen till något.</p>
      <p>Grunden är vårt berättigade intresse av att kunna rätta fel i frågorna och i uppskattningen.</p>

      <h2>Köpet via Google Play</h2>
      <p>Hela appen låses upp med ett köp i Google Play. Betalningen sköts av Google, och vi får aldrig dina kort- eller bankuppgifter. Appen frågar Google Play om köpet finns när den startar och när du kommer tillbaka till den. I Googles säljarverktyg ser vi uppgifter om beställningen, till exempel ordernummer, belopp och datum, och vi behöver dem för bokföringen och för återbetalningar.</p>
      <p>Googles betalningsbibliotek ingår i appen och kan skicka teknisk information om köpfunktionen till Google. Google kan också visa oss sammanlagd statistik om installationer och krascher, beroende på dina inställningar i telefonen. Se <a href="https://policies.google.com/privacy">Googles integritetspolicy</a>.</p>
      <p>Grunden för köpet är avtalet med dig. Uppgifter som bokföringslagen kräver sparas så länge lagen säger.</p>
      <p>Har du en kod från din skola öppnar appen Google Play, där koden löses in. Skolan får ingen uppgift från oss om hur du använder appen.</p>
      <p>Kommer du via en skolas affisch kan du få ett lägre pris. Första gången appen öppnas frågar den Google Play varifrån installationen kom, och sparar i telefonen om det var från en skola. Appen skickar inte det till oss. Google visar oss hur många som har installerat appen via varje affisch, utan att vi ser vilka det är.</p>

      <h2>När du flaggar en fråga</h2>
      <p>Trycker du på ”Flagga frågan” och väljer en sort skickar appen frågans nummer och version, sorten, svaret du hade valt, det du skriver och appens version. Servern sätter tiden. Appen skickar inget namn, ingen adress och inget nummer för dig eller telefonen. Varje flagga får en ny slumpad nyckel så att den inte räknas två gånger om den skickas om. Nyckeln går inte att koppla till dig eller telefonen. Skriv inte personuppgifter i kommentaren. Du kan ångra tills panelen stängs och flaggan har skickats. Det första dygnet efter installationen väntar appen med att skicka.</p>
      <p>Flaggan tas emot i Googles tjänst Firebase Realtime Database, med lagring i Belgien. Google är vårt personuppgiftsbiträde och <a href="https://firebase.google.com/support/privacy">sparar IP-adress och appens namn i några dagar</a>. Vi hämtar flaggorna till vår egen dator och tar bort dem ur databasen. Vi tar hjälp av en AI-tjänst från Anthropic för att pröva dem, och Anthropic kan behandla uppgifter utanför EU och EES.</p>
      <p>Grunden är vårt berättigade intresse av att rätta fel i frågorna. Vi sparar flaggorna i högst 24 månader. Eftersom flaggan inte är kopplad till dig kan vi oftast inte hitta just din. Skriv till oss och berätta vad du skrev så letar vi.</p>

      <h2>När du berättar hur provet gick</h2>
      <p>Har du valt en provdag kan appen fråga hur det gick, med en notis om du tillåter det. Svarar du skickar appen vilket prov det gällde, om du klarade det, antal rätt om du skriver det, den chans appen visade, hur många frågor du har svarat på, din andel rätt per område, hur många frågor du har svarat på igen efter minst två veckor, andelen rätt av dem och appens version. Andelarna är avrundade till 5 procent. Servern sätter tiden. Datumet för ditt prov skickas inte, och inte heller namn eller nummer för dig eller telefonen.</p>
      <p>Klarade du inte provet kan du skriva vad vi kan göra bättre. Texten skickas för sig, med appens version. Skriv inte personuppgifter i den.</p>
      <p>Uppgifterna får en slumpad nyckel, tas emot och hämtas på samma sätt som flaggorna. Vi använder svaren för att göra uppskattningen av din chans bättre och texterna för att förbättra appen. Grunden är vårt berättigade intresse av det. Vi sparar svaren i högst 24 månader. Eftersom de inte är kopplade till dig kan vi oftast inte hitta just ditt.</p>

      <h2>När du skriver till oss</h2>
      <p>Under ”Skriv till oss” i appen skickar du ett meddelande direkt till oss. Appen skickar det du skriver och appens version, och servern sätter tiden. Inget namn, ingen adress och inget nummer för dig eller telefonen följer med. Meddelandet får en slumpad nyckel. Skriver du igen inom 90 dagar skickas också nyckeln för det första meddelandet, så att vi ser att de hör ihop. Skriv inte namn eller kontaktuppgifter.</p>
      <p>Meddelandet tas emot och hämtas på samma sätt som flaggorna. Vårt svar läggs i samma databas under meddelandets nyckel, och appen hämtar det därifrån. Den som har nyckeln kan läsa svaret, och nyckeln finns bara i din telefon och hos oss. Svaret tas bort ur databasen efter 90 dagar men finns kvar i din telefon.</p>
      <p>Du kan också mejla till support@klokr.se. Då får vi din adress, ditt namn om din mejlapp skickar det, och det du skriver. Vår mejl hanteras av Zoho.</p>
      <p>Vi tar hjälp av en AI-tjänst från Anthropic för att sortera det som kommer in och skriva utkast till svar. Anthropic får då texten, och för mejl även avsändaren, och kan behandla uppgifter utanför EU och EES, bland annat i USA. Inget svar skickas utan att en människa har läst och godkänt det.</p>
      <p>Grunden är vårt berättigade intresse av att kunna svara dig och rätta fel. Meddelanden från appen sparar vi i högst 24 månader och mejl så länge det behövs för att hantera ärendet. Vill du att något raderas tidigare, skriv till oss.</p>

      <h2>Länkar och sidan klokr.se/lastbil</h2>
      <p>Länkarna till källorna öppnas i din webbläsare, och där gäller den andra sidans regler. Frågorna på klokr.se/lastbil räknas i din webbläsare. Sidan använder inga kakor, sparar inga svar och har ingen statistik. GitHub Pages hanterar besöket på det sätt som beskrivs ovan.</p>
      <p>Spelet Arbetsveckan följer med i appen och hämtar ingenting från nätet.</p>

      <h2>Radera</h2>
      <p>”Börja om från början” i inställningarna tömmer dina svar och prov. Spelets sparade vecka, köpet, det du har flaggat och dina meddelanden till oss finns kvar. Allt i telefonen försvinner när du rensar appens data eller avinstallerar. En säkerhetskopia i ditt Google-konto kan läsa tillbaka uppgifterna vid en ny installation, och den tar du bort i Googles inställningar.</p>

      <h2>Dina rättigheter</h2>
      <p>Du har rätt att få veta vilka uppgifter vi har om dig, få fel rättade, få uppgifter raderade, invända mot behandlingen och få ut dina uppgifter. Skriv till <a href="mailto:support@klokr.se">support@klokr.se</a>. Du kan också klaga till <a href="https://www.imy.se/">Integritetsskyddsmyndigheten</a>.</p>

      <h2>Ändringar</h2>
      <p>Ändrar vi något väsentligt uppdaterar vi den här sidan och datumet överst.</p>'''

VILLKOR = '''      <p>Villkoren gäller appen Lastbilsprovet, som ges ut av Klokr, Rasmus Johanssons enskilda firma. Kontakt: <a href="mailto:support@klokr.se">support@klokr.se</a>.</p>

      <h2>Vad appen är</h2>
      <p>Lastbilsprovet är en övningsapp för teoriproven C, CE och YKB gods. Den hör inte till Trafikverket eller Transportstyrelsen. Frågorna är våra egna och är inte frågorna på det riktiga provet. Appen ersätter inte utbildning, och vi kan inte lova att du blir godkänd. Appen kan visa en uppskattning av din chans att klara provet. Den bygger på dina svar i appen. Provet har andra frågor, och uppskattningen är ingen garanti.</p>

      <h2>Rätt och fel</h2>
      <p>Varje fråga har en angiven källa. Regler ändras och vi kan göra fel. Säger appen något annat än den gällande regeln är det regeln som gäller. Hittar du ett fel, tryck på ”Flagga frågan”. Rättelser kan komma till appen utan uppdatering, och då kan en fråga ändras eller försvinna.</p>

      <h2>Gratis och köp</h2>
      <p>En del av appen är gratis. Resten låses upp med ett engångsköp i Google Play. Det är ingen prenumeration. Priset visas i Google Play innan du betalar. Köpet hör till ditt Google-konto, och på en ny telefon trycker du på ”Återställ köp”.</p>
      <p>Betalning och återbetalning går genom Google Play, och <a href="https://play.google.com/intl/sv_se/about/play-terms/">Google Plays användarvillkor</a> gäller för det. Villkoren inskränker inte de rättigheter du har som konsument enligt svensk lag.</p>

      <h2>Koder från skolor</h2>
      <p>En gratiskod löses in en gång i Google Play och ger samma innehåll som köpet. Koden kan ha en sista dag, kan inte bytas mot pengar och får inte säljas vidare.</p>
      <p>Skolpriset ger samma innehåll som köpet till ordinarie pris. Vi kan ändra eller avsluta skolpriset, men det du redan har köpt behåller du.</p>

      <h2>Spelet Arbetsveckan</h2>
      <p>Mynten finns bara i spelet. De är inte riktiga pengar, går inte att köpa eller växla in och har inget värde utanför spelet. Orter, kunder och händelser är påhittade. Körningen i spelet är förenklad och ersätter inte övningskörning.</p>

      <h2>Vad du får göra</h2>
      <p>Du får använda appen för din egen övning. Frågorna, texterna, ritningarna och spelet får inte kopieras, säljas eller spridas vidare utan vårt tillstånd. Citaten ur lagar och föreskrifter är myndigheternas texter.</p>

      <h2>Ansvar</h2>
      <p>Vi försöker hålla appen rätt och i drift men kan inte garantera att den alltid fungerar. Vi ansvarar för skador så långt tvingande lag kräver.</p>

      <h2>Tvist</h2>
      <p>Svensk lag gäller. Är vi inte överens, skriv till oss först. Du kan också vända dig till <a href="https://www.arn.se/">Allmänna reklamationsnämnden</a> eller till domstol.</p>

      <h2>Personuppgifter</h2>
      <p>Se <a href="/lastbil/integritet.html">integritetspolicyn</a>.</p>'''


if __name__ == "__main__":
    for fil, sida in (("index.html", start()),
                      ("integritet.html", dokument("integritet.html", "Integritetspolicy", "Vad appen Lastbilsprovet sparar och skickar.", INTEGRITET)),
                      ("villkor.html", dokument("villkor.html", "Villkor", "Villkor för appen Lastbilsprovet.", VILLKOR)),
                      ("skola/index.html", skola())):
        (ROT / "lastbil" / fil).parent.mkdir(exist_ok=True)
        (ROT / "lastbil" / fil).write_text(sida)
        print("lastbil/" + fil)
