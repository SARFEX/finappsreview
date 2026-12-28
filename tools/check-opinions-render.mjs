#!/usr/bin/env node
/**
 * check-opinions-render.mjs — проверка РЕНДЕРА блока «What users say»
 * на страницах приложений (site/dist/app/<slug>/index.html) для каждого
 * slug из data-site/opinions/. Сверяет запечённый HTML с данными:
 *  - блок «What users say» присутствует;
 *  - quote-card count == min(opinions, 6);
 *  - сторонние отзывы не помечены как собственные Review/AggregateRating;
 *  - все ссылки в pc-src/q-open — https и существуют в opinions.url;
 * Отчёт: data-site/opinions-render-report.json. Exit 1 при проблемах.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dir = path.join(root, "data-site", "opinions");
const files = fs.readdirSync(dir).filter((f) => f.endsWith(".json"));
const problems = [];
let checked = 0, totalQuotes = 0;

for (const f of files) {
  const tag = f.replace(".json", "");
  const pkg = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
  const htmlPath = path.join(root, "site", "dist", "app", tag, "index.html");
  if (!fs.existsSync(htmlPath)) { problems.push(`${tag}: страницы нет в dist`); continue; }
  const html = fs.readFileSync(htmlPath, "utf8");
  checked += 1;
  const secStart = html.indexOf('class="section users-say"');
  const secEnd = html.indexOf('class="muted users-note"', secStart);
  if (secStart < 0 || secEnd < 0) { problems.push(`${tag}: блок users-say не найден в HTML`); continue; }
  const section = html.slice(secStart, secEnd);
  if (!section.includes("What users say")) problems.push(`${tag}: нет заголовка What users say`);
  const expectQuotes = Math.min(pkg.opinions.length, 6);
  const gotQuotes = (section.match(/class="quote-card/g) || []).length;
  if (gotQuotes !== expectQuotes) problems.push(`${tag}: quote-card ${gotQuotes}, ожидалось ${expectQuotes}`);
  if (/"(?:review|aggregateRating)"\s*:/.test(html)) problems.push(`${tag}: внешние отзывы или рейтинги в JSON-LD`);
  // ссылки внутри блока: все https и присутствуют в данных этого приложения
  const urlSet = new Set(pkg.opinions.map((o) => o.url));
  const hrefs = [...section.matchAll(/href="(https:[^"]+)"/g)].map((m) => m[1].replaceAll('&amp;', '&'));
  for (const u of new Set(hrefs)) {
    if (!urlSet.has(u)) problems.push(`${tag}: ссылка в блоке не из opinions: ${u}`);
  }
  totalQuotes += gotQuotes;
}

const report = { apps: files.length, checked, totalQuotes, problems };
fs.writeFileSync(path.join(root, "data-site", "opinions-render-report.json"), JSON.stringify(report, null, 2), "utf8");
console.log(JSON.stringify({ apps: files.length, checked, totalQuotes, problems: problems.length }));
for (const p of problems.slice(0, 20)) console.error("PROBLEM: " + p);
if (problems.length > 0) process.exitCode = 1;
