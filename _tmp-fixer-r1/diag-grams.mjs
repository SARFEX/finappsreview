#!/usr/bin/env node
// Диагностика: какие именно 12-граммы разделяют новые пакеты с существующими страницами.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));
const pairs = JSON.parse(fs.readFileSync(path.join(root, "data-site", "compare-pairs.json"), "utf8"));
const bySlug = new Map(apps.map((a) => [a.slug, a]));

const TARGETS = [
  "top-best-multiuser-finance-apps",
  "top-best-cashflow-forecast-apps",
  "top-best-bill-reminder-apps",
  "top-best-ai-finance-assistants",
  "top-best-retirement-planning-apps",
  "top-best-credit-score-apps",
];

const simulated = tops.map((t) => ({ ...t }));
for (const slug of TARGETS) {
  const pkg = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops-content", `${slug}.json`), "utf8"));
  simulated.push({
    slug: pkg.slug,
    intro: pkg.intro,
    why: pkg.why,
    faq: pkg.faq,
  });
}

const words = (s) => String(s || "").toLowerCase().match(/[a-z0-9']+/g) || [];
const gramsOf = (s) => {
  const w = words(s);
  const out = [];
  for (let i = 0; i + 12 <= w.length; i++) out.push(w.slice(i, i + 12).join(" "));
  return out;
};

const grams = new Map();
const addGrams = (key, text) => {
  for (const g of new Set(gramsOf(text))) {
    if (!grams.has(g)) grams.set(g, new Set());
    grams.get(g).add(key);
  }
};
for (const p of pairs) {
  const key = `compare:${[p.aSlug, p.bSlug].sort().join("-vs-")}`;
  addGrams(key, [p.why, p.verdict, ...(p.keyDifferences || []), p.pickAIf, p.pickBIf].join(" "));
}
for (const t of simulated) {
  addGrams(`top:${t.slug}`, [t.intro, t.why, ...(t.faq || []).map((f) => f.a)].join(" "));
}

for (const slug of TARGETS) {
  const key = `top:${slug}`;
  const offending = [];
  for (const [g, keys] of grams) {
    if (keys.has(key) && keys.size > 1) offending.push([g, [...keys].filter((k) => k !== key)]);
  }
  console.log(`\n### ${slug}: ${offending.length} общих 12-грамм`);
  for (const [g, others] of offending.slice(0, 20)) {
    console.log(`  «${g}»\n      ↔ ${others.join(", ")}`);
  }
}
