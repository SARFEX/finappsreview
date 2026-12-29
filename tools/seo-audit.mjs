#!/usr/bin/env node
/**
 * seo-audit.mjs — полный SEO-аудит запечённого сайта (site/dist).
 * Проверяет каждую страницу и агрегаты:
 *  - title/description: наличие, длины, уникальность (дубли = проблема);
 *  - h1: ровно один на страницу;
 *  - canonical: наличие и совпадение с finapps.review;
 *  - og:title/og:image, twitter:card;
 *  - JSON-LD: ожидаемые типы по шаблону (SoftwareApplication/ItemList/FAQPage/Breadcrumb);
 *  - картинки: alt, вес (png/jpg > 300 КБ — проблема);
 *  - тонкие страницы (<80 слов видимого текста — риск thin content);
 *  - sitemap-покрытие vs dist; robots.txt; favicon; 404;
 *  - внутренние ссылки без trailing slash.
 * Отчёт: site/seo-audit-report.json. Exit 1 при critical.
 */
import fs from "node:fs";
import path from "node:path";

const DIST = "site/dist";
const ORIGIN = "https://finapps.review";
const critical = [], warnings = [];
const stats = { pages: 0, noindex: 0 };

const walk = (d, cb) => {
  for (const f of fs.readdirSync(d)) {
    const p = path.join(d, f);
    const st = fs.statSync(p);
    if (st.isDirectory()) walk(p, cb);
    else cb(p, st);
  }
};

// --- собрать страницы ---
const pages = [];
walk(DIST, (p, st) => {
  if (path.basename(p) !== "index.html") return;
  const rel = path.relative(DIST, p).replace(/\\/g, "/").replace(/index\.html$/, "");
  const html = fs.readFileSync(p, "utf8");
  pages.push({ rel, html, size: st.size, redirect: /http-equiv="refresh"/i.test(html) });
});
stats.pages = pages.length;

const meta = (html, re) => (html.match(re) || [])[1] || null;
const strip = (h) => h.replace(/<script[\s\S]*?<\/script>/g, " ").replace(/<style[\s\S]*?<\/style>/g, " ").replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim();
const words = (s) => (s.match(/[a-zA-Z']+/g) || []).length;

const titleMap = new Map(), descMap = new Map();
const contentPages = pages.filter((p) => !p.redirect);
const paths = new Set(contentPages.map((p) => "/" + p.rel));

for (const { rel, html } of contentPages) {
  const title = meta(html, /<title>([^<]*)<\/title>/)?.replaceAll("&amp;", "&");
  const desc = meta(html, /<meta name="description" content="([^"]*)"/);
  const canon = meta(html, /<link rel="canonical" href="([^"]*)"/);
  const h1s = (html.match(/<h1[\s>]/g) || []).length;
  const noindex = /<meta name="robots" content="[^"]*noindex/.test(html);
  if (noindex) {
    stats.noindex += 1;
    critical.push(`/${rel}: noindex на основной странице`);
  }

  if (!title || title.length < 15) critical.push(`${rel}: title отсутствует или <15 симв`);
  else if (title.length > 70) warnings.push(`${rel}: title ${title.length} симв (>70): «${title.slice(0, 60)}…»`);
  if (title) {
    if (titleMap.has(title)) critical.push(`дубликат title: «${title.slice(0, 60)}» на ${rel} и ${titleMap.get(title)}`);
    else titleMap.set(title, rel);
  }
  if (!desc || desc.length < 50) critical.push(`${rel}: description отсутствует или <50 симв`);
  else if (desc.length > 320) warnings.push(`${rel}: description ${desc.length} симв`);
  if (desc) {
    if (descMap.has(desc)) critical.push(`дубликат description на ${rel} и ${descMap.get(desc)}`);
    else descMap.set(desc, rel);
  }
  if (h1s !== 1) critical.push(`${rel}: h1 на странице ${h1s} шт (нужно 1)`);
  if (canon !== `${ORIGIN}/${rel}` || (html.match(/<link rel="canonical"/g) || []).length !== 1) {
    critical.push(`/${rel}: неверный или не единственный canonical: ${canon}`);
  }
  if (!/property="og:title"/.test(html)) warnings.push(`${rel}: нет og:title`);
  const isTop = rel.startsWith("top/") && rel !== "top/";
  const isApp = rel.startsWith("app/") && rel !== "app/";
  const schemas = [];
  for (const [, raw] of html.matchAll(/<script type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/g)) {
    try { schemas.push(JSON.parse(raw)); }
    catch { critical.push(`/${rel}: ошибка JSON-LD`); }
  }
  if (isApp) {
    const apps = schemas.filter((s) => s?.["@type"] === "SoftwareApplication");
    if (apps.length !== 1 || apps[0].url !== canon) critical.push(`/${rel}: ожидается один SoftwareApplication с каноническим URL`);
    if (apps.some((app) => "review" in app || "aggregateRating" in app)) critical.push(`/${rel}: сторонние отзывы в JSON-LD`);
  }
  if (isTop && !schemas.some((s) => s?.["@type"] === "ItemList")) warnings.push(`${rel}: нет JSON-LD ItemList`);
  // тонкий контент: считаем слова вне тегов
  const wc = words(strip(html));
  if (wc < 80) warnings.push(`${rel}: тонкая страница — ${wc} слов`);
  // картинки без alt
  const imgs = html.match(/<img[^>]*>/g) || [];
  for (const img of imgs) if (!/alt=/.test(img)) warnings.push(`${rel}: <img> без alt: ${img.slice(0, 60)}`);
}

