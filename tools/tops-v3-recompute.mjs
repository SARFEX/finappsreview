#!/usr/bin/env node
/**
 * tops-v3-recompute.mjs — воспроизводит формулу скоринга страницы топа
 * (site/src/pages/top/[slug].astro) и проверяет, что editorial order
 * совпадает с порядком по Total (tie-break: UX desc, затем purpose desc).
 * Использование: node tools/tops-v3-recompute.mjs [slug ...]  (без аргументов — все топы)
 * Выход: таблица по каждому топу + problems (расхождения order ↔ формула).
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const bySlug = new Map(apps.map((a) => [a.slug, a]));
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));

const PRICE_SCORE = { free: 15, freemium: 11, "open-core": 10, onetime: 9, subscription: 6, "free-trial": 5, unknown: 0 };
const platformScore = (p) => {
  const n = Array.isArray(p) ? new Set(p).size : 0;
  return n >= 5 ? 10 : ({ 1: 3, 2: 5, 3: 7, 4: 9 }[n] ?? 0);
};
const uxBaseScore = (a) => {
  const r = [a.appStoreRating, a.googlePlayRating].filter((x) => typeof x === "number");
  if (r.length === 0) return 8;
  const avg = r.reduce((x, y) => x + y, 0) / r.length;
  const base = avg >= 4.8 ? 18 : avg >= 4.5 ? 15 : avg >= 4.0 ? 10 : avg >= 3.5 ? 6 : 2;
  const c = a.ratingsCount ?? 0;
  return c > 0 && c < 500 ? Math.round((base + 8) / 2) : base;
};
const privacyScore = (a) => {
  let s = 0;
  if (a.openSource) s += 1.5;
  if (a.e2eEncryption === "yes") s += 1.5;
  if (a.dataExport === "yes") s += 1;
  if (Array.isArray(a.features) && a.features.includes("offlineMode")) s += 1;
  return Math.round(s * 10) / 10;
};
const livenessScore = (a) => {
  const y = a.yearLatestRelease;
  if (typeof y !== "number") return 5;
  if (y >= 2026) return 10;
  if (y === 2025) return 7;
  if (y === 2024) return 4;
  return 2;
};
const purposeScore = (a, criteria) => {
  const feats = Array.isArray(a.features) ? a.features : [];
  const mand = Array.isArray(criteria.features) ? criteria.features : [];
  const depth = Array.isArray(criteria.depthFeatures) ? criteria.depthFeatures : [];
  const mcov = mand.length === 0 ? 1 : mand.filter((f) => feats.includes(f)).length / mand.length;
  if (depth.length === 0) return Math.round(40 * mcov);
  const dcov = depth.filter((f) => feats.includes(f)).length / depth.length;
  return Math.round(40 * (0.7 * mcov + 0.3 * dcov));
};

function loadUx(slug) {
  try {
    const p = path.join(root, "data-site", "tops-v3-ux", `${slug}.json`);
    const d = JSON.parse(fs.readFileSync(p, "utf8"));
    const m = {};
    for (const a of d.apps ?? []) if (typeof a.uxScore === "number") m[a.slug] = a.uxScore;
    return m;
  } catch {
    return {};
  }
}

const argv = process.argv.slice(2);
const targets = argv.length > 0 ? tops.filter((t) => argv.includes(t.slug)) : tops;
let problems = 0;
for (const top of targets) {
  const criteria = top.criteria || {};
  const ux = loadUx(top.slug);
  const rows = (top.order || []).map((slug) => {
    const a = bySlug.get(slug);
    if (!a) return { slug, missing: true };
    const purpose = purposeScore(a, criteria);
    const platforms = platformScore(a.platforms);
    const price = PRICE_SCORE[a.pricingModel ?? "unknown"] ?? 0;
    const uxScore = ux[slug] ?? uxBaseScore(a);
    const liveness = livenessScore(a);
    const privacy = privacyScore(a);
    const total = purpose + platforms + price + uxScore + liveness + privacy;
    return { slug, purpose, platforms, price, uxScore, liveness, privacy, total };
  });
  if (rows.some((r) => r.missing)) {
    console.log(`PROBLEM ${top.slug}: order содержит slug вне базы`);
    problems++;
    continue;
  }
  const expected = [...rows].sort(
    (x, y) => y.total - x.total || y.uxScore - x.uxScore || y.purpose - x.purpose || x.slug.localeCompare(y.slug),
  );
  const mismatches = [];
  rows.forEach((r, i) => {
    if (expected[i].slug !== r.slug) mismatches.push(`pos ${i + 1}: ${r.slug} (total ${r.total}) ≠ ${expected[i].slug} (${expected[i].total})`);
  });
  if (mismatches.length) {
    problems++;
    console.log(`PROBLEM ${top.slug} (${top.order.length} позиций):`);
    for (const m of mismatches) console.log("  " + m);
  } else {
    console.log(`OK ${top.slug}: порядок = Total (${top.order.length} позиций, №1 ${rows[0].slug} ${rows[0].total})`);
  }
}
console.log(JSON.stringify({ tops: targets.length, problems }));
process.exitCode = problems > 0 ? 1 : 0;
