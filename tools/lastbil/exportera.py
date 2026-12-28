#!/usr/bin/env python3
"""Hämtar provfrågorna till klokr.se/lastbil ur appens repo till tools/lastbil/fragor.json.

    python3 tools/lastbil/exportera.py [APPENS MAPP]     förval: ../Lastbilsprovet bredvid webbens mapp
    python3 tools/bygg_lastbil.py

En fråga kommer med bara om den är märkt "gratis", har klassen regel eller rakna och har utslaget godkand
av både blind lösare och felsökare för den text frågan har nu (samma avtryck). Har Rasmus sagt något annat
än ja om den texten, eller döljer lastbil/rattelser.json den, hoppas den över.
Ger felkod 2 om det blir färre än 15 frågor. Filen skrivs ändå.
"""
import json
import sys
from pathlib import Path

ANTAL = 15
ROT = Path(__file__).resolve().parent.parent.parent
UT = Path(__file__).resolve().parent / "fragor.json"


def main(a):
    app = Path(a[0]).resolve() if a else ROT.parent / "Lastbilsprovet"
    sys.path.insert(0, str(app / "verktyg"))
    sys.dont_write_bytecode = True
    import kontroll
    import lasbar

    _, stycken, fragor, utslag, fel, _ = kontroll.kontrollera(app)
    if fel:
        print("\n".join(fel))
        return 1
    omraden = {x["id"]: x["namn"] for x in json.loads((app / "omraden.json").read_text())["omraden"]}
    rattelser = json.loads((ROT / "lastbil/rattelser.json").read_text())
    dolda = set(rattelser.get("dolj", []))
    bytta = {f["id"] for f in rattelser.get("fragor", [])}

    def duger(f):
        if not f.get("gratis") or f["klass"] not in ("regel", "rakna") or f["id"] in dolda | bytta:
            return False
        av = kontroll.avtryck(f)
        for g in ("blind", "felsokare"):
            u = utslag[g].get(f["id"], {})
            if u.get("utslag") != "godkand" or u.get("avtryck") != av:
                return False
        r = utslag["rasmus"].get(f["id"], {})
        return not (r.get("avtryck") == av and r.get("utslag") != "ja")

    # Ett område i taget, så att urvalet blir blandat. Samma indata ger samma urval.
    per = {}
    for f in sorted(filter(duger, fragor), key=lambda f: f["id"]):
        per.setdefault(f.get("omrade") or f.get("omradeYkb"), []).append(f)
    valda = []
    while len(valda) < ANTAL and any(per.values()):
        for omr in omraden:
            if per.get(omr) and len(valda) < ANTAL:
                valda.append(per[omr].pop(0))

    ut = []
    for f in valda:
        s = stycken[f["kalla"]["stycke"]]
        bild = app / f"bilder/{f['id']}.svg"
        ut.append({
            "id": f["id"], "omrade": omraden.get(f.get("omrade"), ""), "prov": f["prov"],
            "fraga": f["fraga"], "svar": f["svar"], "forklaring": f["forklaring"], "regel": f.get("regel"),
            "bild": bild.read_text() if bild.exists() else None,
            "kalla": {"titel": s["titel"], "hanvisning": f["kalla"].get("hanvisning") or s["hanvisning"],
                      "url": lasbar.original(s["url"], f["kalla"]["citat"]), "citat": f["kalla"]["citat"],
                      "stycke": lasbar.markera(s["text"], f["kalla"]["citat"])},
        })
    UT.write_text(json.dumps(ut, ensure_ascii=False, indent=1) + "\n")
    print(f"{len(ut)} av {ANTAL} frågor till {UT.relative_to(ROT)}")
    return 0 if len(ut) == ANTAL else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
