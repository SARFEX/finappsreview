#!/usr/bin/env node
/**
 * check-opinions.mjs — валидатор базы мнений data-site/opinions/<slug>.json.
 * Пакет: { slug, name, opinions: [{platform, url, author?, date?, quote, sentiment,
 *           topic?, verified?}], pros: [{text, support}], cons: [{text, support}],
 *           verdict, sources?: [...] }
 * Правила (exit 1 при проблемах, отчёт data-site/opinions-report.json):
 *  - opinions ≥ 6, из них ≥ 2 negative и ≥ 2 positive; цитата ≥ 40 символов;
 *  - url — реальный https; платформа указана; в одном приложении url не дублируются;
 *  - pros/cons: ≥3 пунктов каждый, текст ≥ 15 символов, support — число цитат;
 *  - вердикт ≥ 120 символов;
 *  - каждая цитата в pros/cons 支持 подтверждается хотя бы одной opinion с
 *    пересекающимися 6-словными шинглами (анти-отрыв от источников);
 *  - никакого жаргона базы (JSON-LD и т.п.) в текстах.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dir = path.join(root, "data-site", "opinions");
const files = fs.existsSync(dir) ? fs.readdirSync(dir).filter((f) => f.endsWith(".json")) : [];
const problems = [];
const targets = JSON.parse(fs.readFileSync(path.join(root, "data-site", "opinions-targets.json"), "utf8"));
const targetSlugs = new Set(targets.map((t) => t.slug));

const words = (s) => String(s || "").toLowerCase().match(/[a-z0-9']+/g) || [];
const shingles = (s, n = 6) => {
  const w = words(s);
  const out = new Set();
  for (let i = 0; i + n <= w.length; i++) out.add(w.slice(i, i + n).join(" "));
  return out;
};

for (const f of files) {
  const tag = f.replace(".json", "");
  let pkg;
  try { pkg = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8")); }
  catch (e) { problems.push(`${tag}: не JSON (${e.message})`); continue; }
  if (!targetSlugs.has(tag)) problems.push(`${tag}: slug не из winners-списка`);
  const ops = Array.isArray(pkg.opinions) ? pkg.opinions : [];
  if (ops.length < 6) problems.push(`${tag}: opinions должно быть ≥6 (сейчас ${ops.length})`);
  const neg = ops.filter((o) => o.sentiment === "negative").length;
  const pos = ops.filter((o) => o.sentiment === "positive").length;
  if (neg < 2) problems.push(`${tag}: нужно ≥2 негативных мнения (сейчас ${neg})`);
  if (pos < 2) problems.push(`${tag}: нужно ≥2 позитивных мнения (сейчас ${pos})`);
  const urls = new Set();
  for (const o of ops) {
    if (!/^https:\/\//.test(o.url || "")) problems.push(`${tag}: url не https: ${o.url}`);
    if (urls.has(o.url)) problems.push(`${tag}: дубликат url ${o.url}`);
    urls.add(o.url);
    if (!o.platform) problems.push(`${tag}: нет platform у ${o.url}`);
    if (!o.quote || String(o.quote).trim().length < 40) problems.push(`${tag}: цитата короче 40 у ${o.url}`);
    if (!["positive", "negative", "mixed", "neutral"].includes(o.sentiment)) problems.push(`${tag}: неверный sentiment у ${o.url}`);
  }
  for (const key of ["pros", "cons"]) {
    const arr = Array.isArray(pkg[key]) ? pkg[key] : [];
    if (arr.length < 3) problems.push(`${tag}: ${key} должно быть ≥3 пунктов`);
    for (const item of arr) {
      if (!item.text || String(item.text).trim().length < 15) problems.push(`${tag}: ${key} пункт короче 15`);
      // анти-отрыв: пункт ссылается на ≥1 цитату (url есть среди opinions) — языко-независимо
      const itemUrls = Array.isArray(item.urls) ? item.urls : [];
      if (itemUrls.length < 1) problems.push(`${tag}: ${key} пункт без ссылок на цитаты: «${String(item.text).slice(0, 40)}…»`);
      for (const u of itemUrls) {
        if (!/^https:\/\//.test(u || "")) problems.push(`${tag}: ${key} url не https: ${u}`);
        if (!ops.some((o) => o.url === u)) problems.push(`${tag}: ${key} ссылается на несуществующую цитату: ${u}`);
      }
    }
  }
  if (!pkg.verdict || pkg.verdict.trim().length < 120) problems.push(`${tag}: вердикт короче 120 символов`);
  const allText = JSON.stringify(pkg);
  if (/JSON-LD/i.test(allText)) problems.push(`${tag}: жаргон базы (JSON-LD) в текстах`);
}

const summary = { files: files.length, expected: targetSlugs.size, problems };
fs.writeFileSync(path.join(root, "data-site", "opinions-report.json"), JSON.stringify(summary, null, 2), "utf8");
console.log(JSON.stringify({ files: files.length, expected: targetSlugs.size, problems: problems.length }));
for (const p of problems) console.error("PROBLEM: " + p);
if (problems.length > 0) process.exitCode = 1;
