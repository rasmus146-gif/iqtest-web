/* Skisser på övergången under svepet. Visas bara med ?skiss i adressen, tas bort när en är vald. */
const NAMN = { a: "A Riven", b: "B Toning", c: "C Block och horisont", d: "D Våg" }, p = document.createElement("div");
p.style.cssText = "position:fixed;z-index:30;left:50%;top:66px;transform:translateX(-50%);display:flex;gap:4px;padding:5px;border-radius:12px;background:#000c;font:600 13px/1 system-ui;white-space:nowrap";
for (const [k, n] of Object.entries(NAMN)) { const b = document.createElement("button"); b.textContent = innerWidth < 600 ? n[0] : n; b.title = n; b.style.cssText = "min-width:44px;min-height:40px;padding:0 12px;border:0;border-radius:8px;color:#fff;background:#fff2;font:inherit;cursor:pointer"; b.onclick = () => valj(k); b.dataset.k = k; p.append(b); }
function valj(k) { document.body.dataset.kant = k; for (const b of p.children) b.style.background = b.dataset.k === k ? "#2f8f5f" : "#fff2"; }
document.body.append(p); valj(new URLSearchParams(location.search).get("skiss") || document.body.dataset.kant);
