"""Texterna och diagrammen till spelsidorna /sv/luffarschack/ och /gomoku/. Används av bygg.py.

Diagram: (svarta, vita, rätt drag) på en bit av brädet, 9 × 7 punkter. Svart är i tur. `python3 tools/guide.py` kontrollerar dem.
"""
FORBUND = "https://renju.se/"
DIAGRAM = {
    "stoppa4": ([(1, 3), (3, 2), (4, 4), (5, 2)], [(2, 3), (3, 3), (4, 3), (5, 3)], [(6, 3)]),
    "stoppa3": ([(4, 2), (5, 4), (3, 5)], [(3, 3), (4, 3), (5, 3)], [(2, 3), (6, 3)]),
    "lucka": ([(3, 3), (4, 4), (5, 3), (6, 4)], [(2, 5), (3, 4), (5, 2), (6, 1)], [(4, 3)]),
    "tvahot": ([(2, 3), (3, 3), (4, 4), (4, 5)], [(3, 4), (5, 4), (3, 2), (5, 2)], [(4, 3)]),
    "fyratrea": ([(1, 3), (2, 3), (3, 3), (4, 4), (4, 5)], [(0, 3), (2, 2), (3, 5), (5, 5), (1, 4)], [(4, 3)]),
}

G = {
 "sv": dict(
  titel="Luffarschack online – spela fem i rad gratis", besk="Spela luffarschack gratis mot datorn, direkt i webbläsaren. Här finns också reglerna och fem knep som vinner partier.",
  h1="Spela luffarschack", pitch="Du har svart och fyra i rad. Hitta vinsten, så börjar ett nytt parti. Datorn här är enkel, i appen finns tio nivåer.",
  h_regler="Så spelar man", regler=["Två spelare turas om att lägga en sten, eller att rita kryss och ring på rutat papper.",
    "Den som först får fem i rad vinner: vågrätt, lodrätt eller snett.", "Stenar som ligger på brädet flyttas aldrig.",
    "På papper är planen så stor som arket. Ett vanligt bräde har 15×15 eller 19×19 punkter."],
  h_varianter="Samma spel, flera regler", varianter=["Fritt luffarschack: fem eller fler i rad vinner.",
    "Gomoku i turneringar: bara exakt fem vinner, och öppningen Swap2 gör starten rättvis.",
    "Renju: den som börjar får inte göra två öppna treor, två fyror eller fler än fem i rad.",
    "Den som börjar har en fördel. Därför har turneringar särskilda öppningsregler."],
  h_knep="Fem knep som vinner partier", ringen="Ringen visar draget. Du har svart.",
  knep=[("stoppa4", "Stoppa fyran direkt", "Vit har fyra i rad och vinner i nästa drag. Lägg i den öppna änden. Har du själv fyra i rad vinner du i stället."),
        ("stoppa3", "Stoppa trean i tid", "Tre i rad med fria ändar blir fyra med två vägar till vinst, och du kan bara stoppa en. Stoppa den redan nu, i någon av ändarna."),
        ("lucka", "Leta efter luckor", "Två och två med en lucka är lika farligt som fyra i rad. På diagonalerna missar man dem lättast."),
        ("tvahot", "Gör två hot på en gång", "Ett drag som gör två treor med fria ändar räcker nästan alltid. Motståndaren hinner bara stoppa den ena."),
        ("fyratrea", "Fyra och trea ihop", "Motståndaren måste stoppa fyran. Då gör du trean till fyra med två fria ändar, och den går inte att stoppa.")],
  h_fragor="Vanliga frågor",
  fragor=[("Är luffarschack samma sak som fem i rad?", "Ja. Luffarschack och fem i rad är två namn på samma spel. Internationellt heter det gomoku."),
          ("Kostar det något att spela här?", "Nej. Partiet på sidan är gratis och kräver ingen inloggning. Appen är också gratis, med annonser mellan partierna."),
          ("Kan jag spela mot en kompis?", "Ja, i appen. Ni kan spela på samma telefon, eller så skickar du en länk. Kompisen behöver inte ha appen, utan kan spela i webbläsaren. På den här sidan spelar du mot datorn."),
          ("Varför förlorar jag mot datorn?", "Oftast för att en trea med fria ändar inte stoppades i tid. Titta efter motståndarens treor före varje drag."),
          ("Finns det tävlingar i Sverige?", f'Ja. <a href="{FORBUND}">Svenska Renjuförbundet</a> ordnar bland annat SM i gomoku och renju.')],
  h_app="Fortsätt i appen", mer="Mer om Fem i rad",
  lankar=f'Ny på spelet? <a href="/sv/luffarschack/">Regler och fem knep</a>. Vill du spela vid ett riktigt bräde finns <a href="{FORBUND}">Svenska Renjuförbundet</a>.'),
 "en": dict(
  titel="Play Gomoku online – free five in a row", besk="Play Gomoku free against the computer, right in your browser. With the rules and five tricks that win games.",
  h1="Play Gomoku", pitch="You are Black with four in a row. Find the win and a new game starts. This computer is simple. The app has ten levels.",
  h_regler="How to play", regler=["Two players take turns placing one stone, or drawing X’s and O’s on graph paper.",
    "The first to get five in a row wins: across, down or diagonally.", "Stones never move once they are on the board.",
    "A normal board has 15×15 or 19×19 points. On paper you can use the whole sheet."],
  h_varianter="One game, several rules", varianter=["Freestyle: five or more in a row wins.",
    "Tournament Gomoku: only exactly five wins, and the Swap2 opening makes the start fair.",
    "Renju: Black, who starts, can’t make two open threes, two fours, or more than five in a row.",
    "Whoever starts has an advantage. That is why tournaments use special opening rules."],
  h_knep="Five tricks that win games", ringen="The ring shows the move. You are Black.",
  knep=[("stoppa4", "Block a four at once", "White has four in a row and wins next move. Play at the open end. If you have a four of your own, win instead."),
        ("stoppa3", "Block a three in time", "Three in a row with open ends becomes a four with two ways to win, and you can only block one. Block it now, at either end."),
        ("lucka", "Look for gaps", "Two and two with a gap is as dangerous as four in a row. Diagonals are where they are easiest to miss."),
        ("tvahot", "Make two threats at once", "One move that makes two open threes is almost always enough. Your opponent only has time to block one."),
        ("fyratrea", "A four and a three together", "Your opponent has to block the four. Then you turn the three into a four with two open ends, and that can’t be stopped.")],
  h_fragor="Questions and answers",
  fragor=[("Is Gomoku the same as Five in a Row?", "Yes. Gomoku is the Japanese name for Five in a Row."),
          ("Does it cost anything to play here?", "No. The game on this page is free, with no sign-up. The app is free too, with ads between games."),
          ("Can I play with a friend?", "Yes, in the app. Play on one phone, or send a link. Your friend doesn’t need the app and can play in the browser. On this page you play the computer."),
          ("Why do I keep losing to the computer?", "Usually because a three with open ends wasn’t blocked in time. Check for your opponent’s threes before every move."),
          ("What is the difference between Gomoku and Renju?", "Renju limits Black, who starts: no double three, no double four and no more than five in a row. White has no such limits.")],
  h_app="Keep playing in the app", mer="More about Five in a Row",
  lankar='New to the game? <a href="/gomoku/?lang=en">Rules and five tricks</a>.'),
}


