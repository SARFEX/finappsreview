#!/usr/bin/env node
// Read-only validator for data-site/tops-content/top-best-multiuser-finance-apps.json
// Replicates tools/apply-tops-content.mjs rules + tools/check-uniqueness.mjs simulation
// against existing tops.json / compare-pairs.json. Writes nothing except console output.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const pkg = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops-content", "top-best-multiuser-finance-apps.json"), "utf8"));
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));
const pairs = JSON.parse(fs.readFileSync(path.join(root, "data-site", "compare-pairs.json"), "utf8"));
const catsSrc = fs.readFileSync(path.join(root, "site", "src", "data", "categories.ts"), "utf8");

const problems = [];
const notes = [];
const bySlug = new Map(apps.map((a) => [a.slug, a]));

// --- apply-tops-content rules ---
if (!tops.some((t) => t.slug === pkg.slug)) notes.push("slug 'top-best-multiuser-finance-apps' отсутствует в data-site/tops.json (gates применят проблему 'slug не найден' — каркас топа должен добавить владелец пайплайна; вне зоны этого ask)");
if (!Array.isArray(pkg.order) || pkg.order.length < 5 || pkg.order.length > 25) problems.push(`order length ${pkg.order?.length}`);
if (new Set(pkg.order).size !== pkg.order.length) problems.push("order duplicates");
for (const s of pkg.order) {
  const a = bySlug.get(s);
  if (!a) problems.push(`order slug not in DB: ${s}`);
  else if (a.status === "discontinued") problems.push(`order discontinued: ${s}`);
}
if (pkg.top3?.length !== 3) problems.push("top3 != 3");
pkg.top3?.forEach((t3, i) => {
  if (pkg.order[i] !== t3.slug) problems.push(`top3[${i}]=${t3.slug} != order[${i}]=${pkg.order[i]}`);
  if (!t3.whyHere || t3.whyHere.trim().length < 40) problems.push(`whyHere <40: ${t3.slug}`);
  if (!Array.isArray(t3.strengths) || t3.strengths.length < 2) problems.push(`strengths <2: ${t3.slug}`);
  if (!t3.lacked || t3.lacked.trim().length < 15) problems.push(`lacked <15: ${t3.slug}`);
  if (!bySlug.has(t3.slug)) problems.push(`top3 slug not in DB: ${t3.slug}`);
});
if (!pkg.title || pkg.title.length < 10 || pkg.title.length > 70) problems.push(`title length ${pkg.title?.length}`);
if (!pkg.description || pkg.description.length < 70 || pkg.description.length > 170) problems.push(`description length ${pkg.description?.length}`);
if (!pkg.intro || pkg.intro.trim().length < 120) problems.push("intro <120");
if (pkg.faq !== undefined) {
  if (!Array.isArray(pkg.faq) || pkg.faq.length < 3 || pkg.faq.length > 6) problems.push(`faq count ${pkg.faq?.length}`);
  else for (const it of pkg.faq) {
    if (!it.q || it.q.length < 15) problems.push(`faq q <15: ${it.q}`);
    if (!it.a || it.a.length < 40) problems.push(`faq a <40: ${it.q}`);
  }
}
const labelsBlock = catsSrc.match(/FEATURE_LABELS[^=]*=\s*\{([\s\S]*?)\n\}/);
const validFeatures = new Set([...(labelsBlock ? labelsBlock[1].matchAll(/([a-zA-Z]+)\s*:/g) : [])].map((m) => m[1]));
for (const f of pkg.criteriaFeatures ?? []) if (!validFeatures.has(f)) problems.push(`unknown feature key: ${f}`);
const ob = bySlug.get("onbalance");
const fitFeatures = (pkg.criteriaFeatures ?? []).every((x) => Array.isArray(ob?.features) && ob.features.includes(x));
if (ob && ob.status !== "discontinued" && !pkg.order.includes("onbalance") && fitFeatures) problems.push("onbalance fits criteria but absent from order");
for (const df of ["lastUpdated", "datePublished"]) if (pkg[df] !== undefined && !/^\d{4}-\d{2}-\d{2}$/.test(pkg[df])) problems.push(`${df} format`);

// --- correction applied: dead URL must be absent, corrected one present in sources ---
const raw = JSON.stringify(pkg);
if (raw.includes("useorigin.com/pricing")) problems.push("dead URL useorigin.com/pricing still present in package");
const corrected = "https://support.useorigin.com/hc/en-us/articles/27538341764621-How-will-I-be-billed-for-the-annual-plan";
if (!(pkg.sources ?? []).includes(corrected)) problems.push("corrected Origin billing-article URL missing from sources");

// --- uniqueness simulation (check-uniqueness.mjs logic) ---
const words = (s) => String(s || "").toLowerCase().match(/[a-z0-9']+/g) || [];
const gramsOf = (s) => { const w = words(s); const out = []; for (let i = 0; i + 12 <= w.length; i++) out.push(w.slice(i, i + 12).join(" ")); return out; };
const starter = (s, n) => words(s).slice(0, n).join(" ");
const grams = new Map();
const addGrams = (key, text) => { for (const g of gramsOf(text)) { if (!grams.has(g)) grams.set(g, []); grams.get(g).push(key); } };
for (const p of pairs) addGrams(`compare:${[p.aSlug, p.bSlug].sort().join("-vs-")}`, [p.why, p.verdict, ...(p.keyDifferences || []), p.pickAIf, p.pickBIf].join(" "));
for (const t of tops) addGrams(`top:${t.slug}`, [t.intro, t.why, ...(t.faq || []).map((f) => f.a)].join(" "));
const myKey = "top:NEW-multiuser";
addGrams(myKey, [pkg.intro, pkg.why, ...pkg.faq.map((f) => f.a)].join(" "));
const coll = new Map();
for (const [g, keys] of grams) {
  const uniq = [...new Set(keys)];
  if (uniq.includes(myKey) && uniq.length > 1) coll.set(g, uniq.filter((k) => k !== myKey));
}
for (const [g, others] of coll) problems.push(`12-gram collision with ${others.join(",")}: "${g.split(" ").slice(0, 8).join(" ")}…"`);
const myStarter = starter(pkg.intro, 6);
const sameStarter = tops.filter((t) => starter(t.intro, 6) === myStarter).map((t) => t.slug);
if (sameStarter.length >= 2) problems.push(`intro 6-word starter equals ${sameStarter.length} existing tops: ${sameStarter.join(",")}`);
else notes.push(`intro starter «${myStarter}» — совпадений с существующими топами: ${sameStarter.length}`);

// --- counts for the record ---
console.log(JSON.stringify({
  title: pkg.title.length,
  description: pkg.description.length,
  intro: pkg.intro.trim().length,
  why: pkg.why.length,
  whyHere: pkg.top3.map((t) => t.whyHere.length),
  faq: pkg.faq.length,
  order: pkg.order.length,
  criteriaFeatures: pkg.criteriaFeatures,
}, null, 1));
console.log("NOTES:", notes.length ? notes : ["none"]);
if (problems.length) { console.log("PROBLEMS:"); for (const p of problems) console.log(" - " + p); process.exitCode = 1; }
else console.log("ALL PACKAGE-LEVEL CHECKS PASSED (apply rules + uniqueness sim + correction applied)");
