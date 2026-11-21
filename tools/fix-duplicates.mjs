#!/usr/bin/env node
/**
 * fix-duplicates.mjs — слияние карточек-дублей одного продукта в database/apps.json.
 *
 * Каждая группа: { keep, drop, overrides? } — keep/drop это slug'и.
 * Правила слияния: базовая карточка keep; пустые поля дозаполняются из drop;
 * descriptionShort/Long — берётся более длинный текст; массивы не объединяются;
 * overrides применяются в конце (явные решения по конкретной группе).
 * drop удаляется из базы. То же самое применяется к исходному батчу в data/apps,
 * чтобы будущий запуск tools/assemble.mjs дал тот же результат.
 * apps.csv перегенерируется из обновлённой базы (тот же формат, что в assemble.mjs).
 *
 * Использование: node tools/fix-duplicates.mjs [--dry]
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dry = process.argv.includes("--dry");

// Только однозначно один продукт, подтверждено по доменам (regional-варианты
// официальных сайтов). Спорные одноимённые группы решаются отдельно, по вердиктам
// проверки — сюда их вносить нельзя.
const GROUPS = [
  {
    // Frappe Books: официальный сайт frappebooks.com; классическая версия
    // (frappe.io/books) развивается как v0.36+ и новая версия на Frappe Framework.
    keep: "frappe-books",
    drop: "frappe-books-2",
    overrides: { website: "https://frappebooks.com", status: "active", yearLatestRelease: 2026 },
  },
  { keep: "discovery-bank", drop: "discovery-bank-2", overrides: { website: "https://www.discovery.bank" } },
  { keep: "carbon", drop: "carbon-2" },
  { keep: "banco-inter", drop: "banco-inter-2" },
  { keep: "accountable", drop: "accountable-2" },
  { keep: "mtn-momo", drop: "mtn-momo-2", overrides: { website: "https://momo.mtn.com" } },
  { keep: "ibotta", drop: "ibotta-2" },
  { keep: "stashaway", drop: "stashaway-2", overrides: { website: "https://stashaway.com" } },
  { keep: "franc", drop: "franc-2", overrides: { website: "https://franc.app" } },
];

const appsPath = path.join(root, "database", "apps.json");
const apps = JSON.parse(fs.readFileSync(appsPath, "utf8").replace(/^\uFEFF/, ""));
const bySlug = new Map(apps.map((a) => [a.slug, a]));

const isEmpty = (v) => v === undefined || v === null || v === "" ||
  (Array.isArray(v) && v.length === 0) || v === "unknown";

const report = [];

function mergeOne({ keep, drop, overrides = {} }) {
  const a = bySlug.get(keep);
  const b = bySlug.get(drop);
  if (!a || !b) {
    report.push({ keep, drop, ok: false, reason: !a ? "keep не найден" : "drop не найден" });
    return;
  }
  for (const [key, val] of Object.entries(b)) {
    if (key === "slug" || key === "name") continue;
    const better =
      key === "descriptionShort" || key === "descriptionLong"
        ? String(val || "").length > String(a[key] || "").length
        : isEmpty(a[key]) && !isEmpty(val);
    if (better) a[key] = val;
  }
  Object.assign(a, overrides);
  // slug keep не трогаем; если имя совпадало — оно совпадало и было.
  report.push({ keep, drop, ok: true, mergedFields: Object.keys(b).length - 1 });
  bySlug.delete(drop);
  const idx = apps.findIndex((x) => x.slug === drop);
  if (idx >= 0) apps.splice(idx, 1);
}

for (const g of GROUPS) mergeOne(g);

// --- синхронизация исходных батчей в data/apps ---
const appsDir = path.join(root, "data", "apps");
let partFilesTouched = 0;
if (fs.existsSync(appsDir)) {
  const dropSlugs = new Set(GROUPS.map((g) => g.drop));
  for (const f of fs.readdirSync(appsDir).filter((x) => x.endsWith(".json"))) {
    const p = path.join(appsDir, f);
    const arr = JSON.parse(fs.readFileSync(p, "utf8").replace(/^\uFEFF/, ""));
    if (!Array.isArray(arr)) continue;
    if (!arr.some((r) => dropSlugs.has(r.slug))) continue;
    const keptHere = new Map(
      GROUPS.filter((g) => arr.some((r) => r.slug === g.keep)).map((g) => [g.keep, bySlug.get(g.keep)]),
    );
    const next = [];
    for (const r of arr) {
      if (dropSlugs.has(r.slug)) continue;
      if (keptHere.has(r.slug)) Object.assign(r, keptHere.get(r.slug));
      next.push(r);
    }
    if (!dry) fs.writeFileSync(p, JSON.stringify(next, null, 1), "utf8");
    partFilesTouched += 1;
  }
}

// --- apps.csv: тот же формат, что в assemble.mjs ---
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
  const schema = JSON.parse(fs.readFileSync(path.join(root, "schema", "criteria.json"), "utf8"));
  const fieldOrder = (schema.fields || []).map((f) => f.key).filter(Boolean);
  const extras = [...new Set(apps.flatMap((r) => Object.keys(r)))].filter((k) => !fieldOrder.includes(k));
  const cols = [...fieldOrder, ...extras];
  const rows = [cols.join(",")].concat(apps.map((r) => cols.map((c) => csvCell(r[c])).join(",")));
  fs.writeFileSync(path.join(root, "database", "apps.csv"), `\uFEFF${rows.join("\r\n")}`, "utf8");
  fs.writeFileSync(appsPath, JSON.stringify(apps, null, 1), "utf8");
}

console.log(JSON.stringify({ dry, total: apps.length, merged: report.filter((r) => r.ok).length, partFilesTouched, report }, null, 1));
