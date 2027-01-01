#!/usr/bin/env python3
"""Bygger klokr.se: / och /sv/ (börjar i Klokr), /femirad/ och /sv/femirad/ (samma sida, börjar i Fem i rad)
provets egna sidor /free-iq-test/ och /sv/gratis-iq-test/, och spelets egna sidor /gomoku/ och /sv/luffarschack/ (texterna i tools/guide.py).

    python3 tools/bygg.py

Skriver bara de åtta sidorna. Juridiksidorna, /challenge/, /iqtest/, app-ads.txt
och .well-known skrivs för hand och rörs aldrig härifrån. Apparna och Google Play länkar till dem.
3D-brädet buntas för sig med tools/brade/bunta.sh. Träbitarna i assets/tra renderas med tools/tra/gor_webb.py. Provets frågor skapas av Klokrs motor med tools/iq/exportera.sh.

Texterna är butikstexterna (Klokr/docs/BUTIK.md, Klokr/design/play/lista_*.json, Femirad/play/texter.md,
Femirad/play/grafik/gor_butik.py) och appens egna ord (strings.xml). Ändras de där: ändra här också.
"""
import json
from pathlib import Path

from guide import G, diagram, kontroll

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
        "Fem i rad på träbräde i 3D. Mot datorn, en kompis eller online. Även renju."),
  namn=("Klokr", "Fem i rad"), hoppa="Till innehållet", appar="Apparna", sprak="Språk", villkor="Villkor", play="Hämta på Google Play",
  h=("Mät din IQ på tio minuter", "Få fem i rad och vinn"),
  p=("Klokr mäter hur du tänker och tränar dig att tänka skarpare. Alla frågor skapas av appen, så du får aldrig samma fråga två gånger.",
     "Spela med svarta och vita stenar på ett träbräde i 3D, eller med kryss och ring på rutat papper som i skolbänken."),
  gratis=("Gratis med annonser · Svenska och engelska", "Gratis med annonser mellan partierna. Med ett enda köp tar du bort dem. Från 13 år."),
  spel=dict(du="Du", dator="Datorn", tur="Din tur", tanker="Tänker …", vann="Fem i rad!", forlorade="Datorn vann", lika="Oavgjort", vidare="Tryck för att fortsätta"),
  bradet="Träbrädet i 3D. Tryck där du vill lägga din sten.", zoom=("Zooma in", "Zooma ut", "Hela brädet"),
  bilder="Bilder ur appen",
  k_bilder=[("fraga", "36 sorters frågor", "Nya frågor i 3D varje gång"), ("analys", "Förmågeanalys", "Se var du är starkast"), ("klattra", "Vägen", "Klättra och öppna nya spel"),
            ("dagens", "Dagens utmaning", "Fem frågor, samma för alla"), ("utmana", "Utmana en vän", "Samma tolv frågor. Högst IQ vinner."), ("topplista", "Topplista", "Ta en plats på veckans pall")],
  f_bilder=[("vinst", "Fem i rad på träbräde i 3D"), ("analys", "Se var du kunde ha vunnit"), ("skolan", "Lär dig spela och se din stil"), ("problem", "Ett nytt problem varje dag"),
            ("renju", "Renju med alla förbud"), ("niva", "Tio nivåer mot datorn"), ("lobby", "Hitta ett bord eller öppna ett eget"), ("start", "Ensam, ihop eller online")],
  f_braden=("Välj bräde", "Med svarta och vita eller blå och röda stenar.", ["Ask", "Körsbär", "Valnöt", "Marmor", "Filt"]),
  k_text=[("Mät", ["IQ-test: 24 frågor på 10 minuter. Du får ett IQ-värde och en profil över fyra förmågor: spatial, numerisk, verbal och logisk.",
                   "Utökat test: 40 frågor och en rapport om dina styrkor, ditt tempo och dina felmönster.",
                   "Förmågeanalys: se hur du utvecklas över tid och var du är starkast och svagast."]),
          ("Klättra", ["Korta etapper om fyra frågor som blir svårare ju bättre det går. 36 sorters frågor, många i 3D. Hur högt når du?",
                       "Dagens utmaning: fem frågor, samma för alla i dag.",
                       "Veckans utmaning: ett försök, samma för alla, och en topplista med pall.",
                       "Träna på fel: ta om frågorna du har missat, med förklaringar och bilder som visar lösningen."]),
          ("Spela", ["Utmana en vän: samma tolv frågor till er båda. Högst IQ vinner.",
                     "Fyra spel som öppnas när du klättrar: Blixtnät, Talström, Minnesmatris och Nätbyggaren."])],
  k_not="Klokr Pro tar bort alla annonser med ett engångsköp. Klokr är ett spel och ett träningsverktyg, inte ett kliniskt eller psykologiskt test.",
  f_text=[("Spela på ditt sätt", ["Mot datorn på tio nivåer, från lugn nybörjare till nivå 10, som sällan missar ett hot. Slår du den får du en pokal bredvid ditt namn.",
                                  "Två på samma telefon, perfekt på bussen eller vid köksbordet.",
                                  "Online mot spelare på din nivå: snabbt parti med en minut per drag, eller långsamt parti där du gör ditt drag när du har tid.",
                                  "Med en vän: skicka en länk. Den som inte har appen kan spela direkt i webbläsaren. Sitter ni bredvid varandra räcker en QR-kod."]),
          ("Välj regler", ["Klassiskt: oändligt bräde, fem eller fler i rad vinner.",
                           "Renju: 15×15, där svart inte får göra dubbel trea, dubbel fyra eller fler än fem i rad. Förbjudna punkter markeras på brädet. Alla Renjuförbundets öppningar finns: RIF, Yamaguchi, Soosõrv, Taraguchi och Sakata.",
                           "Turnering: 15×15 eller 19×19, exakt fem i rad, öppningen Swap2 och betänketid med byo-yomi.",
                           "Egna regler: välj bräde, öppning (fri, Swap, Swap2, Pro eller Pro2) och klocka, och spara dem till nästa gång.",
                           "Öppna ett bord i lobbyn med dina regler eller sätt dig vid någon annans."]),
          ("Bli bättre", ["Skolan: nybörjare lär sig grunderna i fem korta lektioner och ett första parti med hjälp på vägen. Det finns även en lektion i renju.",
                          "Din stil: se om du är anfallare eller försvarare, vilka hot du stoppar och vilka du missar. Övningarna väljs efter det du missar, ibland ur dina egna partier.",
                          "Analys efter partiet: se var du kunde ha vunnit och vilket drag som hade varit bättre.",
                          "Dagens problem: hitta vägen till vinst. Det finns fler att öva på, från lätta till svåra."]),
          ("Klättra i rank", ["Samla poäng och klättra från Nybörjare via Brons, Silver, Guld och Diamant till Mästare och Stormästare. De två högsta når du bara online.",
                              "Spara spelare du har mött som rivaler och utmana dem igen. Du får en notis när det är din tur.",
                              "Inget konto behövs – du väljer bara ett namn.",
                              "Saknar du något? Skriv i förslagslådan i appen, så får du svar där."])],
  jur="Integritet och villkor",
  jur_lank=[("Integritetspolicy", "Hur vi hanterar dina uppgifter"), ("Användarvillkor", "Regler för att använda appen"), ("Radera konto", "Ta bort din profil och data")],
  # Provet (appens "Första provet": strings.xml trial_*, q_*, ability_*)
  iq_titel="Gratis IQ-test på svenska – 8 frågor, resultat direkt",
  iq_besk="Gör ett gratis IQ-test direkt i webbläsaren. Åtta frågor om logik, tal, rum och ord. Du ser din uppskattning direkt, utan att registrera dig.",
  prova="Prova gratis här", iq_h2="Prova Klokr direkt här", iq_p="Åtta frågor ur appen, två per förmåga. Du får en första uppskattning direkt, utan att registrera dig.",
  iq_lank="Mer om testet och vad resultatet betyder",
  iq_h1="Gratis IQ-test", iq_lead="Åtta frågor, resultat direkt. Ingen registrering och ingen e-post.", laddar="Hämtar frågorna …", noscript="Testet behöver JavaScript.",
  prov=dict(fraga="Fråga %1 av %2", formagor=["Logiskt", "Numeriskt", "Spatialt", "Verbalt"], svara="Svara", alt="Alternativ",
    q=dict(matrix="Vilken figur passar i den tomma rutan?", mirror="Vilken är spegelbilden? Den får vara vriden.", rotation="Vilken är samma form, vriden?",
           odd="Tre är samma form, vriden. Vilken är det inte? Spegelvänd räknas som en annan form.",
           solid="Vilken är samma figur, vriden? En spegelbild räknas inte. Alla delar syns.", solidMirror="Vilken är spegelbilden av figuren? Den får vara vriden. Alla delar syns.",
           solidOdd="Tre är samma figur, vriden. Vilken är det inte? Spegelvänd räknas som en annan. Alla delar syns.",
           numgrid="Alla rader, eller alla kolumner, följer samma räkneregel. Vilket tal ska stå där ? är?",
           number="Vilket tal kommer härnäst?", numberGap="Vilket tal ska stå där ? är?", letter="Vilken bokstav kommer härnäst?", letterGap="Vilken bokstav ska stå där ? är?"),
    uppskattning="Första uppskattning", troligen="IQ troligen", antal="%1 av %2 rätt", grov="Dina förmågor · grov bild", starkast="Starkast",
    **{"not": "Åtta frågor ger ett brett spann. Hela testet i appen gör det smalare: 24 frågor på 10 minuter."},
    ingen="Ingen uppskattning än", ingenNot="Provet hittade inte din nivå. Klättra i appen börjar från grunden och letar upp den.",
    hela="Gör hela testet i appen", om="Gör om provet", fin="Klokr är ett spel och ett träningsverktyg, inte ett kliniskt eller psykologiskt test.",
    fel="Frågorna gick inte att hämta. Ladda om sidan och försök igen."),
  iq_text=[
   ("Så fungerar testet", ["Du får två frågor var om logik, tal, former och ord. De fyra första är lätta. De fyra sista anpassas efter hur det har gått, så att svaren säger så mycket som möjligt om just din nivå.",
     "Frågorna är skapade av samma motor som i appen Klokr, och resultatet räknas på samma sätt som appens första prov. Det finns ingen tidsgräns här, så ta den tid du behöver."]),
   ("Vad betyder resultatet?", ["IQ är ett mått på hur du klarar problemlösning jämfört med andra. Skalan är gjord så att 100 är medel, och ungefär två av tre hamnar mellan 85 och 115.", "TABELL"]),
   ("Hur säkert är ett gratis IQ-test på nätet?", ["Åtta frågor räcker för en fingervisning, inte för ett exakt värde. Därför visar vi ett spann i stället för en enda siffra: ditt resultat ligger troligen där, men inte säkert.",
     "Med fler frågor blir spannet smalare. Hela testet i appen har 24 frågor på 10 minuter, och det utökade har 40. Vill du ha ett värde som gäller hos en myndighet eller en förening behöver du ett övervakat test hos en legitimerad psykolog eller en testorganisation."])],
  iq_tabell=("IQ", "Andel av befolkningen", [("Över 130", "ungefär 2 %"), ("115–130", "ungefär 14 %"), ("100–115", "ungefär 34 %"), ("85–100", "ungefär 34 %"), ("70–85", "ungefär 14 %"), ("Under 70", "ungefär 2 %")]),
  iq_fragor_h="Vanliga frågor",
  iq_fragor=[("Är IQ-testet verkligen gratis?", "Ja. Provet på den här sidan kostar inget och du ser hela resultatet direkt. Appen är också gratis, med annonser."),
             ("Behöver jag registrera mig?", "Nej. Vi ber varken om namn eller e-post."),
             ("Sparas mina svar?", "Nej. Allt räknas i din webbläsare och inget skickas till oss. Laddar du om sidan börjar provet om."),
             ("Hur lång tid tar det?", "Det finns ingen tidsgräns. De flesta frågor går att lösa på under en minut."),
             ("Kan jag göra om testet?", "Ja, och du får oftast andra frågor. Men man blir bättre av att öva på frågetyperna, så det första försöket säger mest.")],
  iq_app_h="Hur högt når du?", mer_klokr="Mer om Klokr",
  foten="Support", copy="&copy; 2026 Rasmus Johansson (Enskild firma)"),
 "en": dict(
  titel=("Klokr – IQ test and brain training", "Five in a Row – Gomoku"),
  besk=("Klokr measures how you think and trains you to think sharper. IQ test by ability, daily puzzles and duels with friends.",
        "Gomoku and Renju on a 3D wooden board. Play the computer, friends or strangers."),
  namn=("Klokr", "Five in a Row"), hoppa="Skip to content", appar="The apps", sprak="Language", villkor="Terms", play="Get it on Google Play",
  h=("Measure your IQ in ten minutes", "Get five in a row to win"),
  p=("Klokr measures how you think and trains you to think sharper. Every question is generated by the app, so you never get the same question twice.",
     "Play Five in a Row, also known as Gomoku, with black and white stones on a wooden board in 3D. Or with X’s and O’s on graph paper."),
  gratis=("Free with ads · English and Swedish", "Free, with ads between games. A one-time purchase removes them. Ages 13 and up."),
  spel=dict(du="You", dator="Computer", tur="Your turn", tanker="Thinking …", vann="Five in a row!", forlorade="Computer won", lika="Draw", vidare="Tap to continue"),
  bradet="The wooden board in 3D. Tap where you want to place your stone.", zoom=("Zoom in", "Zoom out", "Whole board"),
  bilder="Pictures from the app",
  k_bilder=[("fraga", "36 kinds of questions", "Fresh 3D questions every time"), ("analys", "Ability analysis", "See where you’re strongest"), ("klattra", "The path", "Climb and unlock new games"),
            ("dagens", "Daily puzzle", "Five questions, the same for everyone"), ("utmana", "Challenge a friend", "Same questions. Highest IQ wins."), ("topplista", "Leaderboard", "Make this week’s podium")],
  f_bilder=[("vinst", "Five in a row on a 3D wooden board"), ("analys", "See where you could have won"), ("skolan", "Learn to play and see your style"), ("problem", "A new puzzle every day"),
            ("renju", "Renju with every forbidden move"), ("niva", "Ten levels against the computer"), ("lobby", "Find a table or open your own"), ("start", "Solo, together or online")],
  f_braden=("Choose your board", "With black and white or blue and red stones.", ["Ash", "Cherry", "Walnut", "Marble", "Felt"]),
  k_text=[("Measure", ["IQ test: 24 questions in 10 minutes. You get an IQ score and a profile of four abilities: spatial, numerical, verbal and logical.",
                       "Extended test: 40 questions and a report on your strengths, your pace and your error patterns.",
                       "Ability analysis: follow your progress over time and see where you are strongest and weakest."]),
          ("Climb", ["Short stages of four questions that get harder the better you do. 36 kinds of questions, many in 3D. How high can you climb?",
                     "Daily puzzle: five questions, the same for everyone today.",
                     "Weekly challenge: one attempt, the same for everyone, and a leaderboard with a podium.",
                     "Train on mistakes: retry the questions you missed, with explanations and pictures that show the solution."]),
          ("Play", ["Challenge a friend: the same twelve questions for both of you. Highest IQ wins.",
                    "Four games that unlock as you climb: Flash Grid, Number Stream, Memory Matrix and Net Builder."])],
  k_not="Klokr Pro removes all ads with a one-time purchase. Klokr is a game and a training tool, not a clinical or psychological test.",
  f_text=[("Play your way", ["Against the computer on ten levels, from a relaxed beginner to a level 10 that punishes every mistake. Beat it and you get a trophy next to your name.",
                             "Two players on one phone, perfect on the bus or at the kitchen table.",
                             "Online against players at your level: a quick game with one minute per move, or a slow game where you move when you have time.",
                             "With a friend: send a link. Friends without the app can play right in the browser. If you’re sitting together, a QR code is all you need."]),
          ("Choose your rules", ["Classic: endless board, five or more in a row wins.",
                                 "Renju: 15×15, where Black can’t make a double three, a double four, or six or more in a row. Forbidden points are marked on the board. All the Renju federation’s openings are here: RIF, Yamaguchi, Soosõrv, Taraguchi and Sakata.",
                                 "Tournament: 15×15 or 19×19, exactly five in a row, Swap2 opening and a byo-yomi clock.",
                                 "Custom rules: pick the board, the opening (free, Swap, Swap2, Pro or Pro2) and the clock, and save them for next time.",
                                 "Open a table in the lobby with your rules, or sit down at someone else’s."]),
          ("Get better", ["School: beginners learn the basics in five short lessons and a first game with tips along the way. There’s a renju lesson too.",
                          "Your style: see whether you’re an attacker or a defender, which threats you block and which ones you miss. Practice is picked from what you miss, sometimes from your own games.",
                          "Analysis after the game: see where you could have won and which move was better.",
                          "Daily puzzle: find the way to win. There are plenty more to practice on, from easy to hard."]),
          ("Climb the ranks", ["Earn points and climb from Beginner through Bronze, Silver, Gold and Diamond to Master and Grandmaster. The top two can only be reached online.",
                               "Save opponents as rivals and challenge them again. You get a notification when it is your turn.",
                               "No account needed – just pick a name.",
                               "Missing something? Use the suggestion box in the app and we’ll reply there."])],
  jur="Privacy and terms",
  jur_lank=[("Privacy Policy", "How we handle your data"), ("Terms of Use", "Rules for using the app"), ("Delete account", "Remove your profile and data")],
  iq_titel="Free IQ test – 8 questions, instant results",
  iq_besk="Take a free IQ test right in your browser. Eight questions on logic, numbers, shapes and words. See your estimate straight away, no sign-up.",
  prova="Try it free here", iq_h2="Try Klokr right here", iq_p="Eight questions from the app, two for each ability. You get a first estimate straight away, no sign-up.",
  iq_lank="More about the test and what the result means",
  iq_h1="Free IQ test", iq_lead="Eight questions, instant results. No sign-up and no email.", laddar="Loading the questions …", noscript="The test needs JavaScript.",
  prov=dict(fraga="Question %1 of %2", formagor=["Logical", "Numerical", "Spatial", "Verbal"], svara="Answer", alt="Option",
    q=dict(matrix="Which figure fits in the empty square?", mirror="Which one is the mirror image? It may be rotated.", rotation="Which one is the same shape, rotated?",
           odd="Three are the same shape, rotated. Which one is not? A mirror image counts as a different shape.",
           solid="Which one is the same figure, rotated? A mirror image does not count. All parts are visible.", solidMirror="Which one is the mirror image of the figure? It may be rotated. All parts are visible.",
           solidOdd="Three are the same figure, rotated. Which one is not? A mirror image counts as different. All parts are visible.",
           numgrid="Every row, or every column, follows the same arithmetic rule. Which number belongs where the ? is?",
           number="Which number comes next?", numberGap="Which number belongs where the ? is?", letter="Which letter comes next?", letterGap="Which letter belongs where the ? is?"),
    uppskattning="First estimate", troligen="IQ likely", antal="%1 of %2 right", grov="Your abilities · rough picture", starkast="Strongest",
    **{"not": "Eight questions give a wide range. The full test in the app narrows it: 24 questions in 10 minutes."},
    ingen="No estimate yet", ingenNot="The test did not find your level. Climb in the app starts from the basics and finds it.",
    hela="Take the full test in the app", om="Retake the quick test", fin="Klokr is a game and a training tool, not a clinical or psychological test.",
    fel="The questions could not be loaded. Reload the page and try again."),
  iq_text=[
   ("How the test works", ["You get two questions each on logic, numbers, shapes and words. The first four are easy. The last four adapt to how you are doing, so that your answers say as much as possible about your level.",
     "The questions are made by the same engine as in the Klokr app, and the result is calculated the same way as the app’s quick test. There is no time limit here, so take the time you need."]),
   ("What does the result mean?", ["IQ is a measure of how you do at problem solving compared with other people. The scale is set so that 100 is average, and about two in three people land between 85 and 115.", "TABELL"]),
   ("How accurate is a free online IQ test?", ["Eight questions are enough for a rough idea, not for an exact number. That is why we show a range instead of a single score: your result is likely in there, but not certain to be.",
     "More questions make the range narrower. The full test in the app has 24 questions in 10 minutes, and the extended one has 40. If you need a score that an authority or a society will accept, you need a supervised test with a licensed psychologist or a testing organisation."])],
  iq_tabell=("IQ", "Share of the population", [("Above 130", "about 2%"), ("115–130", "about 14%"), ("100–115", "about 34%"), ("85–100", "about 34%"), ("70–85", "about 14%"), ("Below 70", "about 2%")]),
  iq_fragor_h="Common questions",
  iq_fragor=[("Is the IQ test really free?", "Yes. The test on this page costs nothing and you see the whole result straight away. The app is free too, with ads."),
             ("Do I need to sign up?", "No. We ask for neither your name nor your email."),
             ("Are my answers saved?", "No. Everything is calculated in your browser and nothing is sent to us. If you reload the page the test starts over."),
             ("How long does it take?", "There is no time limit. Most questions can be solved in under a minute."),
             ("Can I take the test again?", "Yes, and you will usually get different questions. But practice makes you better at the question types, so your first try says the most.")],
  iq_app_h="How high can you go?", mer_klokr="More about Klokr",
  foten="Support", copy="&copy; 2026 Rasmus Johansson (Sole Proprietorship)"),
}

