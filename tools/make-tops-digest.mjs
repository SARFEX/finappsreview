#!/usr/bin/env node
/**
 * make-tops-digest.mjs — компактные дайджесты базы для агентов-кураторов топов.
 * Пишет data-site/digest/<category>.json (все активные приложения категории
 * с полями, нужными для ранжирования) и data-site/digest/all-index.json
 * (однострочник slug|name|category|pricingModel по всей базе — для поиска
 * slug по имени кандидата из внешних статей).
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const outDir = path.join(root, "data-site", "digest");
fs.mkdirSync(outDir, { recursive: true });
for (const f of fs.readdirSync(outDir)) fs.rmSync(path.join(outDir, f));

const card = (a) => ({
  slug: a.slug,
  name: a.name,
  category: a.category || "unknown",
  pricingModel: a.pricingModel,
  priceDetails: a.priceDetails || null,
  platforms: a.platforms || [],
  features: a.features || [],
  openSource: a.openSource,
  status: a.status,
  appStoreRating: a.appStoreRating ?? null,
  googlePlayRating: a.googlePlayRating ?? null,
  ratingsCount: a.ratingsCount ?? null,
  yearLatestRelease: a.yearLatestRelease ?? null,
  descriptionShort: a.descriptionShort || "",
});

const active = apps.filter((a) => a.status !== "discontinued");
const byCat = new Map();
for (const a of active) {
  const c = a.category || "unknown";
  if (!byCat.has(c)) byCat.set(c, []);
  byCat.get(c).push(card(a));
}
for (const [c, list] of byCat) {
  fs.writeFileSync(path.join(outDir, `${c}.json`), JSON.stringify(list, null, 1), "utf8");
}
const index = active.map((a) => ({ slug: a.slug, name: a.name, category: a.category || "unknown", pricingModel: a.pricingModel }));
fs.writeFileSync(path.join(outDir, "all-index.json"), JSON.stringify(index, null, 0), "utf8");
console.log(JSON.stringify({ categories: byCat.size, active: active.length, onbalanceIn: byCat.get("personal-finance")?.some((a) => a.slug === "onbalance") }));
