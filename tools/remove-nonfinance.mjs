#!/usr/bin/env node
/**
 * remove-nonfinance.mjs — удаляет не-финансовые приложения из каталога.
 *
 * Список SLUGS — приложения, чьё ядро не финансовое: трекеры времени/таймшиты
 * (даже с биллингом часов), e-подпись, mental health, PM-платформы (стройка,
 * PSA, юридический practice management). Payroll/HR-платформы, ERP с бухгалтерией,
 * инвойсинг-приложения и фин-образование сохраняются.
 *
 * Делает: удаление из database/apps.json и исходных батчей data/apps/,
 * чистка затронутых пар в data-site/compare-pairs.json, перегенерация apps.csv.
 * Использование: node tools/remove-nonfinance.mjs [--dry]
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dry = process.argv.includes("--dry");

const SLUGS = new Set([
  // трекеры времени / таймшиты
  "clockify", "timecamp", "everhour", "timely", "trackingtime", "tmetric", "jibble",
  "tick", "clicktime", "timesolv", "officetime", "chrometa", "timeular", "timing",
  "toptracker", "ontheclock", "timetagger", "traggo", "activitywatch", "beebole",
  "timeneye", "hourstack", "timesheets-com", "xpert-timer", "office-timesheets",
  "manictime", "timemator", "timetackle", "memtime", "kimai", "solidtime", "actitime",
  "my-hours", "journyx", "7pace-timetracker", "tyme", "toggl-track", "harvest",
  // e-подпись, mental health
  "signwell", "headway",
  // PM-платформы с финансовыми модулями
  "procore", "buildertrend", "coconstruct", "openair", "rocket-matter",
  // трекер времени, пропущенный в первой волне
  "timescribe",
  // фин-грамотность, игры, курсы и медиа — не про ведение финансов
  "zogo", "finshots", "learnapp", "elearnmarkets", "zerodha-varsity", "changtou",
  "gen-i-revolution", "planspiel-boerse", "peter-pig-s-money-counter", "cesim",
  "moneytime", "moneyprep", "banqer", "tindin", "savings-spree", "the-financial-academy",
]);

const appsPath = path.join(root, "database", "apps.json");
const apps = JSON.parse(fs.readFileSync(appsPath, "utf8").replace(/^\uFEFF/, ""));

const present = apps.filter((a) => SLUGS.has(a.slug));
const absent = [...SLUGS].filter((s) => !present.some((a) => a.slug === s));

// --- 1. database/apps.json ---
const kept = apps.filter((a) => !SLUGS.has(a.slug));

// --- 2. data-site/compare-pairs.json: выкинуть пары с удалёнными ---
const pairsPath = path.join(root, "data-site", "compare-pairs.json");
const pairs = JSON.parse(fs.readFileSync(pairsPath, "utf8"));
const pairsKept = pairs.filter((p) => !SLUGS.has(p.aSlug) && !SLUGS.has(p.bSlug));
const droppedPairs = pairs.length - pairsKept.length;

// --- 3. исходные батчи data/apps ---
const appsDir = path.join(root, "data", "apps");
let partFilesTouched = 0;
if (fs.existsSync(appsDir)) {
  for (const f of fs.readdirSync(appsDir).filter((x) => x.endsWith(".json"))) {
    const p = path.join(appsDir, f);
    const arr = JSON.parse(fs.readFileSync(p, "utf8").replace(/^\uFEFF/, ""));
    if (!Array.isArray(arr)) continue;
    const next = arr.filter((r) => !SLUGS.has(r.slug));
    if (next.length !== arr.length) {
      if (!dry) fs.writeFileSync(p, JSON.stringify(next, null, 1), "utf8");
      partFilesTouched += 1;
    }
  }
}

// --- 4. apps.csv (тот же формат, что в assemble.mjs) ---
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

console.log(JSON.stringify({
  dry,
  removed: present.map((a) => a.slug),
  notFound: absent,
  total: kept.length,
  droppedPairs,
  partFilesTouched,
}, null, 1));
