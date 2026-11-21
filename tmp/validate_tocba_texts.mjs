import fs from "node:fs";
import path from "node:path";

const root = "D:/Projects/finance-apps-directory";
const pkg = JSON.parse(fs.readFileSync(path.join(root, "data-site", "compare-texts", "top-open-core-business-accounting.json"), "utf8"));
const pairs = JSON.parse(fs.readFileSync(path.join(root, "data-site", "compare-pairs.json"), "utf8"));
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const bySlug = new Map(apps.map((a) => [a.slug, a]));

const problems = [];
const notes = [];

// --- replicate check-uniqueness.mjs tokenization ---
const words = (s) => String(s || "").toLowerCase().match(/[a-z0-9']+/g) || [];
const gramsOf = (s) => {
  const w = words(s);
  const out = [];
  for (let i = 0; i + 12 <= w.length; i++) out.push(w.slice(i, i + 12).join(" "));
  return out;
};
const starter = (s, n) => words(s).slice(0, n).join(" ");

const mySlugs = new Set(["akaunting", "erpnext", "bigcapital", "turbocash", "metasfresh"]);
const myPairKeys = new Set();
for (const t of pkg.texts) myPairKeys.add([t.a, t.b].sort().join("|"));

// other pages (all existing pairs except my 10 + all tops)
const otherGrams = new Map(); // gram -> pageKey
const addOther = (key, text) => {
  for (const g of gramsOf(text)) if (!otherGrams.has(g)) otherGrams.set(g, key);
};
for (const p of pairs) {
  const k = [p.aSlug, p.bSlug].sort().join("|");
  if (myPairKeys.has(k)) continue;
  addOther(`compare:${[p.aSlug, p.bSlug].sort().join("-vs-")}`, [p.why, p.verdict, ...(p.keyDifferences || []), p.pickAIf, p.pickBIf].join(" "));
}
for (const t of tops) {
  addOther(`top:${t.slug}`, [t.intro, t.why, ...(t.faq || []).map((f) => f.a)].join(" "));
}

// --- length rules from apply-compare-pairs.mjs ---
for (const t of pkg.texts) {
  const k = `${t.a}-vs-${t.b}`;
  if (!bySlug.has(t.a) || !bySlug.has(t.b)) problems.push(`${k}: slug not in apps.json`);
  else if (bySlug.get(t.a).status === "discontinued" || bySlug.get(t.b).status === "discontinued") problems.push(`${k}: discontinued app`);
  if (!t.why || t.why.trim().length < 140) problems.push(`${k}: why < 140 (${(t.why || "").length})`);
  if (!t.verdict || t.verdict.trim().length < 80) problems.push(`${k}: verdict < 80`);
  if (!Array.isArray(t.keyDifferences) || t.keyDifferences.length < 2 || t.keyDifferences.length > 4 ||
      t.keyDifferences.some((x) => !x || String(x).trim().length < 25)) problems.push(`${k}: keyDifferences must be 2-4 x >=25`);
  if (!t.pickAIf || t.pickAIf.trim().length < 30) problems.push(`${k}: pickAIf < 30`);
  if (!t.pickBIf || t.pickBIf.trim().length < 30) problems.push(`${k}: pickBIf < 30`);
  if (t.description !== undefined) {
    const d = String(t.description || "").trim();
    if (d.length < 150 || d.length > 160 || d.includes("…")) problems.push(`${k}: description ${d.length} chars (need 150-160, no ellipsis)`);
  }
}

// --- uniqueness within my package: 12-grams across my pages ---
const myPageGrams = new Map(); // key -> Set of grams
const gramToMyPages = new Map();
for (const t of pkg.texts) {
  const key = [t.a, t.b].sort().join("-vs-");
  const g = new Set(gramsOf([t.why, t.verdict, ...(t.keyDifferences || []), t.pickAIf, t.pickBIf].join(" ")));
  myPageGrams.set(key, g);
  for (const gram of g) {
    if (!gramToMyPages.has(gram)) gramToMyPages.set(gram, []);
    gramToMyPages.get(gram).push(key);
  }
}
for (const [gram, keys] of gramToMyPages) {
  if (keys.length > 1) problems.push(`12-gram shared within package (${[...new Set(keys)].join(", ")}): "${gram}"`);
}
for (const [key, g] of myPageGrams) {
  for (const gram of g) {
    if (otherGrams.has(gram)) problems.push(`12-gram of ${key} matches ${otherGrams.get(gram)}: "${gram}"`);
  }
}

// --- starter rules ---
const catStarters = new Map(); // starter -> [pairKeys]
for (const p of pairs) {
  if (p.category !== "business-accounting") continue;
  const k = [p.aSlug, p.bSlug].sort().join("|");
  if (myPairKeys.has(k)) continue; // mine are replaced
  const s = starter(p.why, 4);
  if (words(s).length < 4) continue;
  if (!catStarters.has(s)) catStarters.set(s, []);
  catStarters.get(s).push([p.aSlug, p.bSlug].sort().join("-vs-"));
}
const myStarters = new Map();
for (const t of pkg.texts) {
  const s = starter(t.why, 4);
  const key = [t.a, t.b].sort().join("-vs-");
  if (myStarters.has(s)) problems.push(`duplicate 4-word why starter in package: "${s}" (${key} and ${myStarters.get(s)})`);
  myStarters.set(s, key);
  if (catStarters.has(s)) problems.push(`why starter "${s}" of ${key} already used by ${catStarters.get(s).join(", ")}`);
}

// --- descriptions distinct, first 4 words distinct ---
const descStarts = new Map();
const descSeen = new Map();
for (const t of pkg.texts) {
  const key = [t.a, t.b].sort().join("-vs-");
  if (descSeen.has(t.description)) problems.push(`duplicate description: ${key} == ${descSeen.get(t.description)}`);
  descSeen.set(t.description, key);
  const s = starter(t.description, 4);
  if (descStarts.has(s)) problems.push(`descriptions share first 4 words: ${key} and ${descStarts.get(s)}`);
  descStarts.set(s, key);
}

// --- fact audit: every numeric value in my texts must appear in the pair's two cards ---
const cardOf = (slug) => {
  const a = bySlug.get(slug);
  return [a.priceDetails || "", a.descriptionShort || "", (a.features || []).join(" "), (a.platforms || []).join(" "), String(a.yearLatestRelease ?? ""), String((a.features || []).length)].join(" ");
};
const nums = (s) => new Set(String(s).match(/\d+(?:[.,]\d+)?/g) || []);
const normNum = (x) => x.replace(/,/g, "");
for (const t of pkg.texts) {
  const allowed = new Set([...nums(cardOf(t.a) + " " + cardOf(t.b))].map(normNum));
  const fields = { why: t.why, verdict: t.verdict, pickAIf: t.pickAIf, pickBIf: t.pickBIf, description: t.description };
  for (const kd of t.keyDifferences || []) fields["keyDifferences"] = (fields["keyDifferences"] || "") + " " + kd;
  for (const [f, txt] of Object.entries(fields)) {
    for (const n of nums(txt)) {
      if (!allowed.has(normNum(n))) problems.push(`${t.a}-vs-${t.b}: figure "${n}" in ${f} not found in cards`);
    }
  }
}

// --- banned wording: the previously flagged seed must be gone (4-gram window) ---
for (const t of pkg.texts) {
  const joined = [t.why, t.verdict, ...(t.keyDifferences || []), t.pickAIf, t.pickBIf].join(" ");
  const w = words(joined);
  for (let i = 0; i + 4 <= w.length; i++) {
    const four = w.slice(i, i + 4).join(" ");
    if (four === "metasfresh charges per user") problems.push(`${t.a}-vs-${t.b}: flagged seed phrase present: "${four}"`);
  }
}

console.log(JSON.stringify({
  texts: pkg.texts.length,
  descLens: pkg.texts.map((t) => `${[t.a, t.b].sort().join("-vs-")}:${t.description.length}`),
  whyLens: pkg.texts.map((t) => t.why.length),
  starters: [...myStarters.entries()].map(([s, k]) => `${k} -> "${s}"`),
  problems: problems.length,
}, null, 1));
for (const p of problems) console.log("PROBLEM: " + p);
if (problems.length) process.exitCode = 1;
