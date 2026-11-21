#!/usr/bin/env node
// Dry-run validation of data-site/tops-content/top-free-offline-finance-trackers.json
// Replicates every check of tools/apply-tops-content.mjs (lines 54-103) for this
// package only, WITHOUT merging into tops.json. Exits 1 on any problem.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const pkgPath = path.join(root, "data-site", "tops-content", "top-free-offline-finance-trackers.json");
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));
const pkg = JSON.parse(fs.readFileSync(pkgPath, "utf8"));

const catsSrc = fs.readFileSync(path.join(root, "site", "src", "data", "categories.ts"), "utf8");
const labelsBlock = catsSrc.match(/FEATURE_LABELS[^=]*=\s*\{([\s\S]*?)\n\}/);
const validFeatures = new Set([...(labelsBlock ? labelsBlock[1].matchAll(/([a-zA-Z]+)\s*:/g) : [])].map((m) => m[1]));

const bySlug = new Map(apps.map((a) => [a.slug, a]));
const problems = [];
const tag = pkg.slug || "package";

const top = tops.find((t) => t.slug === pkg.slug);
if (!top) problems.push(`${tag}: slug не найден в tops.json`);
if (!Array.isArray(pkg.order) || pkg.order.length < 5 || pkg.order.length > 25)
  problems.push(`${tag}: order должен быть 5..25 slug'ов (сейчас ${Array.isArray(pkg.order) ? pkg.order.length : "нет"})`);
if (new Set(pkg.order).size !== pkg.order.length) problems.push(`${tag}: дубликаты в order`);
for (const s of pkg.order) {
  const app = bySlug.get(s);
  if (!app) problems.push(`${tag}: order содержит slug вне базы: ${s}`);
  else if (app.status === "discontinued") problems.push(`${tag}: order содержит discontinued: ${s}`);
}
if (!Array.isArray(pkg.top3) || pkg.top3.length !== 3) problems.push(`${tag}: top3 должен содержать ровно 3 позиции`);
else
  pkg.top3.forEach((t3, i) => {
    if (pkg.order[i] !== t3.slug) problems.push(`${tag}: top3[${i + 1}] (${t3.slug}) не совпадает с order[${i}] (${pkg.order[i]})`);
    if (!t3.whyHere || t3.whyHere.trim().length < 40) problems.push(`${tag}: top3 ${t3.slug}: whyHere короче 40 символов`);
    if (!Array.isArray(t3.strengths) || t3.strengths.length < 2) problems.push(`${tag}: top3 ${t3.slug}: нужно ≥2 сильных стороны`);
    if (!t3.lacked || t3.lacked.trim().length < 15) problems.push(`${tag}: top3 ${t3.slug}: lacked слишком короткий`);
    if (!bySlug.has(t3.slug)) problems.push(`${tag}: top3 содержит slug вне базы: ${t3.slug}`);
  });
if (!pkg.title || pkg.title.length < 10 || pkg.title.length > 70)
  problems.push(`${tag}: title должен быть 10..70 символов (сейчас ${pkg.title ? pkg.title.length : 0})`);
if (!pkg.description || pkg.description.length < 70 || pkg.description.length > 170)
  problems.push(`${tag}: description должен быть 70..170 символов (сейчас ${pkg.description ? pkg.description.length : 0})`);
if (!pkg.intro || pkg.intro.trim().length < 120) problems.push(`${tag}: intro короче 120 символов`);
if (pkg.faq !== undefined) {
  if (!Array.isArray(pkg.faq) || pkg.faq.length < 3 || pkg.faq.length > 6) problems.push(`${tag}: faq должен быть 3..6 вопросов`);
  else
    for (const item of pkg.faq) {
      if (!item.q || item.q.length < 15) problems.push(`${tag}: вопрос faq слишком короткий`);
      if (!item.a || item.a.length < 40) problems.push(`${tag}: ответ faq слишком короткий`);
    }
}
if (pkg.criteriaFeatures !== undefined)
  for (const feat of pkg.criteriaFeatures) if (!validFeatures.has(feat)) problems.push(`${tag}: неизвестный ключ feature: ${feat}`);

// onbalance-обязанность (apply-tops-content.mjs:94-102)
const ob = bySlug.get("onbalance");
if (ob && ob.status !== "discontinued" && !pkg.order.includes("onbalance")) {
  const feats = Array.isArray(pkg.criteriaFeatures) ? pkg.criteriaFeatures : top.criteria.features || [];
  const fitFeatures = feats.every((x) => Array.isArray(ob.features) && ob.features.includes(x));
  const fitPricing = !pkg.pricingModel && !top.criteria.pricingModel ? true : (pkg.pricingModel ?? top.criteria.pricingModel) === ob.pricingModel;
  const fitCategory = (pkg.criteriaCategory ?? top.criteria.category) ? (pkg.criteriaCategory ?? top.criteria.category) === ob.category : true;
  if (fitFeatures && fitPricing && fitCategory) problems.push(`${tag}: onbalance удовлетворяет критериям топа, но отсутствует в order`);
}

// реплика matchesCriteria (site/src/data/curated.ts:76-86)
const matchesCriteria = (app, criteria) => {
  if (Array.isArray(criteria.features) && criteria.features.length > 0) {
    const features = Array.isArray(app.features) ? app.features : [];
    for (const f of criteria.features) if (!features.includes(f)) return false;
  }
  if (criteria.pricingModel && app.pricingModel !== criteria.pricingModel) return false;
  if (criteria.category && app.category !== criteria.category) return false;
  return true;
};
const criteria = {
  features: pkg.criteriaFeatures ?? top.criteria.features,
  pricingModel: pkg.pricingModel ?? top.criteria.pricingModel,
  category: pkg.criteriaCategory ?? top.criteria.category,
};
const matched = apps.filter((a) => a.status !== "discontinued" && matchesCriteria(a, criteria));
const inOrderMatched = pkg.order.filter((s) => matched.some((a) => a.slug === s));
const orderNotMatching = pkg.order.filter((s) => !matched.some((a) => a.slug === s));
const matchedNotInOrder = matched.filter((a) => !pkg.order.includes(a.slug));
// все позиции после top3 обязаны проходить фильтр — иначе на сайте появятся хвосты "also matches"
for (const s of pkg.order.slice(3)) if (orderNotMatching.includes(s)) problems.push(`${tag}: order[3+] не проходит критерии: ${s}`);

console.log("=== validation of", pkgPath, "===");
console.log("criteria used:", JSON.stringify(criteria));
console.log("title len:", pkg.title.length, "| description len:", pkg.description.length, "| intro len:", pkg.intro.trim().length);
console.log("order len:", pkg.order.length, "| faq:", pkg.faq.length);
console.log("matched pool (site render):", matched.length, "->", matched.map((a) => a.slug).join(", "));
console.log("order slugs dropped from ranked list (expected = top3):", JSON.stringify(orderNotMatching));
console.log("matched but not in order (site 'also matches' tail):", JSON.stringify(matchedNotInOrder.map((a) => a.slug)));
console.log("site ranked list will be:", JSON.stringify(inOrderMatched));
console.log("problems:", problems.length);
for (const p of problems) console.error("PROBLEM: " + p);
process.exitCode = problems.length > 0 ? 1 : 0;
