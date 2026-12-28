"""Renderar sidans träbitar på kotte (låg prioritet) och lägger dem i assets/tra som WebP.
   python3 tools/tra/gor_webb.py [namn …] [--bara-hamta]     Mallen: webb_delar.py ovanpå appens Femirad/tools/tra/delar.py (som redan ska ligga på kotte)."""
import os, subprocess, sys
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); UT = os.path.join(H, "../../assets/tra"); RA = os.path.join(H, "ut"); R = "femirad-mockup"
os.makedirs(UT, exist_ok=True); os.makedirs(RA, exist_ok=True)
def tona(im, m, sida=True):
    """Skuggan tonas ut mot bildens kant, annars syns en rektangel (samma som i Femirads gor_delar.py)."""
    a = np.array(im.convert("RGBA")).astype(float); h, b = a.shape[:2]
    k = lambda n: np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / m, 0, 1)
    t = np.minimum(k(h)[:, None], k(b)[None, :] if sida else 1.); t = t * t * (3 - 2 * t); hel = a[..., 3] > 250
    a[..., 3] = np.where(hel, a[..., 3], a[..., 3] * t); return Image.fromarray(a.round().astype("uint8"), "RGBA")
def webp(n):
    im = tona(Image.open(os.path.join(RA, n + ".png")), 28); p = os.path.join(UT, n.replace("webb_", "").replace("_", "-") + ".webp")
    if n == "webb_balk": im = im.crop((60, 0, 32 + 3400 - 30, im.height))      # bara mitten: balken går från kant till kant
    if n == "webb_stolpe": im = im.crop((32 - 4, 60, im.width, 32 + 2000 - 30))
    im.save(p, quality=80, method=6, alpha_quality=80); print(n, im.size, os.path.getsize(p) // 1024, "kB", flush=True)
namn = [a for a in sys.argv[1:] if a[0] != "-"]
if "--bara-hamta" in sys.argv: [webp(n) for n in namn]; sys.exit()
subprocess.run(["scp", "-q", os.path.join(H, "webb_delar.py"), f"kotte:{R}/"], check=True)
p = subprocess.Popen(["ssh", "kotte", f'cd {R} && start "" /b /wait /low "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --factory-startup --python webb_delar.py -- {" ".join(namn)}'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
for x in p.stdout:
    if x.startswith("KLAR"): n = x.split()[1]; subprocess.run(["scp", "-q", f"kotte:{R}/delar/{n}.png", RA + "/"], check=True); webp(n)
    elif "Error" in x or 'File "' in x: print(x.strip(), flush=True)