# Länkarna som apparna, Google Play och gamla mejl använder. Ändra dem aldrig.
JUR = {"klokr": {"sv": ["/sv/privacy_policy.html", "/sv/terms.html", "/radera_konto.html?lang=sv"],
                 "en": ["/privacy_policy.html", "/terms.html", "/radera_konto.html?lang=en"]},
       "femirad": {l: [f"/femirad/{s}.html#{l}" for s in ("integritet", "villkor", "radera")] for l in ("sv", "en")}}
APPAR = ("klokr", "femirad")
IQ = 2
SPEL = 3


# ---------- Delarna ----------
def adress(l, app):
    """app: 0 Klokr, 1 Fem i rad, IQ provets egen sida."""
    if app == IQ:
        return {"sv": "/sv/gratis-iq-test/", "en": "/free-iq-test/"}[l]
    if app == SPEL:
        return {"sv": "/sv/luffarschack/", "en": "/gomoku/"}[l]
    return ("/sv/" if l == "sv" else "/") + ("femirad/" if app else "")


def lank(l, app):
    """Engelskan ligger i roten och väljs uttryckligen, annars skickas svenska webbläsare till /sv/."""
    return adress(l, app) + ("" if l == "sv" else "?lang=en")


def huvud(l, app, extra=""):
    t = T[l]
    titel, besk = (t["iq_titel"] + " | Klokr", t["iq_besk"]) if app == IQ else (G[l]["titel"], G[l]["besk"]) if app == SPEL else (t["titel"][app], t["besk"][app])
    ton = {IQ: 0, SPEL: 1}.get(app, app)
    skript = '<script src="/assets/parti.js" type="module"></script>' if app == SPEL else '<script type="module" src="/assets/iq/prov.js"></script>'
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
      if (pick === "sv" || (pick !== "en" && lang.indexOf("sv") === 0)) location.replace("''' + adress("sv", app) + '''" + location.hash);
    })();
  </script>'''
    return f'''<!DOCTYPE html>
