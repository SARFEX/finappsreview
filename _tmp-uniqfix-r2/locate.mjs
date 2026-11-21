import fs from "node:fs";
import path from "node:path";
const root = "D:/Projects/finance-apps-directory";
const pairs = JSON.parse(fs.readFileSync(path.join(root, "data-site", "compare-pairs.json"), "utf8"));
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));
const words = (s) => String(s || "").toLowerCase().match(/[a-z0-9']+/g) || [];
const gramsOf = (s) => { const w = words(s); const out = []; for (let i = 0; i + 12 <= w.length; i++) out.push(w.slice(i, i + 12).join(" ")); return out; };

const targets = ["has no free plan core runs 14 99", "four rule zero based method at 14 99"];
const pages = [];
for (const p of pairs) {
  const key = `compare:${[p.aSlug, p.bSlug].sort().join("-vs-")}`;
  const texts = { why: p.why, verdict: p.verdict, keyDifferences: (p.keyDifferences || []).join(" | "), pickAIf: p.pickAIf, pickBIf: p.pickBIf };
  for (const g of gramsOf(Object.values(texts).join(" "))) {
    for (const t of targets) if (g.includes(t) || t.includes(g.slice(0, 8))) { pages.push({ key, gram: g, fields: Object.entries(texts).filter(([, v]) => gramsOf(String(v)).includes(g)).map(([k]) => k) }); }
  }
}
for (const t of tops) {
  const texts = { intro: t.intro, why: t.why, faq: (t.faq || []).map((f) => f.a).join(" | ") };
  for (const g of gramsOf(Object.values(texts).join(" "))) {
    for (const target of targets) if (g.includes(target) || target.includes(g.slice(0, 8))) { pages.push({ key: `top:${t.slug}`, gram: g, fields: Object.entries(texts).filter(([, v]) => gramsOf(String(v)).includes(g)).map(([k]) => k) }); }
  }
}
// group by gram
const byGram = new Map();
for (const pg of pages) { const parts = pg.gram.split(" "); const t = targets.find((x) => pg.gram.includes(x.slice(0, 20))); const k = t || pg.gram; if (!byGram.has(k)) byGram.set(k, []); byGram.get(k).push(pg); }
for (const [g, list] of byGram) {
  console.log("=== gram ~", g);
  for (const pg of list) console.log(" ", pg.key, "fields:", pg.fields.join(","), "| full gram:", pg.gram);
}
