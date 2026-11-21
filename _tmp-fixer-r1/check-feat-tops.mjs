#!/usr/bin/env node
// Локальный прогон проверок apply-tops-content.mjs + check-uniqueness.mjs
// для 6 фичевых пакетов, с симуляцией вливания в tops.json (без записи файлов).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));
const pairs = JSON.parse(fs.readFileSync(path.join(root, "data-site", "compare-pairs.json"), "utf8"));
const catsSrc = fs.readFileSync(path.join(root, "site", "src", "data", "categories.ts"), "utf8");
const labelsBlock = catsSrc.match(/FEATURE_LABELS[^=]*=\s*\{([\s\S]*?)\n\}/);
const validFeatures = new Set([...(labelsBlock ? labelsBlock[1].matchAll(/([a-zA-Z]+)\s*:/g) : [])].map((m) => m[1]));

const bySlug = new Map(apps.map((a) => [a.slug, a]));
const TARGETS = [
  "top-best-multiuser-finance-apps",
  "top-best-cashflow-forecast-apps",
  "top-best-bill-reminder-apps",
  "top-best-ai-finance-assistants",
  "top-best-retirement-planning-apps",
  "top-best-credit-score-apps",
];

const problems = [];
const notes = [];

// --- применённые top-записи (симуляция apply) ---
const simulated = tops.map((t) => ({ ...t, criteria: { ...t.criteria } }));
const ob = bySlug.get("onbalance");

for (const slug of TARGETS) {
  const pkgPath = path.join(root, "data-site", "tops-content", `${slug}.json`);
  const pkg = JSON.parse(fs.readFileSync(pkgPath, "utf8"));
  const tag = pkg.slug || slug;

  const topIdx = simulated.findIndex((t) => t.slug === pkg.slug);
  if (topIdx < 0) problems.push(`${tag}: slug не найден в tops.json`);

  if (!Array.isArray(pkg.order) || pkg.order.length < 5 || pkg.order.length > 25)
    problems.push(`${tag}: order должен быть 5..25 slug'ов (сейчас ${Array.isArray(pkg.order) ? pkg.order.length : "нет"})`);
  if (Array.isArray(pkg.order) && new Set(pkg.order).size !== pkg.order.length) problems.push(`${tag}: дубликаты в order`);
  for (const s of pkg.order || []) {
    const app = bySlug.get(s);
    if (!app) problems.push(`${tag}: order содержит slug вне базы: ${s}`);
    else if (app.status === "discontinued") problems.push(`${tag}: order содержит discontinued: ${s}`);
  }
  if (!Array.isArray(pkg.top3) || pkg.top3.length !== 3) {
    problems.push(`${tag}: top3 должен содержать ровно 3 позиции`);
  } else {
    pkg.top3.forEach((t3, i) => {
      if (!Array.isArray(pkg.order) || pkg.order[i] !== t3.slug)
        problems.push(`${tag}: top3[${i + 1}] (${t3.slug}) не совпадает с order[${i}] (${Array.isArray(pkg.order) ? pkg.order[i] : "-"})`);
      if (!t3.whyHere || t3.whyHere.trim().length < 40) problems.push(`${tag}: top3 ${t3.slug}: whyHere короче 40 символов`);
      if (!Array.isArray(t3.strengths) || t3.strengths.length < 2) problems.push(`${tag}: top3 ${t3.slug}: нужно ≥2 сильных стороны`);
      if (!t3.lacked || t3.lacked.trim().length < 15) problems.push(`${tag}: top3 ${t3.slug}: lacked слишком короткий`);
      if (!bySlug.has(t3.slug)) problems.push(`${tag}: top3 содержит slug вне базы: ${t3.slug}`);
    });
  }
  if (!pkg.title || pkg.title.length < 10 || pkg.title.length > 70)
    problems.push(`${tag}: title должен быть 10..70 символов (сейчас ${pkg.title ? pkg.title.length : 0})`);
  if (!pkg.description || pkg.description.length < 70 || pkg.description.length > 170)
    problems.push(`${tag}: description должен быть 70..170 символов (сейчас ${pkg.description ? pkg.description.length : 0})`);
  if (!pkg.intro || pkg.intro.trim().length < 120) problems.push(`${tag}: intro короче 120 символов`);
  if (pkg.faq !== undefined) {
    if (!Array.isArray(pkg.faq) || pkg.faq.length < 3 || pkg.faq.length > 6)
      problems.push(`${tag}: faq должен быть 3..6 вопросов (сейчас ${Array.isArray(pkg.faq) ? pkg.faq.length : "нет"})`);
    else
      for (const item of pkg.faq) {
        if (!item.q || item.q.length < 15) problems.push(`${tag}: вопрос faq слишком короткий (${item.q})`);
        if (!item.a || item.a.length < 40) problems.push(`${tag}: ответ faq слишком короткий (${item.q})`);
      }
  }
  if (pkg.criteriaFeatures !== undefined) {
    for (const feat of pkg.criteriaFeatures) {
      if (!validFeatures.has(feat)) problems.push(`${tag}: неизвестный ключ feature: ${feat}`);
    }
  }
  // onbalance
  if (ob && ob.status !== "discontinued" && !(pkg.order || []).includes("onbalance")) {
    const feats = Array.isArray(pkg.criteriaFeatures) ? pkg.criteriaFeatures : [];
    const fitFeatures = feats.every((x) => Array.isArray(ob.features) && ob.features.includes(x));
    const pm = pkg.pricingModel || null;
    const fitPricing = pm ? pm === ob.pricingModel : true;
    const cat = pkg.criteriaCategory || null;
    const fitCategory = cat ? cat === ob.category : true;
    if (fitFeatures && fitPricing && fitCategory)
      problems.push(`${tag}: onbalance удовлетворяет критериям топа, но отсутствует в order — добавьте на реальное место`);
    else
      notes.push(`${tag}: onbalance не подходит (features=${fitFeatures}, pricing=${fitPricing}, category=${fitCategory})`);
  } else if (ob) {
    notes.push(`${tag}: onbalance в order на позиции ${(pkg.order || []).indexOf("onbalance") + 1}`);
  }
  for (const df of ["lastUpdated", "datePublished"]) {
    if (pkg[df] !== undefined && !/^\d{4}-\d{2}-\d{2}$/.test(pkg[df]))
      problems.push(`${tag}: ${df} должен быть датой в формате YYYY-MM-DD (сейчас: ${pkg[df]})`);
  }
  // фичевые флаги у позиций order: есть ли вообще criteriaFeature у каждого приложения
  for (const s of pkg.order || []) {
    const app = bySlug.get(s);
    if (!app) continue;
    const feats = Array.isArray(pkg.criteriaFeatures) ? pkg.criteriaFeatures : [];
    const missing = feats.filter((f) => !(Array.isArray(app.features) && app.features.includes(f)));
    if (missing.length > 0) notes.push(`${tag}: order ${s}: в карточке нет фич(и) ${missing.join(",")} (вне формальных критериев)`);
    if (app.pricingModel !== pkg.pricingModel && pkg.pricingModel) notes.push(`${tag}: order ${s}: pricingModel=${app.pricingModel} ≠ пакета ${pkg.pricingModel}`);
    if (pkg.criteriaCategory && app.category !== pkg.criteriaCategory) notes.push(`${tag}: order ${s}: category=${app.category} ≠ пакета ${pkg.criteriaCategory}`);
  }
  // --- симуляция вливания ---
  if (topIdx >= 0) {
    const t = simulated[topIdx];
    t.title = pkg.title;
    t.description = pkg.description;
    t.intro = pkg.intro;
    t.order = pkg.order;
    t.top3 = pkg.top3;
    if (pkg.faq) t.faq = pkg.faq;
    if (pkg.why) t.why = pkg.why;
    if (pkg.criteriaFeatures) t.criteria.features = pkg.criteriaFeatures;
    if (pkg.pricingModel) t.criteria.pricingModel = pkg.pricingModel;
    if (pkg.criteriaCategory) t.criteria.category = pkg.criteriaCategory;
    if (pkg.apps) t.apps = pkg.apps;
  } else {
    simulated.push({
      slug: pkg.slug,
      title: pkg.title,
      description: pkg.description,
      category: pkg.criteriaCategory || "unknown",
      criteria: {
        features: pkg.criteriaFeatures || [],
        ...(pkg.pricingModel ? { pricingModel: pkg.pricingModel } : {}),
        ...(pkg.criteriaCategory ? { category: pkg.criteriaCategory } : {}),
      },
      why: pkg.why,
      intro: pkg.intro,
      order: pkg.order,
      top3: pkg.top3,
      ...(pkg.faq ? { faq: pkg.faq } : {}),
    });
  }
}