def diagram(namn, alt):
    """Brädbit i det riktiga träet med de riktiga stenbilderna."""
    s, v, d = DIAGRAM[namn]
    r = 40
    lin = "".join(f'<path d="M0 {20 + y * r}H360"/>' for y in range(7)) + "".join(f'<path d="M{20 + x * r} 0V280"/>' for x in range(9))
    sten = "".join(f'<image href="/assets/tra/sten-{f}.webp" x="{x * r - 2}" y="{y * r}" width="44" height="40"/>' for f, l in (("svart", s), ("vit", v)) for x, y in l)
    ring = "".join(f'<circle cx="{20 + x * r}" cy="{20 + y * r}" r="12"/>' for x, y in d)
    return f'<svg class="bit" viewBox="0 0 360 280" role="img" aria-label="{alt}"><g class="linje">{lin}</g>{sten}<g class="ring">{ring}</g></svg>'


def kontroll():
    """Diagrammen ska visa det texten säger."""
    R = [(1, 0), (0, 1), (1, 1), (1, -1)]
    inne = lambda p: 0 <= p[0] < 9 and 0 <= p[1] < 7
    def vinster(egna, andra):   # tomma punkter som ger fem i rad
        ut = set()
        for x in range(9):
            for y in range(7):
                if (x, y) in egna | andra: continue
                for a, b in R:
                    n = 1
                    for t in (1, -1):
                        i = 1
                        while (x + a * i * t, y + b * i * t) in egna: n += 1; i += 1
                    if n >= 5: ut.add((x, y))
        return ut
    def oppna(egna, andra):     # riktningar där ett drag till ger en fyra med två vinstpunkter (brädet fortsätter utanför biten)
        ut = set()
        for x in range(-2, 11):
            for y in range(-2, 9):
                if (x, y) in egna | andra: continue
                for i, (a, b) in enumerate(R):
                    e = egna | {(x, y)}; l = [(x, y)]
                    for t in (1, -1):
                        k = 1
                        while (x + a * k * t, y + b * k * t) in e: l.append((x + a * k * t, y + b * k * t)); k += 1
                    l.sort()
                    if len(l) == 4 and all(q not in andra and q not in e for q in ((l[0][0] - a, l[0][1] - b), (l[-1][0] + a, l[-1][1] + b))): ut.add(i)
        return ut
    for n, (s, v, d) in DIAGRAM.items():
        S, V = set(s), set(v)
        assert len(S) == len(s) and len(V) == len(v) and not S & V and all(map(inne, S | V)) and not set(d) & (S | V), n
        assert len(S) == len(V), f"{n}: svart är inte i tur"
        assert n.startswith("stoppa") or n == "lucka" or not vinster(V, S), f"{n}: vit vinner först"
        assert not vinster(S, V), f"{n}: svart kan vinna direkt"
        if n in ("stoppa4", "lucka"): assert vinster(V, S) == set(d), (n, vinster(V, S))
        if n == "stoppa3":
            assert oppna(V, S) and all(not oppna(V, S | {q}) for q in d), n
        if n == "tvahot": assert len(oppna(S | set(d), V)) >= 2 and not oppna(V, S), n
        if n == "fyratrea": assert vinster(S | set(d), V) and oppna(S | set(d), V) - {0} and not oppna(V, S), n
        print("ok", n)


if __name__ == "__main__":
    kontroll()
