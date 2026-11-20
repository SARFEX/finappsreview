#!/usr/bin/env node
/**
 * tops-v3-validate-drafts.mjs — предвалидация черновиков v3 по правилам
 * apply-гейта ДО записи финальных пакетов (ловит проблемы рано).
 * Проверяет data-site/tops-v3-drafts/*.json: slug в базе и не discontinued,
 * order 5..25 без дубликатов, top3 = первые 3, apps покрывают order,
 * длины title/description/intro/faq/whyHere/strengths/lacked,
 * criteriaFeatures — валидные ключи FEATURE_LABELS, onbalance-гейт,
 * top3-слаги = order[0..2].
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const bySlug = new Map(apps.map((a) => [a.slug, a]));
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));
const topBySlug = new Map(tops.map((t) => [t.slug, t]));

const catsSrc = fs.readFileSync(path.join(root, "site", "src", "data", "categories.ts"), "utf8");
const labelsBlock = catsSrc.match(/FEATURE_LABELS[^=]*=\s*\{([\s\S]*?)\n\}/);
const validFeatures = new Set([...(labelsBlock ? labelsBlock[1].matchAll(/([a-zA-Z]+)\s*:/g) : [])].map((m) => m[1]));

const dir = path.join(root, "data-site", "tops-v3-drafts");
const files = fs.existsSync(dir) ? fs.readdirSync(dir).filter((f) => f.endsWith(".json")) : [];
let problems = 0;
const missing = [];
for (const t of tops) if (!files.includes(`${t.slug}.json`)) missing.push(t.slug);

for (const f of files) {
  let pkg;
  try {
    pkg = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
  } catch (e) {
    console.log(`PROBLEM ${f}: не JSON (${e.message})`);
    problems++;
    continue;
  }
  const tag = pkg.slug || f;
  const P = [];
  const top = topBySlug.get(pkg.slug);
  if (!top) P.push("slug не найден в tops.json");
  if (!Array.isArray(pkg.order) || pkg.order.length < 5 || pkg.order.length > 25) P.push(`order ${pkg.order ? pkg.order.length : "нет"} (нужно 5..25)`);
  else {
    if (new Set(pkg.order).size !== pkg.order.length) P.push("дубликаты в order");
    for (const s of pkg.order) {
      const a = bySlug.get(s);
      if (!a) P.push(`order slug вне базы: ${s}`);
      else if (a.status === "discontinued") P.push(`order discontinued: ${s}`);
    }
  }
  if (!Array.isArray(pkg.top3) || pkg.top3.length !== 3) P.push("top3 != 3");
  else pkg.top3.forEach((t3, i) => {
    if (!pkg.order || pkg.order[i] !== t3.slug) P.push(`top3[${i}] != order[${i}]`);
    if (!t3.whyHere || t3.whyHere.trim().length < 40) P.push(`top3 ${t3.slug}: whyHere <40`);
    if (!Array.isArray(t3.strengths) || t3.strengths.length < 2) P.push(`top3 ${t3.slug}: strengths <2`);
    if (!t3.lacked || t3.lacked.trim().length < 15) P.push(`top3 ${t3.slug}: lacked <15`);
  });
  if (!pkg.title || pkg.title.length < 10 || pkg.title.length > 70) P.push(`title ${pkg.title ? pkg.title.length : 0}`);
  if (!pkg.description || pkg.description.length < 70 || pkg.description.length > 170) P.push(`description ${pkg.description ? pkg.description.length : 0}`);
  if (!pkg.intro || pkg.intro.trim().length < 120) P.push("intro <120");
  if (!pkg.why || String(pkg.why).trim().length < 40) P.push("why <40");
  if (pkg.faq !== undefined) {
    if (!Array.isArray(pkg.faq) || pkg.faq.length < 3 || pkg.faq.length > 6) P.push("faq 3..6");
    else for (const it of pkg.faq) {
      if (!it.q || it.q.length < 15) P.push("faq q <15");
      if (!it.a || it.a.length < 40) P.push("faq a <40");
    }
  }
  if (pkg.criteriaFeatures !== undefined) {
    if (!Array.isArray(pkg.criteriaFeatures)) P.push("criteriaFeatures не массив");
    else for (const feat of pkg.criteriaFeatures) if (!validFeatures.has(feat)) P.push(`feature вне FEATURE_LABELS: ${feat}`);
  }
  if (!Array.isArray(pkg.apps)) P.push("нет apps");
  else {
    const appSlugs = new Set(pkg.apps.map((a) => a.slug));
    for (const a of pkg.apps) {
      if (!bySlug.has(a.slug)) P.push(`apps slug вне базы: ${a.slug}`);
      else if (pkg.order && !pkg.order.includes(a.slug)) P.push(`apps slug вне order: ${a.slug}`);
      if (!a.whyHere || a.whyHere.trim().length < 50) P.push(`apps ${a.slug}: whyHere <50`);
      if (!Array.isArray(a.strengths) || a.strengths.length < 2) P.push(`apps ${a.slug}: strengths <2`);
      if (!a.lacked || a.lacked.trim().length < 15) P.push(`apps ${a.slug}: lacked <15`);
    }
    if (pkg.order) for (const s of pkg.order) if (!appSlugs.has(s)) P.push(`нет apps-блока для ${s}`);
    if (new Set(pkg.apps.map((a) => a.slug)).size !== pkg.apps.length) P.push("дубликаты в apps");
  }
  // onbalance-гейт (как в apply-tops-content)
  const ob = bySlug.get("onbalance");
  if (ob && ob.status !== "discontinued" && pkg.order && !pkg.order.includes("onbalance") && top) {
    const feats = Array.isArray(pkg.criteriaFeatures) ? pkg.criteriaFeatures : (top.criteria.features || []);
    const fitFeatures = feats.every((x) => Array.isArray(ob.features) && ob.features.includes(x));
    const pm = pkg.pricingModel ?? top.criteria.pricingModel;
    const fitPricing = pm ? ob.pricingModel === pm : true;
    const cat = pkg.criteriaCategory ?? top.criteria.category;
    const fitCategory = cat ? ob.category === cat : true;
    if (fitFeatures && fitPricing && fitCategory) P.push("onbalance проходит критериям, но нет в order");
  }
  if (pkg.lastUpdated !== undefined && !/^\d{4}-\d{2}-\d{2}$/.test(pkg.lastUpdated)) P.push("lastUpdated не дата");
  if (pkg.datePublished !== undefined && !/^\d{4}-\d{2}-\d{2}$/.test(pkg.datePublished)) P.push("datePublished не дата");
  if (P.length) {
    problems++;
    console.log(`PROBLEM ${tag}:`);
    for (const p of P) console.log("  - " + p);
  }
}
console.log(JSON.stringify({ drafts: files.length, missing: missing.length, problems }));
if (missing.length) console.log("MISSING: " + missing.join(", "));
process.exitCode = problems > 0 ? 1 : 0;
