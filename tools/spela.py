#!/usr/bin/env python3
"""Bygger /spela/ och /play/: inbjudan till Fem i rad och partiet i webbläsaren (källan i tools/spela).

  tools/spela.py          bygger sidorna och assets/spela. Kräver tools/spela/konfig.json (webbappen i Firebaseprojektet)
  tools/spela.py --femu   provbunt mot den lokala servern (Femirad/tools/femu.sh), läggs i --ut och aldrig här

Reglerna, texterna och spärrlistan hämtas ur appens repo, så att webben och appen alltid säger samma sak.
"""
import argparse, hashlib, html, json, re, shutil, subprocess
from pathlib import Path
from PIL import Image

ROT = Path(__file__).resolve().parent.parent
KALLA = ROT / "tools/spela"
LANG = {"en": "values", "sv": "values-sv-rSE", "ko": "values-ko", "ja": "values-ja", "zh-TW": "values-zh-rTW"}
LANDNING = ["app_name", "loading", "toast_no_connection", "settings_terms", "settings_privacy_policy"]

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--app", type=Path, default=Path("/DATA/AppData/Femirad"))
p.add_argument("--femu", action="store_true")
p.add_argument("--ut", type=Path)
p.add_argument("--esbuild", default=str(Path.home() / "opt/webbygg/node_modules/.bin/esbuild"))
a = p.parse_args()
if a.femu and not a.ut:
    p.error("--femu kräver --ut (provbunten får inte hamna på webben)")
ut = a.ut or ROT
mal = ut / "assets/spela"
mal.mkdir(parents=True, exist_ok=True)
res = a.app / "app/src/main/res"


# --- Texterna ---
def appens(mapp):
    ur = {}
    for n, v in re.findall(r'<string name="(\w+)"[^>]*>(.*?)</string>', (res / mapp / "strings.xml").read_text(), re.S):
        v = html.unescape(v).strip()
        if len(v) > 1 and v[0] == v[-1] == '"':
            v = v[1:-1]
        ur[n] = re.sub(r"\\(u[0-9a-fA-F]{4}|.)", lambda m: {"n": "\n"}.get(m[1]) or (chr(int(m[1][1:], 16)) if len(m[1]) == 5 else m[1]), v)
    return ur


kod = (KALLA / "spela.js").read_text()
egna = json.loads((KALLA / "texter.json").read_text())
engelska = appens("values")
# Alla nycklar som står som text i koden, och de som sätts ihop (rank_name_, opening_).
nycklar = sorted({k for k in re.findall(r'"(\w+)"', kod) if k in engelska} | {k for k in engelska if re.fullmatch(r"rank_name_\d|opening_[a-z]+", k)} | set(LANDNING))
saknas = {k for k in re.findall(r'\bt\("(\w+)"', kod) if k not in engelska and k not in egna["en"]}
assert not saknas, f"okända texter: {saknas}"
texter = {}
for l, mapp in LANG.items():
    app = appens(mapp)
    assert set(egna[l]) == set(egna["en"]), f"{l}: {set(egna[l]) ^ set(egna['en'])}"
    texter[l] = {**{k: app[k] for k in nycklar}, **egna[l]}
    (mal / f"{l}.json").write_text(json.dumps(texter[l], ensure_ascii=False, separators=(",", ":")))

# --- Spärrlistan ---
kt = re.sub(r" *//.*", "", (a.app / "app/src/main/java/com/klokr/femirad/NameFilter.kt").read_text())
lista = lambda namn: re.findall(r'"([^"]+)"', re.search(rf"val {namn} = (?:listOf|setOf)\((.*?)\)\n", kt, re.S)[1])
bygge = KALLA / "bygge"
bygge.mkdir(exist_ok=True)
(bygge / "ord.json").write_text(json.dumps({"anywhere": lista("ANYWHERE"), "words": lista("WORDS"), "cjk": lista("CJK"), "harmless": lista("HARMLESS"),
    "badwords": [o.strip().lower() for o in (res / "raw/badwords.txt").read_text().splitlines() if o.strip()]}, ensure_ascii=False))

# --- Bilder och ljud ---
tra = res / "drawable-nodpi"


def bild(namn, fil, bredd, ruta=None):
    b = Image.open(fil)
    b = b.crop(ruta) if ruta else b
    b.resize((bredd, round(b.height * bredd / b.width)), Image.LANCZOS).save(mal / f"{namn}.webp", quality=84, method=6)


bild("topp", tra / "tra_start.webp", 960, (0, 555, 1300, 1367))
for farg in ("svart", "vit"):
    bild(farg, tra / f"tra_sten_{farg}.webp", 264)
    bild(f"{farg}-ring", tra / f"tra_sten_{farg}_ring.webp", 264)
for n in (1, 2, 3):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", res / f"raw/sten{n}.ogg", "-ac", "1", "-b:a", "64k", "-map_metadata", "-1", mal / f"sten{n}.mp3"], check=True)
shutil.copy(KALLA / "spela.css", mal / "spela.css")

# --- Koden ---
konfig = KALLA / "konfig.json"
if a.femu:
    k = {"apiKey": "prov", "projectId": "femirad-b3967", "databaseURL": "https://femirad-b3967-default-rtdb.europe-west1.firebasedatabase.app", "appId": "prov"}
elif konfig.exists():
    k = json.loads(konfig.read_text())
else:
    raise SystemExit("tools/spela/konfig.json saknas: registrera webbappen i Firebaseprojektet först")
subprocess.run([a.esbuild, str(KALLA / "spela.js"), "--bundle", "--minify", "--format=esm", "--target=es2022,safari16", "--legal-comments=none", "--log-level=warning",
    f"--alias:regler={a.app}/functions/rules.js", f"--alias:renju={a.app}/functions/renju.js", f"--define:KONFIG={json.dumps(k)}", f"--define:FEMU={'true' if a.femu else 'false'}",
    f"--outfile={mal / 'spela.js'}"], check=True, env={"NODE_PATH": str(Path.home() / "opt/webbygg/node_modules"), "PATH": "/usr/bin:/bin:/usr/local/bin"})
assert a.femu or b"19099" not in (mal / "spela.js").read_bytes(), "provservern får inte följa med"

# --- Sidorna ---
adress = lambda f: f"/assets/spela/{f}?v=" + hashlib.sha256((mal / f).read_bytes()).hexdigest()[:8]
filer = {f: adress(f) for f in ["spela.js", "topp.webp", "svart.webp", "vit.webp", "svart-ring.webp", "vit-ring.webp", "sten1.mp3", "sten2.mp3", "sten3.mp3"] + [f"{l}.json" for l in LANG]}
filer |= {"ask.webp": "/assets/tra/ask.webp", "bord.webp": "/assets/tra/bord.webp"}
kort = {l: {k: v for k, v in t.items() if k in LANDNING or k.startswith("w_")} for l, t in texter.items()}
js = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
mall = (KALLA / "sida.html").read_text()
for l, mapp in (("sv", "spela"), ("en", "play")):
    falt = {**{k: html.escape(v) for k, v in kort[l].items()}, "lang": l, "bild": l, "spela.css": adress("spela.css"), "texter": js(kort), "filer": js(filer)}
    (ut / mapp).mkdir(exist_ok=True)
    (ut / mapp / "index.html").write_text(re.sub(r"@([\w.]+)@", lambda m: falt[m[1]], mall))
print("klart:", ", ".join(f"{f.name} {f.stat().st_size // 1024} kB" for f in sorted(mal.iterdir())))