// --- uniqueness-проверки по симулированному tops.json (как check-uniqueness.mjs) ---
const words = (s) => String(s || "").toLowerCase().match(/[a-z0-9']+/g) || [];
const gramsOf = (s) => {
  const w = words(s);
  const out = [];
  for (let i = 0; i + 12 <= w.length; i++) out.push(w.slice(i, i + 12).join(" "));
  return out;
};
const starter = (s, n) => words(s).slice(0, n).join(" ");

const uniqProblems = [];
const grams = new Map();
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
for (const t of simulated) {
  addGrams(`top:${t.slug}`, [t.intro, t.why, ...(t.faq || []).map((f) => f.a)].join(" "));
}
const offenders = new Map();
for (const [g, keys] of grams) {
  const uniq = [...new Set(keys)];
  if (uniq.length > 1)
    for (const k of uniq) {
      if (!offenders.has(k)) offenders.set(k, []);
      offenders.get(k).push(g);
    }
}
for (const [k, gs] of offenders) {
  uniqProblems.push(`шаблонная 12-грамма на ${k} (совпадает с ${gs.filter((x) => x !== k).length} др. страницами): «${gs[0].split(" ").slice(0, 8).join(" ")}…»`);
}
const topStarters = new Map();
for (const t of simulated) {
  const s = starter(t.intro, 6);
  if (words(s).length < 6) continue;
  if (!topStarters.has(s)) topStarters.set(s, []);
  topStarters.get(s).push(t.slug);
}
for (const [s, list] of topStarters) {
  if (list.length >= 3) uniqProblems.push(`одинаковый зачин интро у ${list.length} топов: «${s}…» — ${list.join(", ")}`);
}

console.log("=== ПРИМЕНЕНИЕ (как apply-tops-content.mjs) ===");
for (const p of problems) console.log("PROBLEM: " + p);
console.log(`итого проблем apply: ${problems.length}`);
console.log("\n=== ЗАМЕТКИ (вне гейтов) ===");
for (const n of notes) console.log("NOTE: " + n);
console.log("\n=== УНИКАЛЬНОСТЬ (симуляция tops.json после apply) ===");
for (const p of uniqProblems) console.log("PROBLEM: " + p);
console.log(`итого проблем uniqueness: ${uniqProblems.length}`);
