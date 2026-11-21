#!/usr/bin/env node
/**
 * build-compare-groups.mjs — строит полные группы попарных сравнений внутри
 * каждого топа: список приложений группы (order + подошедшие по критериям,
 * живые), все уникальные пары (a<b), которых ещё нет в compare-pairs.json.
 * Пишет data-site/compare-groups.json с мини-карточками участников группы,
 * чтобы кураторы писали тексты по фактам из одного файла.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
// лимит участников группы для попарных сравнений: только топ-N рейтинга
// (0 = все). Топ-5 — зона реального поискового интента, остальное — thin content.
const LIMIT = Number(process.argv[2] || 5);
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const pairs = JSON.parse(fs.readFileSync(path.join(root, "data-site", "compare-pairs.json"), "utf8"));
const bySlug = new Map(apps.map((a) => [a.slug, a]));
const existing = new Set(pairs.map((p) => [p.aSlug, p.bSlug].sort().join("|")));

const miniCard = (a) => ({
  slug: a.slug,
  name: a.name,
  category: a.category || "unknown",
  pricingModel: a.pricingModel,
  priceDetails: a.priceDetails || null,
  platforms: a.platforms || [],
  features: a.features || [],
  openSource: a.openSource,
  appStoreRating: a.appStoreRating ?? null,
  yearLatestRelease: a.yearLatestRelease ?? null,
  descriptionShort: a.descriptionShort || "",
});

const topCriteria = (top, app) => {
  const f = top.criteria.features || [];
  if (f.some((x) => !(Array.isArray(app.features) && app.features.includes(x)))) return false;
  if (top.criteria.pricingModel && app.pricingModel !== top.criteria.pricingModel) return false;
  if (top.criteria.category && app.category !== top.criteria.category) return false;
  return true;
};

const groups = [];
let newPairs = 0;
for (const t of tops) {
  const groupApps = apps.filter((a) => a.status !== "discontinued" && topCriteria(t, a));
  const slugs = new Set([
    ...(t.order || []).filter((s) => bySlug.has(s) && bySlug.get(s).status !== "discontinued"),
    ...groupApps.map((a) => a.slug),
  ]);
  const list = [...slugs].slice(0, LIMIT > 0 ? LIMIT : slugs.size);
  const cards = list.map((s) => miniCard(bySlug.get(s)));
  const cardBySlug = new Map(cards.map((c) => [c.slug, c]));
  const groupPairs = [];
  for (let i = 0; i < list.length; i++) {
    for (let j = i + 1; j < list.length; j++) {
      const [a, b] = [list[i], list[j]].sort();
      if (existing.has(`${a}|${b}`)) continue;
      groupPairs.push({ a, b });
      newPairs += 1;
    }
  }
  groups.push({ top: t.slug, groupSize: list.length, cards, pairs: groupPairs, cardBySlug: undefined });
  // cardBySlug не сериализуем — убираем
  delete groups[groups.length - 1].cardBySlug;
  void cardBySlug;
}

fs.writeFileSync(path.join(root, "data-site", "compare-groups.json"), JSON.stringify(groups, null, 1), "utf8");
console.log(JSON.stringify({ tops: groups.length, newPairs, totalAfter: pairs.length + newPairs }));
