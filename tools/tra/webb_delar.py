"""Körs i Blender på kotte via gor_webb.py: sidans egna träbitar i samma scen, trä och ljus som appens (Femirad/tools/tra/delar.py)."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); VILL = sys.argv[sys.argv.index("--") + 1:]
exec(compile(open(os.path.join(H, "delar.py"), encoding="utf-8").read().rsplit("\nfor n in arg", 1)[0], "delar.py", "exec"))
DPR = 2
LANGT = [(x * 3, y * 3, z * 3, s * 3, e * 9, c, k) for x, y, z, s, e, c, k in MENY]   # långa bitar: ljuset längre bort, annars slocknar ändarna
def bit(namn, b, h, t, f, tr="ljust", d=D_, l=MENY):
    px = scen(b + V + HG, h + O + N, d=d); C.scene.camera.data.clip_end = 900; golv(-t); ljus(l); a, c = px(V, O, 0), px(V + b, O + h, 0)
    lada(a.x, c.x, c.y, a.y, -t + .01, 0, tra(tr, None, f), .07); spara(namn)
ALLA = dict(
    webb_rubrik=lambda: bit("webb_rubrik", 540, 250, 1.0, (.38, .47)), webb_rubrik_smal=lambda: bit("webb_rubrik_smal", 350, 150, .95, (.57, .12)),
    webb_knapp=lambda: bit("webb_knapp", 290, 56, .85, (.21, .33)), webb_skylt=lambda: bit("webb_skylt", 250, 62, .7, (.83, .44)), webb_skylt2=lambda: bit("webb_skylt2", 250, 62, .7, (.31, .90)),
    webb_status=lambda: bit("webb_status", 380, 48, .6, (.05, .71)),
    webb_balk=lambda: bit("webb_balk", 1700, 34, 1.0, (.1, .2), "brade", 420., LANGT), webb_stolpe=lambda: bit("webb_stolpe", 26, 1000, .9, (.44, .61), "brade", 420., LANGT))
for n in VILL or ALLA: ALLA[n]()
