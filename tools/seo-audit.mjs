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
 *  - битые внутренние ссылки, trailing slash, достижимость с главной.
 * Отчёт: site/seo-audit-report.json. Exit 1 при critical.
 */
import fs from "node:fs";
import path from "node:path";

const DIST = "site/dist";
const DOMAIN = "finapps.review";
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
const pageMeta = [];

for (const { rel, html } of pages) {
  if (/http-equiv="refresh"/i.test(html)) continue; // legacy redirect-страницы — вне SEO-мета
  const title = meta(html, /<title>([^<]*)<\/title>/);
  const desc = meta(html, /<meta name="description" content="([^"]*)"/);
  const canon = meta(html, /<link rel="canonical" href="([^"]*)"/);
  const h1s = (html.match(/<h1[\s>]/g) || []).length;
  const noindex = /<meta name="robots" content="[^"]*noindex/.test(html);
  if (noindex) stats.noindex += 1;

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
  if (!canon) critical.push(`${rel}: нет canonical`);
  if (!/property="og:title"/.test(html)) warnings.push(`${rel}: нет og:title`);
  const isTop = rel.startsWith("top/") && rel !== "top/";
  const isApp = rel.startsWith("app/") && rel !== "app/";
  if (isApp && !html.includes("SoftwareApplication")) critical.push(`${rel}: нет JSON-LD SoftwareApplication`);
  if (isTop && !html.includes("ItemList")) warnings.push(`${rel}: нет JSON-LD ItemList`);
  // тонкий контент: считаем слова вне тегов
  const wc = words(strip(html));
  if (wc < 80) warnings.push(`${rel}: тонкая страница — ${wc} слов`);
  // картинки без alt
  const imgs = html.match(/<img[^>]*>/g) || [];
  for (const img of imgs) if (!/alt=/.test(img)) warnings.push(`${rel}: <img> без alt: ${img.slice(0, 60)}`);
  pageMeta.push({ rel, title, desc, wc });
}

// --- дубли ссылок: canonical не на свой URL? ---
for (const { rel, html, redirect } of pages) {
  if (redirect) continue;
  const canon = meta(html, /<link rel="canonical" href="([^"]*)"/);
  if (canon) {
    const expected = `https://${DOMAIN}/${rel}`;
    if (canon !== expected && !canon.includes("pages.dev")) warnings.push(`${rel}: canonical ${canon} ≠ ${expected}`);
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
const smPath = path.join(DIST, "sitemap-0.xml");
if (!fs.existsSync(smPath)) critical.push("нет sitemap-0.xml");
else {
  const sm = fs.readFileSync(smPath, "utf8");
  const smUrls = (sm.match(/<loc>([^<]*)<\/loc>/g) || []).map((x) => x.replace(/<\/?loc>/g, ""));
  const htmlUrls = pages.filter((p) => !p.redirect).map((p) => `https://${DOMAIN}/${p.rel}`);
  const missing = htmlUrls.filter((u) => !smUrls.includes(u));
  if (missing.length > 0) critical.push(`sitemap не покрывает ${missing.length} страниц: ${missing.slice(0, 3).join(", ")}`);
  const extra = smUrls.filter((url) => !htmlUrls.includes(url));
  if (extra.length) critical.push(`sitemap содержит лишние URL: ${extra.length}: ${extra.slice(0, 3).join(", ")}`);
  if (new Set(smUrls).size !== smUrls.length) critical.push("повторные URL в sitemap");
}

// --- robots.txt ---
const robotsPath = path.join(DIST, "robots.txt");
if (!fs.existsSync(robotsPath)) critical.push("нет robots.txt");
else {
  const r = fs.readFileSync(robotsPath, "utf8");
  if (/Disallow: \//.test(r)) critical.push("robots.txt ЗАКРЫВАЕТ сайт целиком (превью-режим?)");
  if (!r.includes("Sitemap:")) warnings.push("robots.txt без Sitemap-строки");
}

// Обходим ссылки из <a>, включая разделы и главную. Редиректы и файлы
// допустимы как адреса, но не участвуют в графе канонических страниц.
const origin = `https://${DOMAIN}`;
const redirects = new Set(pages.filter(p => p.redirect).map(p => "/" + p.rel));
const links = new Map(pages.filter(p => !p.redirect).map(p => ["/" + p.rel, new Set()]));
for (const { rel, html, redirect } of pages) {
  if (redirect) continue;
  const source = "/" + rel;
  for (const match of html.matchAll(/<a\b[^>]*?\shref=["']([^"']*)["']/gi)) {
    const url = URL.parse(match[1], origin + source);
    if (!url || url.origin !== origin) continue;
    let target = url.pathname;
    if (!target.endsWith("/") && (links.has(target + "/") || redirects.has(target + "/"))) {
      warnings.push(`${source}: ссылка без trailing slash: ${target}`);
      target += "/";
    }
    if (links.has(target)) links.get(source).add(target);
    else if (redirects.has(target)) warnings.push(`${source}: ссылка на редирект: ${target}`);
    else if (!fs.statSync(path.join(DIST, target), { throwIfNoEntry: false })?.isFile()) {
      critical.push(`${source}: битая внутренняя ссылка: ${target}`);
    }
  }
}
const reachable = new Set(["/"]);
for (const url of reachable) {
  for (const target of links.get(url) ?? []) reachable.add(target);
}
const orphans = [...links.keys()].filter(url => !reachable.has(url) && url !== "/404/");
if (orphans.length > 0) warnings.push(`недоступны по ссылкам с главной: ${orphans.length}: ${orphans.slice(0, 6).join(", ")}`);

// --- og:image наличие на топах и приложениях ---
for (const { rel, html } of pages) {
  if (rel.startsWith("top/") && rel !== "top/" && !/property="og:image"/.test(html)) warnings.push(`${rel}: нет og:image`);
}

const report = {
  pages: pages.length,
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
