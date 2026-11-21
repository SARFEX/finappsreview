#!/usr/bin/env node
/**
 * check-uniqueness.mjs — детерминированный контроль уникальности контента.
 * Проверяет data-site/compare-pairs.json и data-site/tops.json:
 *  1. 12-словные последовательности, встречающиеся более чем на одной странице
 *     (сравнения и топы вместе) — проблема (сигнал mass-generated content).
 *  2. Одинаковые зачины (первые 4 слова why) у ≥4 пар одной категории — проблема.
 *  3. Одинаковые зачины интро топов (первые 6 слов) у ≥3 топов — проблема.
 * Отчёт: data-site/uniqueness-report.json. Exit 1 при проблемах.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const pairs = JSON.parse(fs.readFileSync(path.join(root, "data-site", "compare-pairs.json"), "utf8"));
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));

const words = (s) => String(s || "").toLowerCase().match(/[a-z0-9']+/g) || [];
const gramsOf = (s) => {
  const w = words(s);
  const out = [];
  for (let i = 0; i + 12 <= w.length; i++) out.push(w.slice(i, i + 12).join(" "));
  return out;
};
const starter = (s, n) => words(s).slice(0, n).join(" ");

const problems = [];
const grams = new Map(); // gram -> [pageKey]
const addGrams = (key, text) => {
  for (const g of gramsOf(text)) {
    if (!grams.has(g)) grams.set(g, []);
    grams.get(g).push(key);
  }
};

for (const p of pairs) {
  const key = `compare:${[p.aSlug, p.bSlug].sort().join("-vs-")}`;
  addGrams(key, [p.why, p.verdict, ...(p.keyDifferences || []), p.pickAIf, p.pickBIf].join(" "));
}
for (const t of tops) {
  addGrams(`top:${t.slug}`, [t.intro, t.why, ...(t.faq || []).map((f) => f.a)].join(" "));
}

const offenders = new Map();
for (const [g, keys] of grams) {
  const uniq = [...new Set(keys)];
  if (uniq.length > 1) for (const k of uniq) {
    if (!offenders.has(k)) offenders.set(k, []);
    offenders.get(k).push(g);
  }
}
for (const [k, gs] of offenders) {
  problems.push(`шаблонная 12-грамма на ${k} (совпадает с ${gs.filter((x) => x !== k).length} др. страницами): «${gs[0].split(" ").slice(0, 8).join(" ")}…»`);
}

// зачины why внутри категории
const starters = new Map(); // category+starter -> [pairs]
for (const p of pairs) {
  const s = starter(p.why, 4);
  if (words(s).length < 4) continue;
  const k = `${p.category || "unknown"}|${s}`;
  if (!starters.has(k)) starters.set(k, []);
  starters.get(k).push([p.aSlug, p.bSlug].sort().join("-vs-"));
}
for (const [k, list] of starters) {
  if (list.length >= 4) problems.push(`одинаковый зачин why у ${list.length} пар категории «${k.split("|")[0]}»: «${k.split("|")[1]}…» — например ${list.slice(0, 3).join(", ")}`);
}

// зачины интро топов
const topStarters = new Map();
for (const t of tops) {
  const s = starter(t.intro, 6);
  if (words(s).length < 6) continue;
  if (!topStarters.has(s)) topStarters.set(s, []);
  topStarters.get(s).push(t.slug);
}
for (const [s, list] of topStarters) {
  if (list.length >= 3) problems.push(`одинаковый зачин интро у ${list.length} топов: «${s}…» — ${list.join(", ")}`);
}

const summary = {
  pagesChecked: pairs.length + tops.length,
  templatePages: offenders.size,
  problems,
};
fs.writeFileSync(path.join(root, "data-site", "uniqueness-report.json"), JSON.stringify(summary, null, 2), "utf8");
console.log(JSON.stringify({ pagesChecked: summary.pagesChecked, templatePages: offenders.size, problems: problems.length }));
for (const p of problems.slice(0, 25)) console.error("PROBLEM: " + p);
if (problems.length > 0) process.exitCode = 1;
