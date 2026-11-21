#!/usr/bin/env node
// Добавляет 6 базовых записей в data-site/tops.json для фичевых пакетов,
// которые apply-tops-content.mjs не мог влить («slug не найден в tops.json»).
// Поля берутся из самих пакетов (единственный источник истины); apply при
// следующем прогоне перезапишет их теми же значениями. Существующие записи
// не трогаются. Формат записи — как у apply (JSON.stringify(tops, null, 1)).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const topsPath = path.join(root, "data-site", "tops.json");
const tops = JSON.parse(fs.readFileSync(topsPath, "utf8"));

const CATEGORY = {
  "top-best-multiuser-finance-apps": "personal-finance",
  "top-best-cashflow-forecast-apps": "corporate-finance",
  "top-best-bill-reminder-apps": "personal-finance",
  "top-best-ai-finance-assistants": "personal-finance",
  "top-best-retirement-planning-apps": "personal-finance",
  "top-best-credit-score-apps": "personal-finance",
};

for (const slug of Object.keys(CATEGORY)) {
  if (tops.some((t) => t.slug === slug)) {
    console.log(`${slug}: уже есть в tops.json — пропуск`);
    continue;
  }
  const pkg = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops-content", `${slug}.json`), "utf8"));
  const criteria = { features: pkg.criteriaFeatures || [] };
  if (pkg.pricingModel) criteria.pricingModel = pkg.pricingModel;
  if (pkg.criteriaCategory) criteria.category = pkg.criteriaCategory;
  const entry = {
    slug,
    title: pkg.title,
    description: pkg.description,
    category: CATEGORY[slug],
    criteria,
    why: pkg.why,
    intro: pkg.intro,
    order: pkg.order,
    top3: pkg.top3,
    ...(pkg.faq ? { faq: pkg.faq } : {}),
    ...(pkg.lastUpdated ? { lastUpdated: pkg.lastUpdated } : {}),
    ...(pkg.datePublished ? { datePublished: pkg.datePublished } : {}),
  };
  tops.push(entry);
  console.log(`${slug}: запись добавлена`);
}

fs.writeFileSync(topsPath, JSON.stringify(tops, null, 1), "utf8");
console.log(`tops.json: теперь ${tops.length} записей`);
