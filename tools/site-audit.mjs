#!/usr/bin/env node
/**
 * site-audit.mjs — детерминированный аудит собранного сайта (site/dist).
 * Проверяет: количество страниц, title/meta description, JSON-LD,
 * целостность внутренних ссылок, наличие ожидаемых страниц
 * сравнений/топов/статей (по data-site/*.json).
 *
 * Код возврата: 0 — проблем нет; 1 — есть проблемы (список в stdout).
 * Предупреждения (warnings) не влияют на код возврата.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dist = path.join(root, "site", "dist");
const appsPath = path.join(root, "database", "apps.json");
const dataSite = path.join(root, "data-site");

const problems = [];
const warnings = [];

const CYR = /[\u0400-\u04FF]/;
const expectEnglish = fs.existsSync(path.join(dataSite, "expect-english.flag"));

if (!fs.existsSync(dist)) {
  console.error("site/dist отсутствует — сначала соберите сайт (npm run build в site/)");
  process.exit(1);
}

function readJson(p) {
  return JSON.parse(fs.readFileSync(p, "utf8").replace(/^\uFEFF/, ""));
}
function pagePath(rel) {
  return path.join(dist, rel.replace(/^\/+/, ""), "index.html");
}
function pageExists(rel) {
  return fs.existsSync(pagePath(rel));
}
function hasTitle(html) {
  return /<title>[^<]{3,}<\/title>/.test(html);
}
function metaDescription(html) {
  const m = html.match(/<meta name="description" content="([^"]*)"/);
  return m ? m[1] : "";
}
function hasJsonLd(html, type) {
  return html.includes(`"@type":"${type}"`) || html.includes(`"@type": "${type}"`);
}
function hasCanonical(html) {
  return /<link rel="canonical"/.test(html);
}

// --- 1. карточки приложений ---
const apps = readJson(appsPath);
const appDir = path.join(dist, "app");
const appPages = fs.existsSync(appDir)
  ? fs.readdirSync(appDir).filter((d) => fs.existsSync(path.join(appDir, d, "index.html")))
  : [];

if (appPages.length !== apps.length) {
  problems.push(`карточек приложений: ${appPages.length}, а в базе ${apps.length}`);
}

for (const app of apps) {
  const rel = `/app/${app.slug}`;
  if (!pageExists(rel)) {
    problems.push(`нет страницы ${rel}`);
    continue;
  }
  const html = fs.readFileSync(pagePath(rel), "utf8");
  if (!hasTitle(html)) problems.push(`${rel}: нет валидного <title>`);
  const desc = metaDescription(html);
  if (desc.length < 20) problems.push(`${rel}: пустая meta description`);
  else if (desc.length > 320) warnings.push(`${rel}: meta description длиннее 320 символов`);
  if (!hasJsonLd(html, "SoftwareApplication")) problems.push(`${rel}: нет JSON-LD SoftwareApplication`);
  if (!hasCanonical(html)) warnings.push(`${rel}: нет canonical`);
  if (expectEnglish && CYR.test(desc)) problems.push(`${rel}: meta description содержит кириллицу`);
}

// File checks below strip fragments. Verify that every field test can be reached
// from the comparison, and that each result still links back to the evidence.
const importTests = readJson(path.join(dataSite, "import-tests.json"));
const comparison = "/top/top-best-budgeting-apps/";
const table = pageExists(comparison) ? fs.readFileSync(pagePath(comparison), "utf8") : "";
if (!table.includes('id="statement-imports"')) problems.push("нет таблицы импорта выписок");
for (const [slug, test] of Object.entries(importTests)) {
  const url = `/app/${slug}/`;
  const card = pageExists(url) ? fs.readFileSync(pagePath(url), "utf8") : "";
  if (!card.includes('id="import-tests"') || !table.includes(`href="${url}#import-tests"`) ||
      !card.includes(`href="${comparison}#statement-imports"`)) {
    problems.push(`${slug}: нарушена связь между таблицей и тестами импорта`);
  }
  for (const run of test.runs) {
    if (run.cents.length !== 5 || !run.cents.every(Number.isSafeInteger) ||
        ![1, 5].includes(run.screens.length)) {
      problems.push(`${slug}: проверьте пять остатков и снимки для ${run.label}`);
    }
    for (const screen of run.screens) {
      if (!table.includes(`href="/field-tests/${slug}/${screen}"`)) {
        problems.push(`${slug}: нет ссылки на результат ${screen}`);
      }
    }
  }
}

// --- 2. страницы категорий ---
const cats = [...new Set(apps.map((a) => a.category || "unknown"))];
for (const c of cats) {
  const rel = `/category/${c}`;
  if (!pageExists(rel)) {
    problems.push(`нет страницы категории ${rel}`);
    continue;
  }
  const html = fs.readFileSync(pagePath(rel), "utf8");
  if (!hasTitle(html)) problems.push(`${rel}: нет валидного <title>`);
  if (metaDescription(html).length < 20) problems.push(`${rel}: пустая meta description`);
}

// --- 3. Проверка всех страниц, в том числе статей и альтернатив ---
if (!pageExists("/")) problems.push("нет главной страницы");
for (const file of fs.readdirSync(dist, { recursive: true })) {
  if (!file.endsWith(".html")) continue;
  const html = fs.readFileSync(path.join(dist, file), "utf8");
  const targets = new Set([...html.matchAll(/<(?:a|img|script)\b[^>]*\b(?:href|src)="(\/(?!\/)[^"?#]*)/g)].map((m) => m[1]));
  for (const target of targets) {
    const resolved = target.endsWith("/") ? pagePath(target) : path.join(dist, target);
    if (!fs.statSync(resolved, { throwIfNoEntry: false })?.isFile()) problems.push(`битая ссылка на «${file}»: ${target}`);
  }
}

// --- 4. ожидаемые страницы из data-site/*.json ---
function checkList(file, buildRel) {
  const p = path.join(dataSite, file);
  if (!fs.existsSync(p)) {
    warnings.push(`${file} не существует — этап ещё не собран`);
    return null;
  }
  const list = readJson(p);
  let found = 0;
  for (const item of list) {
    const rel = buildRel(item);
    if (!pageExists(rel)) problems.push(`нет страницы ${rel} (ожидается из ${file})`);
    else found += 1;
  }
  return { expected: list.length, found };
}

const compareStats = checkList("compare-pairs.json", (p) => `/compare/${p.aSlug}-vs-${p.bSlug}`);
const alternativeStats = checkList("alternatives.json", (a) => `/alternatives/${a.urlKey}`);
const topStats = checkList("tops.json", (t) => `/top/${t.slug}`);
const expectArticles = fs.existsSync(path.join(dataSite, "expect-articles.flag"));
const articleStats = expectArticles
  ? checkList("articles.json", (a) => `/articles/${a.slug}`)
  : null;
if (!expectArticles) warnings.push("articles: проверка отключена (нет expect-articles.flag)");

// --- 4b. английская версия: кириллица в именах, описаниях и статьях ---
if (expectEnglish) {
  for (const app of apps) {
    if (CYR.test(app.name || "")) problems.push(`${app.slug}: name содержит кириллицу`);
    if (CYR.test(app.descriptionShort || "")) problems.push(`${app.slug}: descriptionShort всё ещё на кириллице`);
    if (CYR.test(app.descriptionLong || "")) problems.push(`${app.slug}: descriptionLong всё ещё на кириллице`);
  }
  const artDir = path.join(root, "site", "src", "content", "articles");
  if (fs.existsSync(artDir)) {
    for (const f of fs.readdirSync(artDir).filter((x) => x.endsWith(".md"))) {
      const t = fs.readFileSync(path.join(artDir, f), "utf8");
      if (CYR.test(t)) problems.push(`статья ${f}: содержит кириллицу`);
    }
  }
}

// --- 5. placeholder-домен ---
const astroConfig = fs.readFileSync(path.join(root, "site", "astro.config.mjs"), "utf8");
if (astroConfig.includes("example.com")) warnings.push("в astro.config.mjs placeholder-домен — замените перед публикацией");

// --- итог ---
const summary = {
  appPages: appPages.length,
  expectedApps: apps.length,
  categories: cats.length,
  compare: compareStats,
  top: topStats,
  alternatives: alternativeStats,
  articles: articleStats,
  problems,
  warnings,
};
fs.writeFileSync(path.join(root, "site-audit-report.json"), JSON.stringify(summary, null, 2), "utf8");
console.log(JSON.stringify({
  problems: problems.length,
  warnings: warnings.length,
  appPages: appPages.length,
  compare: compareStats,
  top: topStats,
  alternatives: alternativeStats,
  articles: articleStats,
}));
for (const p of problems) console.error("PROBLEM: " + p);
if (problems.length > 0) process.exitCode = 1;
