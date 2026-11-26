#!/usr/bin/env node
/**
 * tops-v3-shortlist.mjs — детерминированный предотбор кандидатов для каждого топа.
 *
 * Методика FinAppReview Tops v3 (скор 0–100). Объективные факторы считаются кодом
 * по database/apps.json; за куратором (workflow) остаются назначение топа и
 * UX-корректировка по реальным отзывам пользователей.
 *
 *  purpose   (40) — 40 × (0.7 × покрытие обязательных criteria.features +
 *                   0.3 × покрытие criteria.depthFeatures), округление как на сайте;
 *                   без depth-фич — 40 × покрытие обязательных; пустой список
 *                   обязательных = полное покрытие
 *  platforms (10) — охват платформ: 1→3, 2→5, 3→7, 4→9, 5+→10
 *  price     (15) — free 15 · freemium 11 · open-core 10 · onetime 9 ·
 *                   subscription 6 · free-trial 5 · unknown 0
 *  uxBase    (20) — базово по сторовым рейтингам (при наличии): 4.8+→18, 4.5→15,
 *                   4.0→10, 3.5→6, <3.5→2; нет данных → 8 (нейтрально).
 *                   Это ОСНОВА — финальный UX-фактор уточняет куратор по отзывам.
 *  liveness  (10) — релиз 2026→10, 2025→7, 2024→4, старше→2, нет данных→5;
 *                   discontinued исключаются на входе
 *  privacy    (5) — openSource 1.5 · e2eEncryption yes 1.5 · dataExport yes 1 ·
 *                   offlineMode 1
 *
 * Внешние топы/подборки в скоре НЕ участвуют (риск продажности) — только
 * как источник кандидатов для ресёрчеров в workflow.
 *
 * Фильтр входа: status !== 'discontinued'; при заданном criteria.category —
 * совпадение категории; при заданном criteria.pricingModel — совпадение модели.
 * Для топов без категории — пересечение с criteria.features ≥ 1.
 *
 * Выход (≤20 кандидатов на топ: топ-16 по preScore + действующие order +
 * onbalance, если проходит критериям):
 *   data-site/tops-v3-candidates/<slug>.json — полные карточки кандидатов топа
 *   data-site/tops-v3-candidates-slim.json   — компактный индекс (slug/preScore)
 *
 * Параметры: --pool-size 16
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");

const argv = process.argv.slice(2);
const argVal = (name, def) => {
  const i = argv.indexOf(name);
  return i >= 0 && argv[i + 1] ? argv[i + 1] : def;
};
const POOL_SIZE = Math.max(5, parseInt(argVal("--pool-size", "16"), 10) || 16);
const OUT_DIR = "data-site/tops-v3-candidates";
const OUT_INDEX = "data-site/tops-v3-candidates-slim.json";

const apps = JSON.parse(
  fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""),
);
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));

const PLATFORMS_WEIGHT = { 1: 3, 2: 5, 3: 7, 4: 9 };
const PRICE_WEIGHT = {
  free: 15,
  freemium: 11,
  "open-core": 10,
  onetime: 9,
  subscription: 6,
  "free-trial": 5,
  unknown: 0,
};
const CURRENT_YEAR = 2026;

function scorePlatform(platforms) {
  const n = Array.isArray(platforms) ? new Set(platforms).size : 0;
  return PLATFORMS_WEIGHT[n] ?? (n >= 5 ? 10 : 0);
}

function scoreUxBase(app) {
  const r = [];
  if (typeof app.appStoreRating === "number") r.push(app.appStoreRating);
  if (typeof app.googlePlayRating === "number") r.push(app.googlePlayRating);
  if (r.length === 0) return 8;
  const avg = r.reduce((a, b) => a + b, 0) / r.length;
  const count = app.ratingsCount || 0;
  const base = avg >= 4.8 ? 18 : avg >= 4.5 ? 15 : avg >= 4.0 ? 10 : avg >= 3.5 ? 6 : 2;
  // мало отзывов — тянем к нейтральной середине, чтобы не переоценить шум
  if (count > 0 && count < 500) return Math.round((base + 8) / 2);
  return base;
}

function scoreLiveness(app) {
  const y = app.yearLatestRelease;
  if (typeof y !== "number") return 5;
  if (y >= CURRENT_YEAR) return 10;
  if (y === CURRENT_YEAR - 1) return 7;
  if (y === CURRENT_YEAR - 2) return 4;
  return 2;
}

function scorePrivacy(app) {
  let s = 0;
  if (app.openSource) s += 1.5;
  if (app.e2eEncryption === "yes") s += 1.5;
  if (app.dataExport === "yes") s += 1;
  if (Array.isArray(app.features) && app.features.includes("offlineMode")) s += 1;
  return Math.round(s * 10) / 10;
}

function scoreApp(app, criteria) {
  const feats = Array.isArray(criteria.features) ? criteria.features : [];
  const depth = Array.isArray(criteria.depthFeatures) ? criteria.depthFeatures : [];
  const appFeats = Array.isArray(app.features) ? app.features : [];
  const matched = feats.filter((f) => appFeats.includes(f));
  const mcov = feats.length === 0 ? 1 : matched.length / feats.length;
  const purpose =
    depth.length === 0
      ? Math.round(40 * mcov)
      : Math.round(40 * (0.7 * mcov + 0.3 * (depth.filter((f) => appFeats.includes(f)).length / depth.length)));
  const breakdown = {
    purpose,
    platforms: scorePlatform(app.platforms),
    price: PRICE_WEIGHT[app.pricingModel] ?? 0,
    uxBase: scoreUxBase(app),
    liveness: scoreLiveness(app),
    privacy: scorePrivacy(app),
  };
  const preScore =
    breakdown.purpose +
    breakdown.platforms +
    breakdown.price +
    breakdown.uxBase +
    breakdown.liveness +
    breakdown.privacy;
  return { preScore, breakdown, matched };
}

function onbalanceFits(top, ob) {
  if (!ob || ob.status === "discontinued") return false;
  const feats = Array.isArray(top.criteria.features) ? top.criteria.features : [];
  const fitFeatures = feats.every((f) => Array.isArray(ob.features) && ob.features.includes(f));
  const pm = top.criteria.pricingModel;
  const fitPricing = pm ? ob.pricingModel === pm : true;
  const cat = top.criteria.category;
  const fitCategory = cat ? ob.category === cat : true;
  return fitFeatures && fitPricing && fitCategory;
}

function card(app, matched) {
  const desc = (app.descriptionShort || "").replace(/\s+/g, " ").trim();
  return {
    name: app.name,
    category: app.category,
    pricingModel: app.pricingModel,
    priceDetails: (app.priceDetails || "").replace(/\s+/g, " ").trim().slice(0, 140),
    platforms: app.platforms || [],
    features: app.features || [],
    matchedFeatures: matched,
    appStoreRating: app.appStoreRating ?? null,
    googlePlayRating: app.googlePlayRating ?? null,
    ratingsCount: app.ratingsCount ?? null,
    yearLatestRelease: app.yearLatestRelease ?? null,
    userScale: app.userScale || null,
    e2eEncryption: app.e2eEncryption || null,
    openSource: !!app.openSource,
    bankSync: app.bankSync || null,
    descriptionShort: desc.slice(0, 240),
  };
}

const bySlug = new Map(apps.map((a) => [a.slug, a]));
const onbalance = bySlug.get("onbalance");

const result = tops.map((top) => {
  const criteria = top.criteria || {};
  const feats = Array.isArray(criteria.features) ? criteria.features : [];

  const eligible = apps.filter((a) => {
    if (a.status === "discontinued") return false;
    if (criteria.category && a.category !== criteria.category) return false;
    if (criteria.pricingModel && a.pricingModel !== criteria.pricingModel) return false;
    if (!criteria.category) {
      const appFeats = Array.isArray(a.features) ? a.features : [];
      if (feats.length > 0 && !feats.some((f) => appFeats.includes(f))) return false;
    }
    return true;
  });

  const scored = eligible.map((a) => {
    const { preScore, breakdown, matched } = scoreApp(a, criteria);
    return { a, preScore, breakdown, matched };
  });
  scored.sort((x, y) => y.preScore - x.preScore || x.a.slug.localeCompare(y.a.slug));

  const incumbents = Array.isArray(top.order) ? top.order : [];
  const picked = [];
  const seen = new Set();
  const push = (slug, matched, breakdown, preScore) => {
    if (seen.has(slug)) return;
    const a = bySlug.get(slug);
    if (!a || a.status === "discontinued") return;
    seen.add(slug);
    picked.push({ slug, preScore, breakdown, card: card(a, matched) });
  };
  for (const s of scored.slice(0, POOL_SIZE)) push(s.a.slug, s.matched, s.breakdown, s.preScore);
  // действующие позиции топа — обязаны пройти повторную оценку, даже если прескор низкий
  for (const slug of incumbents) {
    const s = scored.find((x) => x.a.slug === slug);
    push(slug, s ? s.matched : [], s ? s.breakdown : null, s ? s.preScore : null);
  }
  const obFits = onbalanceFits(top, onbalance);
  if (obFits) {
    const s = scored.find((x) => x.a.slug === "onbalance");
    const feats2 = Array.isArray(criteria.features) ? criteria.features : [];
    push(
      "onbalance",
      onbalance && Array.isArray(onbalance.features) ? feats2.filter((f) => onbalance.features.includes(f)) : [],
      s ? s.breakdown : null,
      s ? s.preScore : null,
    );
  }
  // кандидатов без прескора (incumbent вне фильтров) ставим в конец списка
  picked.sort((x, y) => (y.preScore ?? -1) - (x.preScore ?? -1));

  return {
    slug: top.slug,
    title: top.title,
    criteria: criteria,
    incumbents,
    onbalanceFits: obFits,
    eligibleCount: eligible.length,
    candidates: picked.slice(0, 20),
  };
});

const outDir = path.join(root, OUT_DIR);
fs.mkdirSync(outDir, { recursive: true });
const slim = [];
for (const r of result) {
  fs.writeFileSync(
    path.join(outDir, `${r.slug}.json`),
    JSON.stringify(
      {
        slug: r.slug,
        title: r.title,
        criteria: r.criteria,
        incumbents: r.incumbents,
        onbalanceFits: r.onbalanceFits,
        eligibleCount: r.eligibleCount,
        candidates: r.candidates,
      },
      null,
      1,
    ),
    "utf8",
  );
  slim.push({
    slug: r.slug,
    title: r.title,
    onbalanceFits: r.onbalanceFits,
    incumbents: r.incumbents,
    candidates: r.candidates.map((c) => ({ slug: c.slug, preScore: c.preScore, breakdown: c.breakdown })),
  });
}
fs.writeFileSync(path.join(root, OUT_INDEX), JSON.stringify(slim, null, 1), "utf8");

const totals = result.map((r) => `${r.slug}: ${r.candidates.length}/${r.eligibleCount}${r.onbalanceFits ? " (+ob)" : ""}`);
console.log(JSON.stringify({ tops: result.length, outDir: OUT_DIR, index: OUT_INDEX }));
console.log(totals.join("\n"));