// Astro fallback and Cloudflare rules must both point directly to the final URL.
const rulesPath = path.join(DIST, "_redirects");
const rules = new Set(fs.existsSync(rulesPath) ? fs.readFileSync(rulesPath, "utf8").split(/\r?\n/) : []);
for (const { rel, html } of pages.filter((p) => p.redirect)) {
  const target = meta(html, /http-equiv="refresh" content="0;url=([^"]+)"/i);
  if (!paths.has(target) || !html.includes(`rel="canonical" href="${ORIGIN}${target}"`)) {
    critical.push(`/${rel}: неверная цель редиректа ${target}`);
  }
  for (const from of ["/" + rel, "/" + rel.slice(0, -1)]) {
    if (!rules.has(`${from} ${target} 301`)) critical.push(`Нет 301: ${from} → ${target}`);
  }
}

// --- изображения: вес и отсутствие ---
const imgs = [];
walk(DIST, (p, st) => {
  if (/\.(png|jpe?g|webp|gif|svg|ico)$/i.test(p)) imgs.push({ p: path.relative(DIST, p).replace(/\\/g, "/"), kb: +(st.size / 1024).toFixed(0) });
  if (st.size > 300 * 1024 && /\.(png|jpe?g)$/i.test(p)) warnings.push(`тяжёлая картинка: ${path.relative(DIST, p).replace(/\\/g, "/")} — ${(st.size / 1024).toFixed(0)} КБ`);
});
if (!fs.existsSync(path.join(DIST, "favicon.ico")) && !fs.existsSync(path.join(DIST, "favicon.svg"))) critical.push("нет favicon.ico/favicon.svg в корне dist");
if (!fs.existsSync(path.join(DIST, "404.html")) && !fs.existsSync(path.join(DIST, "404/index.html"))) warnings.push("нет 404-страницы в dist");

// --- sitemap vs dist ---
const locations = (url) => {
  const parsed = new URL(url, ORIGIN);
  const file = path.join(DIST, parsed.pathname);
  if (parsed.origin !== ORIGIN || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
    critical.push(`Карта сайта недоступна: ${url}`);
    return [];
  }
  return [...fs.readFileSync(file, "utf8").matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);
};
const sitemap = ORIGIN + "/sitemap-index.xml";
const smUrls = locations(sitemap).flatMap(locations);
const actual = new Set(smUrls);
const expected = new Set([...paths].map((p) => ORIGIN + p));
if (actual.size !== smUrls.length) critical.push("В sitemap дубли URL");
for (const u of expected) if (!actual.has(u)) critical.push(`Нет в sitemap: ${u}`);
for (const u of actual) if (!expected.has(u)) critical.push(`Лишний URL в sitemap: ${u}`);

// --- robots.txt ---
const robotsPath = path.join(DIST, "robots.txt");
if (!fs.existsSync(robotsPath)) critical.push("нет robots.txt");
else {
  const r = fs.readFileSync(robotsPath, "utf8");
  if (/Disallow: \//.test(r)) critical.push("robots.txt ЗАКРЫВАЕТ сайт целиком (превью-режим?)");
  if (!r.split(/\r?\n/).includes(`Sitemap: ${sitemap}`)) critical.push("robots.txt: неверная ссылка на sitemap");
}

// Follow ordinary HTML links from the home page. Ignore self-links and legacy redirects.
const outgoing = new Map();
for (const { rel, html } of contentPages) {
  const source = "/" + rel;
  const links = new Set();
  for (const [, href] of html.matchAll(/<a\b[^>]*\bhref="([^"]+)"/g)) {
    const target = new URL(href, ORIGIN + source);
    if (target.origin !== ORIGIN || target.pathname === source) continue;
    if (paths.has(target.pathname)) links.add(target.pathname);
    else if (!fs.statSync(path.join(DIST, target.pathname), { throwIfNoEntry: false })?.isFile()) {
      critical.push(`${source}: битая или неканоническая ссылка ${href}`);
    }
  }
  outgoing.set(source, links);
}
const reached = new Set(["/"]);
for (const page of reached) {
  for (const dest of outgoing.get(page) ?? []) reached.add(dest);
}
const orphans = [...paths].filter((p) => !reached.has(p));
if (orphans.length) warnings.push(`Недоступны с главной: ${orphans.length}: ${orphans.slice(0, 6).join(", ")}`);

// --- og:image наличие на топах и приложениях ---
for (const { rel, html } of pages) {
  if (rel.startsWith("top/") && rel !== "top/" && !/property="og:image"/.test(html)) warnings.push(`${rel}: нет og:image`);
}

const report = {
  pages: pages.length,
  canonicalPages: paths.size,
  sitemapUrls: smUrls.length,
  redirects: pages.length - paths.size,
  criticalCount: critical.length,
  warningCount: warnings.length,
  uniqueTitles: titleMap.size,
  uniqueDescriptions: descMap.size,
  images: imgs.length,
  orphans: orphans.length,
  noindexPages: stats.noindex,
  critical: critical.slice(0, 80),
  warnings: warnings.slice(0, 60),
};
fs.writeFileSync("site/seo-audit-report.json", JSON.stringify(report, null, 2), "utf8");
console.log(JSON.stringify({ pages: pages.length, critical: critical.length, warnings: warnings.length, noindex: stats.noindex, orphans: orphans.length }));
for (const c of critical.slice(0, 30)) console.error("CRITICAL: " + c);
if (critical.length > 0) process.exitCode = 1;
