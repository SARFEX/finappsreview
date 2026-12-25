#!/usr/bin/env node
/**
 * apply-tops-content.mjs — валидирует пакеты контента топов из
 * data-site/tops-content/*.json и вливает их в data-site/tops.json.
 *
 * Пакет: { slug, title, description, intro, order, top3:[{slug,whyHere,strengths,lacked}],
 *          faq?:[{q,a}], why?, criteriaFeatures?, pricingModel?, criteriaCategory?, sources?,
 *          apps?:[{slug,whyHere,strengths,lacked}],          — карточки позиций 4+ и вне критериев
 *          relatedTops?:[{slug,note?}],                      — блок «Related tops» (перелинковка /top/)
 *          lastUpdated?, datePublished? }                    — свежесть (YMYL), ISO YYYY-MM-DD
 *
 * Проверки (exit 1 при проблемах, отчёт в data-site/tops-apply-report.json):
 *  - slug существует в tops.json; все slug'и order/top3 есть в базе и не discontinued;
 *  - top3 — ровно первые 3 из order; order уникален, 5..25;
 *  - whyHere ≥ 40 символов, strengths/lacked непустые; title 10..70; description 70..170;
 *    intro ≥ 120; faq 3..6 (q ≥ 15, a ≥ 40), если задан;
 *  - onbalance: если удовлетворяет критериям топа (features/pricing/category) и жив —
 *    обязан быть в order (требование владельца каталога);
 *  - features (если обновлены) — только ключи из site/src/data/categories.ts FEATURE_LABELS.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { matchesCriteria, meetsRequirements } from "../site/src/data/top-membership.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const topsPath = path.join(root, "data-site", "tops.json");
const tops = JSON.parse(fs.readFileSync(topsPath, "utf8"));
const contentDir = path.join(root, "data-site", "tops-content");
const sourcesDir = path.join(root, "data-site", "tops-sources");

// валидные ключи features — из FEATURE_LABELS сайта
const catsSrc = fs.readFileSync(path.join(root, "site", "src", "data", "categories.ts"), "utf8");
const labelsBlock = catsSrc.match(/FEATURE_LABELS[^=]*=\s*\{([\s\S]*?)\n\}/);
// ключи FEATURE_LABELS объявлены без кавычек (budgeting: 'Budgeting'), поэтому
// ловим «слово:» внутри блока; значения-строки двоеточий не содержат
const validFeatures = new Set([...(labelsBlock ? labelsBlock[1].matchAll(/([a-zA-Z0-9]+)\s*:/g) : [])].map((m) => m[1]));

const bySlug = new Map(apps.map((a) => [a.slug, a]));
const problems = [];
const warnings = [];

const files = fs.existsSync(contentDir) ? fs.readdirSync(contentDir).filter((f) => f.endsWith(".json")) : [];
if (files.length === 0) problems.push("data-site/tops-content пуст — нет ни одного пакета");

const applied = [];

for (const f of files) {
  let pkg;
  try {
    pkg = JSON.parse(fs.readFileSync(path.join(contentDir, f), "utf8"));
  } catch (e) {
    problems.push(`${f}: не JSON (${e.message})`);
    continue;
  }
  const tag = pkg.slug || f;
  const top = tops.find((t) => t.slug === pkg.slug);
  if (!top) { problems.push(`${tag}: slug не найден в tops.json`); continue; }
  if (!Array.isArray(pkg.order) || pkg.order.length < 5 || pkg.order.length > 25) {
    problems.push(`${tag}: order должен быть 5..25 slug'ов (сейчас ${Array.isArray(pkg.order) ? pkg.order.length : "нет"})`);
    continue;
  }
  if (new Set(pkg.order).size !== pkg.order.length) problems.push(`${tag}: дубликаты в order`);
  for (const s of pkg.order) {
    const app = bySlug.get(s);
    if (!app) problems.push(`${tag}: order содержит slug вне базы: ${s}`);
    else if (app.status === "discontinued") problems.push(`${tag}: order содержит discontinued: ${s}`);
    else if (!meetsRequirements(app, { ...top.criteria, features: pkg.criteriaFeatures ?? top.criteria.features })) {
      problems.push(`${tag}: ${s} не соответствует обязательным функциям или платформе`);
    }
  }
  if (!Array.isArray(pkg.top3) || pkg.top3.length !== 3) {
    problems.push(`${tag}: top3 должен содержать ровно 3 позиции`);
  } else {
    pkg.top3.forEach((t3, i) => {
      if (pkg.order[i] !== t3.slug) problems.push(`${tag}: top3[${i + 1}] (${t3.slug}) не совпадает с order[${i}] (${pkg.order[i]})`);
      if (!t3.whyHere || t3.whyHere.trim().length < 40) problems.push(`${tag}: top3 ${t3.slug}: whyHere короче 40 символов`);
      if (!Array.isArray(t3.strengths) || t3.strengths.length < 2) problems.push(`${tag}: top3 ${t3.slug}: нужно ≥2 сильных стороны`);
      if (!t3.lacked || t3.lacked.trim().length < 15) problems.push(`${tag}: top3 ${t3.slug}: lacked слишком короткий`);
      if (!bySlug.has(t3.slug)) problems.push(`${tag}: top3 содержит slug вне базы: ${t3.slug}`);
    });
  }
  if (!pkg.title || pkg.title.length < 10 || pkg.title.length > 70) problems.push(`${tag}: title должен быть 10..70 символов (сейчас ${pkg.title ? pkg.title.length : 0})`);
  if (!pkg.description || pkg.description.length < 70 || pkg.description.length > 170) problems.push(`${tag}: description должен быть 70..170 символов (сейчас ${pkg.description ? pkg.description.length : 0})`);
  if (!pkg.intro || pkg.intro.trim().length < 120) problems.push(`${tag}: intro короче 120 символов`);
  if (pkg.faq !== undefined) {
    if (!Array.isArray(pkg.faq) || pkg.faq.length < 3 || pkg.faq.length > 6) problems.push(`${tag}: faq должен быть 3..6 вопросов`);
    else for (const item of pkg.faq) {
      if (!item.q || item.q.length < 15) problems.push(`${tag}: вопрос faq слишком короткий`);
      if (!item.a || item.a.length < 40) problems.push(`${tag}: ответ faq слишком короткий`);
    }
  }
  if (pkg.criteriaFeatures !== undefined) {
    for (const feat of pkg.criteriaFeatures) {
      if (!validFeatures.has(feat)) problems.push(`${tag}: неизвестный ключ feature: ${feat}`);
    }
  }
  if (pkg.criteriaDepthFeatures !== undefined) {
    for (const feat of pkg.criteriaDepthFeatures) {
      if (!validFeatures.has(feat)) problems.push(`${tag}: неизвестный ключ depth feature: ${feat}`);
    }
  }
  if (!Array.isArray(pkg.apps)) {
    problems.push(`${tag}: нет массива apps — факт-блок обязателен для каждого order-slug`);
  } else {
    const appSlugs = new Set(pkg.apps.map((a) => a.slug));
    for (const a of pkg.apps) {
      if (!bySlug.has(a.slug)) problems.push(`${tag}: apps содержит slug вне базы: ${a.slug}`);
      else if (!pkg.order.includes(a.slug)) problems.push(`${tag}: apps содержит slug вне order: ${a.slug}`);
      if (!a.whyHere || a.whyHere.trim().length < 50) problems.push(`${tag}: apps ${a.slug}: whyHere короче 50 символов`);
      if (!Array.isArray(a.strengths) || a.strengths.length < 2) problems.push(`${tag}: apps ${a.slug}: нужно ≥2 сильных стороны`);
      if (!a.lacked || a.lacked.trim().length < 15) problems.push(`${tag}: apps ${a.slug}: lacked слишком короткий`);
    }
    for (const s of pkg.order) {
      if (!appSlugs.has(s)) problems.push(`${tag}: нет факт-блока для ${s}`);
    }
    if (new Set(pkg.apps.map((a) => a.slug)).size !== pkg.apps.length) problems.push(`${tag}: дубликаты в apps`);
  }
  if (pkg.relatedTops !== undefined) {
    if (!Array.isArray(pkg.relatedTops)) problems.push(`${tag}: relatedTops должен быть массивом`);
    else {
      for (const rt of pkg.relatedTops) {
        if (!tops.some((t) => t.slug === rt.slug)) problems.push(`${tag}: relatedTops содержит неизвестный slug: ${rt.slug}`);
        if (rt.slug === pkg.slug) problems.push(`${tag}: relatedTops ссылается на сам топ`);
      }
    }
  }
  for (const df of ["lastUpdated", "datePublished"]) {
    if (pkg[df] !== undefined && !/^\d{4}-\d{2}-\d{2}$/.test(pkg[df])) {
      problems.push(`${tag}: ${df} должен быть датой в формате YYYY-MM-DD (сейчас: ${pkg[df]})`);
    }
  }
  // onbalance обязан присутствовать там, где подходит по критериям
  const ob = bySlug.get("onbalance");
  if (ob && ob.status !== "discontinued" && !pkg.order.includes("onbalance")) {
    const criteria = {
      ...top.criteria,
      features: pkg.criteriaFeatures ?? top.criteria.features,
      pricingModel: pkg.pricingModel ?? top.criteria.pricingModel,
      category: pkg.criteriaCategory ?? top.criteria.category,
    };
    if (matchesCriteria(ob, criteria)) {
      problems.push(`${tag}: onbalance удовлетворяет критериям топа, но отсутствует в order — добавьте на реальное место`);
    }
  }
  if (problems.some((p) => p.startsWith(`${tag}:`))) continue;
  applied.push(tag);
}

// --- вливание только полностью валидных пакетов ---
for (const f of files) {
  const pkg = JSON.parse(fs.readFileSync(path.join(contentDir, f), "utf8"));
  if (!applied.includes(pkg.slug)) continue;
  const top = tops.find((t) => t.slug === pkg.slug);
  top.title = pkg.title;
  top.description = pkg.description;
  top.intro = pkg.intro;
  top.order = pkg.order;
  top.top3 = pkg.top3;
  if (pkg.faq) top.faq = pkg.faq;
  if (pkg.why) top.why = pkg.why;
  if (pkg.criteriaFeatures) top.criteria.features = pkg.criteriaFeatures;
  if (pkg.criteriaDepthFeatures) top.criteria.depthFeatures = pkg.criteriaDepthFeatures;
  if (pkg.pricingModel) top.criteria.pricingModel = pkg.pricingModel;
  if (pkg.criteriaCategory) top.criteria.category = pkg.criteriaCategory;
  if (pkg.apps) top.apps = pkg.apps;
  if (pkg.relatedTops) top.relatedTops = pkg.relatedTops;
  if (pkg.lastUpdated) top.lastUpdated = pkg.lastUpdated;
  if (pkg.datePublished) top.datePublished = pkg.datePublished;
}

fs.mkdirSync(sourcesDir, { recursive: true });
for (const f of files) {
  const pkg = JSON.parse(fs.readFileSync(path.join(contentDir, f), "utf8"));
  if (Array.isArray(pkg.sources) && pkg.sources.length > 0) {
    fs.writeFileSync(path.join(sourcesDir, `${pkg.slug}.json`), JSON.stringify({ slug: pkg.slug, sources: pkg.sources }, null, 1), "utf8");
  }
}

const report = { packages: files.length, applied, problems, warnings };
fs.writeFileSync(path.join(root, "data-site", "tops-apply-report.json"), JSON.stringify(report, null, 2), "utf8");
fs.writeFileSync(topsPath, JSON.stringify(tops, null, 1), "utf8");
console.log(JSON.stringify({ packages: files.length, applied: applied.length, problems: problems.length }));
for (const p of problems) console.error("PROBLEM: " + p);
if (problems.length > 0) process.exitCode = 1;
