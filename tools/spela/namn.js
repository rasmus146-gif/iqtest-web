// Spärrade namn, samma regler som appens NameFilter.kt och isNameClean. Ordlistorna hämtas därifrån av tools/spela.py.
import ord from "./bygge/ord.json";

const LEET = { 0: "o", 1: "i", 3: "e", 4: "a", 5: "s", 7: "t", "@": "a", $: "s" };
const fold = (s) => s.normalize("NFKC").toLowerCase().replace(/[ァ-ヶ]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0x60));
const words = new Set(ord.words);
const bad = new Set(ord.badwords);
const cjk = ord.cjk.map(fold);
const harmless = ord.harmless.map(fold);

function latinBlocked(text) {
  return [text, text.replace(/(.)\1{2,}/g, "$1"), text.replace(/(.)\1{2,}/g, "$1$1")].some((t) => {
    const found = t.match(/[a-zß-öø-ÿ]+/g) || [];
    const joined = found.join("");
    return ord.anywhere.some((w) => joined.includes(w)) || words.has(joined) || found.some((w) => words.has(w));
  });
}

export function blocked(name) {
  const folded = fold(name);
  let letters = folded.replace(/[^\p{L}]/gu, "");
  for (const w of harmless) letters = letters.replaceAll(w, " ");
  return cjk.some((w) => letters.includes(w)) || latinBlocked([...folded].map((c) => LEET[c] ?? c).join("")) || latinBlocked(folded.replace(/\p{Nd}/gu, ""));
}

export function isClean(name) {
  const lower = name.toLowerCase();
  return ![...lower.split(/[^\p{L}\p{Nd}]+/u), lower.replace(/[^\p{L}\p{Nd}]/gu, "")].some((w) => bad.has(w)) && !blocked(name);
}