<!-- Skapad av tools/bygg.py. Ändra där, inte här. -->
<html lang="{l}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{titel}</title>
  <meta name="description" content="{besk}">
  <meta name="theme-color" content="{("#070C26", "#1D110A")[ton]}">
  <link rel="canonical" href="https://klokr.se{adress(l, app)}">
  <link rel="alternate" hreflang="sv" href="https://klokr.se{adress("sv", app)}">
  <link rel="alternate" hreflang="en" href="https://klokr.se{adress("en", app)}">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/icon-192.webp">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://klokr.se{adress(l, app)}">
  <meta property="og:title" content="{titel}">
  <meta property="og:description" content="{besk}">
  <meta property="og:image" content="https://klokr.se/assets/dela-{APPAR[ton]}-{l}.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta property="og:locale" content="{"sv_SE" if l == "sv" else "en_US"}">{omdirigera}
  {"".join(f'<link rel="preload" href="/assets/fonts/{x}.woff2" as="font" type="font/woff2" crossorigin>' for x in ([["SpaceGrotesk"], ["Kaisei-Bran", "Kaisei-Text"]][ton]))}{TRABITAR if ton else ""}{'<link rel="modulepreload" href="/assets/brade.js" fetchpriority="low">' if ton else ""}
  <link rel="stylesheet" href="/assets/klokr.css">
  <link rel="stylesheet" href="/assets/hem.css">
  <script src="/assets/neural.js" defer></script>
  <script src="/assets/hem.js" defer></script>
  {skript}{extra}
