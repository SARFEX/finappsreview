import fs from "node:fs";
import path from "node:path";
const root = "D:/Projects/finance-apps-directory";
const pairs = JSON.parse(fs.readFileSync(path.join(root, "data-site", "compare-pairs.json"), "utf8"));
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));
const words = (s) => String(s || "").toLowerCase().match(/[a-z0-9']+/g) || [];
const gramsOf = (s) => { const w = words(s); const out = []; for (let i = 0; i + 12 <= w.length; i++) out.push(w.slice(i, i + 12).join(" ")); return out; };
const grams = new Map();
const addGrams = (key, text) => { for (const g of gramsOf(text)) { if (!grams.has(g)) grams.set(g, []); grams.get(g).push(key); } };
for (const p of pairs) addGrams(`compare:${[p.aSlug, p.bSlug].sort().join("-vs-")}`, [p.why, p.verdict, ...(p.keyDifferences || []), p.pickAIf, p.pickBIf].join(" "));
for (const t of tops) addGrams(`top:${t.slug}`, [t.intro, t.why, ...(t.faq || []).map((f) => f.a)].join(" "));
const offenders = new Map();
for (const [g, keys] of grams) { const uniq = [...new Set(keys)]; if (uniq.length > 1) for (const k of uniq) { if (!offenders.has(k)) offenders.set(k, new Map()); const m = offenders.get(k); m.set(g, uniq.filter((x) => x !== k)); } }
for (const [k, gm] of offenders) {
  console.log(`OFFENDER ${k} (other pages: ${new Set([...gm.values()].flat()).size})`);
  for (const [g, others] of gm) console.log(`   gram: «${g}»  <->  ${others.join(", ")}`);
}
const starter = (s, n) => words(s).slice(0, n).join(" ");
// intro starters >=3
const ts = new Map();
for (const t of tops) { const s = starter(t.intro, 6); if (words(s).length < 6) continue; if (!ts.has(s)) ts.set(s, []); ts.get(s).push(t.slug); }
for (const [s, list] of ts) if (list.length >= 3) console.log(`INTRO-STARTER «${s}» -> ${list.join(", ")}`);
