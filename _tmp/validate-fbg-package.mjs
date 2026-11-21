#!/usr/bin/env node
// Read-only replica of tools/apply-tops-content.mjs checks, for ONE package only.
// No writes: run with `node _tmp/validate-fbg-package.mjs <contentPath>`
import fs from "node:fs";
import path from "node:path";

const pkgPath = process.argv[2];
const root = path.resolve(process.cwd());
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));
const catsSrc = fs.readFileSync(path.join(root, "site", "src", "data", "categories.ts"), "utf8");
const labelsBlock = catsSrc.match(/FEATURE_LABELS[^=]*=\s*\{([\s\S]*?)\n\}/);
const validFeatures = new Set([...(labelsBlock ? labelsBlock[1].matchAll(/([a-zA-Z]+)\s*:/g) : [])].map((m) => m[1]));
const bySlug = new Map(apps.map((a) => [a.slug, a]));
const problems = [];
const pkg = JSON.parse(fs.readFileSync(pkgPath, "utf8"));
const tag = pkg.slug;

const top = tops.find((t) => t.slug === pkg.slug);
if (!top) problems.push(`${tag}: slug not in tops.json`);
if (!Array.isArray(pkg.order) || pkg.order.length < 5 || pkg.order.length > 25) problems.push(`${tag}: order must be 5..25 (got ${Array.isArray(pkg.order) ? pkg.order.length : "none"})`);
if (new Set(pkg.order).size !== pkg.order.length) problems.push(`${tag}: duplicates in order`);
for (const s of pkg.order) {
  const app = bySlug.get(s);
  if (!app) problems.push(`${tag}: order slug not in base: ${s}`);
  else if (app.status === "discontinued") problems.push(`${tag}: order has discontinued: ${s}`);
}
if (!Array.isArray(pkg.top3) || pkg.top3.length !== 3) problems.push(`${tag}: top3 must have exactly 3`);
else pkg.top3.forEach((t3, i) => {
  if (pkg.order[i] !== t3.slug) problems.push(`${tag}: top3[${i}] (${t3.slug}) != order[${i}] (${pkg.order[i]})`);
  if (!t3.whyHere || t3.whyHere.trim().length < 40) problems.push(`${tag}: ${t3.slug} whyHere < 40`);
  if (!Array.isArray(t3.strengths) || t3.strengths.length < 2) problems.push(`${tag}: ${t3.slug} strengths < 2`);
  if (!t3.lacked || t3.lacked.trim().length < 15) problems.push(`${tag}: ${t3.slug} lacked < 15`);
  if (!bySlug.has(t3.slug)) problems.push(`${tag}: top3 slug not in base: ${t3.slug}`);
});
if (!pkg.title || pkg.title.length < 10 || pkg.title.length > 70) problems.push(`${tag}: title length ${pkg.title?.length} not in 10..70`);
if (!pkg.description || pkg.description.length < 70 || pkg.description.length > 170) problems.push(`${tag}: description length ${pkg.description?.length} not in 70..170`);
if (!pkg.intro || pkg.intro.trim().length < 120) problems.push(`${tag}: intro < 120`);
if (pkg.faq !== undefined) {
  if (!Array.isArray(pkg.faq) || pkg.faq.length < 3 || pkg.faq.length > 6) problems.push(`${tag}: faq must be 3..6`);
  else for (const item of pkg.faq) {
    if (!item.q || item.q.length < 15) problems.push(`${tag}: faq q too short`);
    if (!item.a || item.a.length < 40) problems.push(`${tag}: faq a too short`);
  }
}
if (pkg.criteriaFeatures !== undefined) {
  for (const f of pkg.criteriaFeatures) if (!validFeatures.has(f)) problems.push(`${tag}: unknown feature key: ${f}`);
}
// onbalance rule (same formula as apply-tops-content.mjs)
const ob = bySlug.get("onbalance");
if (ob && ob.status !== "discontinued" && !pkg.order.includes("onbalance")) {
  const feats = Array.isArray(pkg.criteriaFeatures) ? pkg.criteriaFeatures : (top?.criteria.features || []);
  const fitFeatures = feats.every((x) => Array.isArray(ob.features) && ob.features.includes(x));
  const fitPricing = !pkg.pricingModel && !top?.criteria.pricingModel ? true : (pkg.pricingModel ?? top?.criteria.pricingModel) === ob.pricingModel;
  const fitCategory = (pkg.criteriaCategory ?? top?.criteria.category) ? (pkg.criteriaCategory ?? top?.criteria.category) === ob.category : true;
  if (fitFeatures && fitPricing && fitCategory) problems.push(`${tag}: onbalance fits criteria but missing from order`);
}
console.log(JSON.stringify({
  slug: pkg.slug,
  titleLen: pkg.title?.length,
  descriptionLen: pkg.description?.length,
  introLen: pkg.intro?.trim().length,
  orderLen: pkg.order?.length,
  faqCount: pkg.faq?.length,
  criteriaFeatures: pkg.criteriaFeatures,
  pricingModel: pkg.pricingModel,
  problems,
}, null, 1));
process.exitCode = problems.length ? 1 : 0;