</head>
<body data-app="{ton}">
  <a class="hoppa" href="#innehall">{t["hoppa"]}</a>
  <div class="bg" aria-hidden="true"><div class="orb orb-1"></div><div class="orb orb-2"></div><div class="orb orb-3"></div></div>
'''


# Träet under rubriken och knappen hämtas före stilmallen, så att texten aldrig syns utan sin träbit.
TRABITAR = "".join(f'<link rel="preload" href="/assets/tra/{n}.webp" as="image"{m}>' for n, m in (
    ("bord", ""), ("knapp", ""), ("balk", ""), ("stolpe", ""), ("rubrik", ' media="(min-width:900px)"'), ("rubrik-smal", ' media="(max-width:899px)"')))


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
    zoom = "" if not i else f'''
          <div class="zoom" id="zoom"><button type="button" data-z="1.7" aria-label="{t["zoom"][0]}">+</button><button type="button" data-z="0.588" aria-label="{t["zoom"][1]}">−</button><button type="button" class="hela" data-z="0">{t["zoom"][2]}</button></div>'''
    return f'''<div class="ord">
          <div class="skylt"><p class="vilken"><img src="/assets/spel/{APPAR[i]}-ikon.webp" width="44" height="44" alt="">{t["namn"][i]}</p>
          <{tagg} class="rubrik">{t["h"][i]}</{tagg}></div>
          <p class="pitch">{t["p"][i]}</p>
          <div class="handling"><a class="{knapp}" href="{PLAY[APPAR[i]]}">{TRE}{t["play"]}</a>{"" if i else f'<a class="btn btn-ghost" href="#prova">{t["prova"]}</a>'}</div>
          <p class="fine">{t["gratis"][i]}</p>{zoom}
        </div>'''


HJARNA = '''<div class="brain-stage" data-brain>
            <div class="halo"></div><div class="iris"></div><div class="iris2"></div>
            <div class="spark" style="--dx:70px;--dy:-60px"></div>
            <div class="spark" style="--dx:-80px;--dy:-30px;animation-delay:1.2s"></div>
            <div class="spark" style="--dx:40px;--dy:80px;animation-delay:2.4s"></div>
          </div>'''


def scen(l, app):
    """De två världarna. Klokrs natt ligger still och bordet med brädet dras in över den."""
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
          <div class="rivduk"><canvas id="brade" data-text='{text}' role="img" aria-label="{t["bradet"]}"></canvas></div>
          <i class="stolpe" aria-hidden="true"></i>
          <div class="inre">{ord_(l, 1, "h1" if app else "h2")}</div>
          <div class="status" id="status" role="status"><span class="spelare"><i class="sten svart"></i>{s["du"]}</span><b>{s["tur"]}</b><span class="spelare">{s["dator"]}<i class="sten vit"></i></span></div>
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


KANT = '<div class="kant" aria-hidden="true"><i></i><b></b></div>'


def provet(l):
    t = T[l]
    text = json.dumps(dict(t["prov"], play=PLAY["klokr"]), ensure_ascii=False).replace("'", "&#39;")
    return f'''<div class="prov" data-prov data-text='{text}'><p class="p-laddar">{t["laddar"]}</p><noscript>{t["noscript"]}</noscript></div>'''


TEMAN = ("ask", "korsbar", "valnot", "marmor", "filt")   # Femirad/app/src/main/res/drawable-nodpi/look_*_bw.webp i 520 × 453


def braden(l):
    h, p, namn = T[l]["f_braden"]
    f = "".join(f'<figure><figcaption><span>{n}</span></figcaption><img src="/assets/spel/tema-{b}.webp" width="520" height="453" alt="{h}: {n.lower()}" loading="lazy" decoding="async"></figure>' for b, n in zip(TEMAN, namn))
    return f'<div class="wrap braden-ord"><h2>{h}</h2><p>{p}</p></div>\n        <div class="remsa braden" tabindex="0" role="region" aria-label="{h}">{f}</div>'


def innehall(l, app):
    t = T[l]
    k = "".join(f'<figure><figcaption><small>{e}</small>{h}</figcaption>{tele(l, "klokr", b, h)}</figure>' for b, e, h in t["k_bilder"])
    f = "".join(f'<figure><figcaption><span>{h}</span></figcaption>{tele(l, "femirad", b, h)}</figure>' for b, h in t["f_bilder"])
    kt = "".join(f'<section class="glass" style="--c:var(--{c})"><h3>{h}</h3><ul>{"".join(f"<li>{x}</li>" for x in p)}</ul></section>'
                 for c, (h, p) in zip(("numeric", "core", "logic"), t["k_text"]))
    ft = "".join(f'<section><h3>{h}</h3><ul>{"".join(f"<li>{x}</li>" for x in p)}</ul></section>' for h, p in t["f_text"])
    return f'''<div class="om om-natt" data-for="0"{" hidden" if app else ""}>
      {KANT}
      <section class="wrap prova" id="prova"><div class="prova-ord"><h2>{t["iq_h2"]}</h2><p>{t["iq_p"]}</p><a href="{lank(l, IQ)}">{t["iq_lank"]}</a></div>{provet(l)}</section>
      <div class="remsa" tabindex="0" role="region" aria-label="{t["bilder"]}: {t["namn"][0]}">{k}</div>
      <div class="wrap tre">{kt}</div>
      <p class="wrap not">{t["k_not"]}</p>
    </div>
    <div class="om om-papper" data-for="1"{"" if app else " hidden"}>
      {KANT}
      <div class="lager">
        <p class="wrap pitch-under">{t["p"][1]}</p>
        <div class="remsa" tabindex="0" role="region" aria-label="{t["bilder"]}: {t["namn"][1]}">{f}</div>
        {braden(l)}
        <div class="wrap tre fyra">{ft}</div>
        <p class="wrap lankar">{G[l]["lankar"]}</p>
      </div>
    </div>'''


def jurkort(l, i):
    t = T[l]
    spel = APPAR[i]
    rader = "".join(f'<a href="{h}">{ik}<span>{a}<small>{b}</small></span></a>' for h, ik, (a, b) in zip(JUR[spel][l], (SKOLD, DOK, KORG), t["jur_lank"]))
    return (f'<nav class="{("natten", "lappen")[i]} legal" aria-label="{t["jur"]}: {t["namn"][i]}">'
            f'<h3 class="vems"><img src="/assets/spel/{spel}-ikon.webp" width="36" height="36" alt=""><span>{t["namn"][i]}</span></h3>{rader}</nav>')


def iqsidan(l):
    """Provets egen sida, den som ska gå att hitta på "gratis iq-test"."""
    t = T[l]
    a, b, rader = t["iq_tabell"]
    tabell = f"<table><thead><tr><th>{a}</th><th>{b}</th></tr></thead><tbody>" + "".join(f"<tr><td>{x}</td><td>{y}</td></tr>" for x, y in rader) + "</tbody></table>"
    text = "".join(f"<section><h2>{h}</h2>" + "".join(tabell if x == "TABELL" else f"<p>{x}</p>" for x in p) + "</section>" for h, p in t["iq_text"])
    fragor = "".join(f"<details><summary>{q}</summary><p>{x}</p></details>" for q, x in t["iq_fragor"])
    data = {"@context": "https://schema.org", "@type": "WebApplication", "name": t["iq_h1"] + " – Klokr", "url": "https://klokr.se" + adress(l, IQ), "description": t["iq_besk"],
            "applicationCategory": "EducationalApplication", "operatingSystem": "Any", "browserRequirements": "JavaScript", "inLanguage": l, "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "SEK"}, "publisher": {"@type": "Organization", "name": "Klokr", "url": "https://klokr.se/"}}
    return huvud(l, IQ, f'\n  <script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>') + f'''
  {topp(l, IQ)}
  <main id="innehall" class="iqsida">
    <div class="wrap iq-topp"><h1 class="rubrik">{t["iq_h1"]}</h1><p>{t["iq_lead"]}</p></div>
    <div class="wrap iq-prov">{provet(l)}</div>
    <article class="wrap iq-text">{text}
      <section><h2>{t["iq_fragor_h"]}</h2>{fragor}</section>
      <section class="iq-app"><img src="/assets/spel/klokr-ikon.webp" width="64" height="64" alt=""><div><h2>{t["iq_app_h"]}</h2><p>{t["p"][0]}</p><div class="handling"><a class="btn btn-primary" href="{PLAY["klokr"]}">{TRE}{t["play"]}</a><a class="btn btn-ghost" href="{lank(l, 0)}">{t["mer_klokr"]}</a></div></div></section>
    </article>
    <div class="slut">
      <section class="wrap" id="villkor"><h2>{t["jur"]}</h2><div class="par">{jurkort(l, 0)}</div></section>
      <footer class="wrap foot" aria-label="{t["foten"]}"><a href="{lank(l, 1)}">{t["namn"][1]}</a><a href="mailto:support@klokr.se">support@klokr.se</a><small>{t["copy"]}</small></footer>
    </div>
  </main>
