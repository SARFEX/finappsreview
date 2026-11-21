#!/usr/bin/env node
/**
 * apply-alternatives.mjs — валидирует пакеты страниц «X alternatives» из
 * data-site/alternatives-content/*.json и вливает их в data-site/alternatives.json.
 *
 * Пакет: { target, urlKey, targetSlug|null, targetName, title, description, intro,
 *          alternatives:[{slug, blurb, bestFor}], faq?:[{q,a}], sources? }
 *
 * Проверки (exit 1 при проблемах; отчёт data-site/alternatives-apply-report.json):
 *  - target из data-site/alternatives-targets.json, urlKey уникален и в [a-z0-9-];
 *  - alternatives: 6..12 slug'ов живой базы, без targetSlug, без дубликатов;
 *  - blurb ≥ 60 символов, bestFor ≥ 15; title 15..70; description 70..170; intro ≥ 200;
 *  - onbalance: для «личных» целей (карточка цели в budgeting/personal-finance или
 *    Mint) обязан быть среди альтернатив;
 *  - faq 3..6 (q ≥ 15, a ≥ 40), если задан.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const targets = JSON.parse(fs.readFileSync(path.join(root, "data-site", "alternatives-targets.json"), "utf8"));
const contentDir = path.join(root, "data-site", "alternatives-content");
const sourcesDir = path.join(root, "data-site", "alternatives-sources");

const bySlug = new Map(apps.map((a) => [a.slug, a]));
const problems = [];

const files = fs.existsSync(contentDir) ? fs.readdirSync(contentDir).filter((f) => f.endsWith(".json")) : [];
if (files.length === 0) problems.push("data-site/alternatives-content пуст — нет ни одного пакета");

const applied = [];
const merged = [];

for (const f of files) {
  let pkg;
  try {
    pkg = JSON.parse(fs.readFileSync(path.join(contentDir, f), "utf8"));
  } catch (e) {
    problems.push(`${f}: не JSON (${e.message})`);
    continue;
  }
  const tag = pkg.target || f;
  const target = targets.find((t) => t.name === pkg.targetName || (pkg.targetSlug && t.slug === pkg.targetSlug));
  if (!target) { problems.push(`${tag}: target не найден в alternatives-targets.json`); continue; }
  if (!pkg.urlKey || !/^[a-z0-9-]{2,60}$/.test(pkg.urlKey)) { problems.push(`${tag}: urlKey некорректен (${pkg.urlKey})`); continue; }
  if (!Array.isArray(pkg.alternatives) || pkg.alternatives.length < 6 || pkg.alternatives.length > 12) {
    problems.push(`${tag}: alternatives должен быть 6..12 (сейчас ${Array.isArray(pkg.alternatives) ? pkg.alternatives.length : "нет"})`);
    continue;
  }
  const slugs = pkg.alternatives.map((a) => a.slug);
  if (new Set(slugs).size !== slugs.length) problems.push(`${tag}: дубликаты в alternatives`);
  for (const s of slugs) {
    const app = bySlug.get(s);
    if (!app) problems.push(`${tag}: alternatives содержит slug вне базы: ${s}`);
    else if (app.status === "discontinued") problems.push(`${tag}: alternatives содержит discontinued: ${s}`);
    else if (pkg.targetSlug && s === pkg.targetSlug) problems.push(`${tag}: альтернатива совпадает с целью: ${s}`);
  }
  for (const a of pkg.alternatives) {
    if (!a.blurb || a.blurb.trim().length < 60) problems.push(`${tag}: blurb для ${a.slug} короче 60 символов`);
    if (!a.bestFor || a.bestFor.trim().length < 15) problems.push(`${tag}: bestFor для ${a.slug} короче 15 символов`);
  }
  if (!pkg.title || pkg.title.length < 15 || pkg.title.length > 70) problems.push(`${tag}: title должен быть 15..70 символов`);
  if (!pkg.description || pkg.description.length < 70 || pkg.description.length > 170) problems.push(`${tag}: description должен быть 70..170 символов`);
  if (!pkg.intro || pkg.intro.trim().length < 200) problems.push(`${tag}: intro короче 200 символов`);
  if (pkg.faq !== undefined) {
    if (!Array.isArray(pkg.faq) || pkg.faq.length < 3 || pkg.faq.length > 6) problems.push(`${tag}: faq должен быть 3..6 вопросов`);
    else for (const item of pkg.faq) {
      if (!item.q || item.q.length < 15) problems.push(`${tag}: вопрос faq слишком короткий`);
      if (!item.a || item.a.length < 40) problems.push(`${tag}: ответ faq слишком короткий`);
    }
  }
  // onbalance обязан быть среди альтернатив «личных» целей
  const ob = bySlug.get("onbalance");
  const targetCard = pkg.targetSlug ? bySlug.get(pkg.targetSlug) : null;
  const personalTarget = (targetCard && ["budgeting", "personal-finance"].includes(targetCard.category || "")) || pkg.targetName === "Mint";
  if (ob && ob.status !== "discontinued" && personalTarget && !slugs.includes("onbalance")) {
    problems.push(`${tag}: цель — личные финансы/бюджетинг, onbalance (бесплатный офлайн-трекер) должен быть среди альтернатив на честном месте`);
  }
  if (problems.some((p) => p.startsWith(`${tag}:`))) continue;
  applied.push(tag);
  merged.push({
    urlKey: pkg.urlKey,
    targetSlug: pkg.targetSlug ?? null,
    targetName: pkg.targetName,
    title: pkg.title,
    description: pkg.description,
    intro: pkg.intro,
    alternatives: pkg.alternatives,
    faq: pkg.faq ?? [],
  });
}

fs.mkdirSync(sourcesDir, { recursive: true });
for (const f of files) {
  const pkg = JSON.parse(fs.readFileSync(path.join(contentDir, f), "utf8"));
  if (applied.includes(pkg.target) && Array.isArray(pkg.sources) && pkg.sources.length > 0) {
    fs.writeFileSync(path.join(sourcesDir, `${pkg.urlKey}.json`), JSON.stringify({ target: pkg.target, sources: pkg.sources }, null, 1), "utf8");
  }
}

fs.writeFileSync(path.join(root, "data-site", "alternatives.json"), JSON.stringify(merged, null, 1), "utf8");
const report = { packages: files.length, applied, problems };
fs.writeFileSync(path.join(root, "data-site", "alternatives-apply-report.json"), JSON.stringify(report, null, 2), "utf8");
console.log(JSON.stringify({ packages: files.length, applied: applied.length, problems: problems.length }));
for (const p of problems) console.error("PROBLEM: " + p);
if (problems.length > 0) process.exitCode = 1;
