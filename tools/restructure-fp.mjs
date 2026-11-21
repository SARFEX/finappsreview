#!/usr/bin/env node
/**
 * restructure-fp.mjs — ревью категории financial-planning:
 *  1. фин-просвещение/wellness (9) — удалить (сайт только про ведение финансов);
 *  2. proptech/ипотечные брокеры (4) — перенести в unknown (как остальной lending);
 *  3. настоящие планировщики (8) — переехать в personal-finance;
 *  категория financial-planning ликвидируется (schema, site-config, CSV, батчи).
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dry = process.argv.includes("--dry");

const DELETE = [
  "clever-girl-finance", "financial-peace-university", "learnlux", "igrad",
  "enrich", "finfit", "financial-finesse", "your-money-line", "blackbullion",
];
const MOVE_TO_UNKNOWN = ["homewise", "uno-home-loans", "huspy", "ohmyhome"];
const MOVE_TO_PF = ["emi-calculator", "savology", "futureworth", "wealth-coach-pro", "plans-theapp", "cushion", "projectionlab", "boldin"];

const appsPath = path.join(root, "database", "apps.json");
const apps = JSON.parse(fs.readFileSync(appsPath, "utf8").replace(/^\uFEFF/, ""));
const report = { deleted: [], movedUnknown: [], movedPF: [], missing: [] };

const kept = [];
for (const a of apps) {
  if (DELETE.includes(a.slug)) { report.deleted.push(a.slug); continue; }
  if (MOVE_TO_UNKNOWN.includes(a.slug)) { a.category = "unknown"; report.movedUnknown.push(a.slug); }
  if (MOVE_TO_PF.includes(a.slug)) { a.category = "personal-finance"; report.movedPF.push(a.slug); }
  kept.push(a);
}
for (const s of [...DELETE, ...MOVE_TO_UNKNOWN, ...MOVE_TO_PF]) {
  if (!report.deleted.includes(s) && !report.movedUnknown.includes(s) && !report.movedPF.includes(s)) report.missing.push(s);
}

// --- schema/criteria.json: убрать financial-planning из allowedValues ---
const schemaPath = path.join(root, "schema", "criteria.json");
const schema = JSON.parse(fs.readFileSync(schemaPath, "utf8"));
let schemaTouched = false;
for (const f of schema.fields || []) {
  if (f.key === "category" && Array.isArray(f.allowedValues)) {
    const before = f.allowedValues.length;
    f.allowedValues = f.allowedValues.filter((v) => v !== "financial-planning");
    if (f.allowedValues.length !== before) schemaTouched = true;
  }
}
// --- schema/categories.json ---
const catsPath = path.join(root, "schema", "categories.json");
let cats = null;
try { cats = JSON.parse(fs.readFileSync(catsPath, "utf8")); } catch { cats = null; }
if (cats) {
  if (Array.isArray(cats)) cats = cats.filter((c) => c.id !== "financial-planning");
  else if (Array.isArray(cats.categories)) cats.categories = cats.categories.filter((c) => c.id !== "financial-planning");
  else cats = null;
}

// --- data-site: compare-pairs category метаданные ---
const pairsPath = path.join(root, "data-site", "compare-pairs.json");
const pairs = JSON.parse(fs.readFileSync(pairsPath, "utf8"));
for (const p of pairs) if (p.category === "financial-planning") p.category = "personal-finance";

// --- data-site/digest: financial-planning → personal-finance (перезапишем целиком ниже) ---

// --- исходные батчи ---
const appsDir = path.join(root, "data", "apps");
let partFilesTouched = 0;
const delSet = new Set(DELETE);
if (fs.existsSync(appsDir)) {
  for (const f of fs.readdirSync(appsDir).filter((x) => x.endsWith(".json"))) {
    const p = path.join(appsDir, f);
    const arr = JSON.parse(fs.readFileSync(p, "utf8").replace(/^\uFEFF/, ""));
    if (!Array.isArray(arr)) continue;
    const touches = arr.some((r) => delSet.has(r.slug) || [...MOVE_TO_UNKNOWN, ...MOVE_TO_PF].includes(r.slug));
    if (!touches) continue;
    const next = [];
    for (const r of arr) {
      if (delSet.has(r.slug)) continue;
      if (MOVE_TO_UNKNOWN.includes(r.slug)) r.category = "unknown";
      if (MOVE_TO_PF.includes(r.slug)) r.category = "personal-finance";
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
  if (schemaTouched) fs.writeFileSync(schemaPath, JSON.stringify(schema, null, 2), "utf8");
  if (cats) fs.writeFileSync(catsPath, JSON.stringify(cats, null, 2), "utf8");
  fs.writeFileSync(pairsPath, JSON.stringify(pairs, null, 1), "utf8");
  const s2 = JSON.parse(fs.readFileSync(path.join(root, "schema", "criteria.json"), "utf8"));
  const fieldOrder = (s2.fields || []).map((f) => f.key).filter(Boolean);
  const extras = [...new Set(kept.flatMap((r) => Object.keys(r)))].filter((k) => !fieldOrder.includes(k));
  const cols = [...fieldOrder, ...extras];
  const rows = [cols.join(",")].concat(kept.map((r) => cols.map((c) => csvCell(r[c])).join(",")));
  fs.writeFileSync(path.join(root, "database", "apps.csv"), `\uFEFF${rows.join("\r\n")}`, "utf8");
}

console.log(JSON.stringify({ dry, total: kept.length, partFilesTouched, schemaTouched, report }, null, 1));
