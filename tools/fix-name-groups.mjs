#!/usr/bin/env node
/**
 * fix-name-groups.mjs — разбор одноимённых групп по вердиктам веб-проверки.
 *
 * Правила (от пользователя):
 *  - живые разные продукты с одинаковым именем — остаются, имена разводим;
 *  - мёртвые дубликаты одного продукта — удаляются (данные сливаются в живую карточку).
 *
 * Делает: удаления, слияния, переименования в database/apps.json и data/apps/,
 * чистку compare-pairs, перегенерацию apps.csv. [--dry] — только отчёт.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dry = process.argv.includes("--dry");

const DELETE = [
  // buddy-2: домен buddyapp.io мёртв (парковка через спам-редиректы), продукт был
  // студенческим соцприложением — никогда не финансовый.
  "buddy-2",
  // canopy: Canopy (Better Renting Ltd) — арендная технология (RentPassport),
  // не финансовое приложение.
  "canopy",
  // canopy-2: Canopy Inc — practice management для бухгалтерских фирм (CRM,
  // workflow, time & billing); по той же логике, что Rocket Matter/OpenAir.
  "canopy-2",
];

// Мёртвый дубль одного продукта: данные сливаются в живую карточку с чистым slug.
const MERGE = [
  { keep: "seamlesshr", drop: "seamlesshr-2", overrides: { website: "https://seamlesshr.com" } },
  { keep: "famapp", drop: "famapp-2", overrides: { website: "https://www.famapp.in" } },
];

// Живые разные продукты: уникализируем имена.
const RENAME = [
  { slug: "keeper", name: "Keeper Wallet" },   // prev. Tonkeeper, TON-кошелёк
  { slug: "keeper-2", name: "Keeper Tax" },    // налоговая платформа США
  { slug: "neon", name: "Neon (Switzerland)" },
  { slug: "neon-2", name: "Neon (Brazil)" },
  { slug: "indy-us", name: "Indy (US)" },
  { slug: "indy", name: "Indy (France)" },
];

const appsPath = path.join(root, "database", "apps.json");
const apps = JSON.parse(fs.readFileSync(appsPath, "utf8").replace(/^\uFEFF/, ""));
const bySlug = new Map(apps.map((a) => [a.slug, a]));
const isEmpty = (v) => v === undefined || v === null || v === "" ||
  (Array.isArray(v) && v.length === 0) || v === "unknown";

const report = { deleted: [], merged: [], renamed: [] };

for (const slug of DELETE) {
  if (bySlug.has(slug)) { bySlug.delete(slug); report.deleted.push(slug); }
}
for (const { keep, drop, overrides = {} } of MERGE) {
  const a = bySlug.get(keep), b = bySlug.get(drop);
  if (!a || !b) { report.merged.push({ keep, drop, ok: false }); continue; }
  for (const [key, val] of Object.entries(b)) {
    if (key === "slug" || key === "name") continue;
    const better =
      key === "descriptionShort" || key === "descriptionLong"
        ? String(val || "").length > String(a[key] || "").length
        : isEmpty(a[key]) && !isEmpty(val);
    if (better) a[key] = val;
  }
  Object.assign(a, overrides);
  bySlug.delete(drop);
  report.merged.push({ keep, drop, ok: true });
}
for (const { slug, name } of RENAME) {
  const a = bySlug.get(slug);
  if (a) { a.name = name; report.renamed.push({ slug, name }); }
}

const kept = apps.filter((a) => bySlug.has(a.slug));

// --- data-site/compare-pairs.json ---
const pairsPath = path.join(root, "data-site", "compare-pairs.json");
const pairs = JSON.parse(fs.readFileSync(pairsPath, "utf8"));
const pairsKept = pairs.filter((p) => bySlug.has(p.aSlug) && bySlug.has(p.bSlug));
const droppedPairs = pairs.length - pairsKept.length;

// --- исходные батчи data/apps ---
const appsDir = path.join(root, "data", "apps");
let partFilesTouched = 0;
if (fs.existsSync(appsDir)) {
  const dropSet = new Set([...DELETE, ...MERGE.map((m) => m.drop)]);
  const keptCards = new Map(kept.map((a) => [a.slug, a]));
  for (const f of fs.readdirSync(appsDir).filter((x) => x.endsWith(".json"))) {
    const p = path.join(appsDir, f);
    const arr = JSON.parse(fs.readFileSync(p, "utf8").replace(/^\uFEFF/, ""));
    if (!Array.isArray(arr)) continue;
    if (!arr.some((r) => dropSet.has(r.slug) || RENAME.some((r) => r.slug === r.slug && arr.some((x) => x.slug === r.slug)))) {
      if (!arr.some((r) => dropSet.has(r.slug)) && !arr.some((r) => RENAME.some((rn) => rn.slug === r.slug))) continue;
    }
    const next = [];
    for (const r of arr) {
      if (dropSet.has(r.slug)) continue;
      const updated = keptCards.get(r.slug);
      if (updated) Object.assign(r, updated);
      next.push(r);
    }
    if (!dry) fs.writeFileSync(p, JSON.stringify(next, null, 1), "utf8");
    partFilesTouched += 1;
  }
}

function csvCell(v) {
  if (v === undefined || v === null) return "";
  let s;
  if (Array.isArray(v)) s = v.map((x) => String(x)).join("; ");
  else if (typeof v === "object") s = JSON.stringify(v);
  else s = String(v);
  s = s.replace(/\r?\n/g, " ").trim();
  return /[",;]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}
if (!dry) {
  fs.writeFileSync(appsPath, JSON.stringify(kept, null, 1), "utf8");
  fs.writeFileSync(pairsPath, JSON.stringify(pairsKept, null, 1), "utf8");
  const schema = JSON.parse(fs.readFileSync(path.join(root, "schema", "criteria.json"), "utf8"));
  const fieldOrder = (schema.fields || []).map((f) => f.key).filter(Boolean);
  const extras = [...new Set(kept.flatMap((r) => Object.keys(r)))].filter((k) => !fieldOrder.includes(k));
  const cols = [...fieldOrder, ...extras];
  const rows = [cols.join(",")].concat(kept.map((r) => cols.map((c) => csvCell(r[c])).join(",")));
  fs.writeFileSync(path.join(root, "database", "apps.csv"), `\uFEFF${rows.join("\r\n")}`, "utf8");
}

console.log(JSON.stringify({ dry, total: kept.length, droppedPairs, partFilesTouched, report }, null, 1));