</body>
</html>
'''


def spelsidan(l):
    """Spelets egen sida, den som ska gå att hitta på "luffarschack" och "play gomoku". Samma bräde som på startsidan, utan svepet."""
    t, g = T[l], G[l]
    s = t["spel"]
    text = json.dumps(s, ensure_ascii=False).replace("'", "&#39;")
    ul = lambda p: "<ul>" + "".join(f"<li>{x}</li>" for x in p) + "</ul>"
    knep = "".join(f'<section>{diagram(n, f"{h}. {x}")}<h3>{h}</h3><p>{x}</p></section>' for n, h, x in g["knep"])
    fragor = "".join(f"<details><summary>{q}</summary><p>{x}</p></details>" for q, x in g["fragor"])
    bilder = "".join(f'<figure><figcaption><span>{h}</span></figcaption>{tele(l, "femirad", b, h)}</figure>' for b, h in t["f_bilder"][:6])
    data = {"@context": "https://schema.org", "@type": "WebApplication", "name": g["h1"], "url": "https://klokr.se" + adress(l, SPEL), "description": g["besk"],
            "applicationCategory": "GameApplication", "operatingSystem": "Any", "browserRequirements": "JavaScript, WebGL", "inLanguage": l, "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "SEK"}, "publisher": {"@type": "Organization", "name": "Klokr", "url": "https://klokr.se/"}}
    play = PLAY["femirad"] + "&amp;utm_source=klokr&amp;utm_campaign=" + ("luffarschack" if l == "sv" else "gomoku")
    knapp = f'<a class="knapp gron" href="{play}">{TRE}{t["play"]}</a>'
    return huvud(l, SPEL, f'\n  <script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>').replace('<body data-app="1">', '<body data-app="1" class="spelsida">') + f'''
  {topp(l, SPEL).replace('class="brand"', 'class="brand ljus"').replace('<a data-ton href="#villkor"', '<a class="ljus" href="#villkor"').replace('class="lang"', 'class="lang ljus"').replace(" data-ton", "")}
  <main id="innehall">
    <article class="varld papper parti">
      <div class="rivduk"><canvas id="brade" data-text='{text}' role="img" aria-label="{t["bradet"]}"></canvas></div>
      <div class="inre"><div class="ord">
        <div class="skylt"><p class="vilken"><img src="/assets/spel/femirad-ikon.webp" width="44" height="44" alt="">{t["namn"][1]}</p><h1 class="rubrik">{g["h1"]}</h1></div>
        <p class="pitch">{g["pitch"]}</p>
        <div class="handling">{knapp}</div>
        <p class="fine">{t["gratis"][1]}</p>
        <div class="zoom" id="zoom"><button type="button" data-z="1.7" aria-label="{t["zoom"][0]}">+</button><button type="button" data-z="0.588" aria-label="{t["zoom"][1]}">−</button><button type="button" class="hela" data-z="0">{t["zoom"][2]}</button></div>
      </div></div>
      <div class="status" id="status" role="status"><span class="spelare"><i class="sten svart"></i>{s["du"]}</span><b>{s["tur"]}</b><span class="spelare">{s["dator"]}<i class="sten vit"></i></span></div>
    </article>
    <div class="om om-papper">
      {KANT}
      <div class="lager">
        <div class="wrap tre fyra"><section><h2>{g["h_regler"]}</h2>{ul(g["regler"])}</section><section><h2>{g["h_varianter"]}</h2>{ul(g["varianter"])}</section></div>
        <div class="wrap knep-topp"><h2>{g["h_knep"]}</h2><p>{g["ringen"]}</p></div>
        <div class="wrap tre fyra knep">{knep}<section class="fragor"><h2>{g["h_fragor"]}</h2>{fragor}</section></div>
        <div class="wrap knep-topp vidare"><h2>{g["h_app"]}</h2><div class="handling">{knapp}<a href="{lank(l, 1)}">{g["mer"]}</a></div></div>
        <div class="remsa" tabindex="0" role="region" aria-label="{t["bilder"]}: {t["namn"][1]}">{bilder}</div>
      </div>
    </div>
    <div class="slut">
      <section class="wrap" id="villkor"><h2>{t["jur"]}</h2><div class="par">{jurkort(l, 1)}</div></section>
      <footer class="wrap foot" aria-label="{t["foten"]}"><a href="{lank(l, 0)}">{t["namn"][0]}</a><a href="mailto:support@klokr.se">support@klokr.se</a><small>{t["copy"]}</small></footer>
    </div>
  </main>
</body>
</html>
'''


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
    kontroll()
    for l in ("sv", "en"):
        for app in (0, 1, IQ, SPEL):
            fil = ROT / adress(l, app).strip("/") / "index.html"
            fil.parent.mkdir(parents=True, exist_ok=True)
            fil.write_text(iqsidan(l) if app == IQ else spelsidan(l) if app == SPEL else sidan(l, app))
            print(fil.relative_to(ROT))
