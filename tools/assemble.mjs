#!/usr/bin/env node
/**
 * assemble.mjs — склеивает исследованные батчи (appsDir/*.json) в единую базу,
 * проверяет целостность по схеме (обязательные поля, значения enum, ключи
 * features, дубликаты slug/сайта) и пишет в outDir:
 *   apps.json — мастер-данные (массив записей);
 *   apps.csv  — плоская таблица (UTF-8 с BOM, массивы через «; »);
 *   stats.json — счётчики;
 *   problems.json — список проблем.
 *
 * Использование:
 *   node tools/assemble.mjs [appsDir] [outDir] [criteriaPath]
 * Код возврата: 0 — проблем нет; 1 — есть проблемы (см. problems.json).
 */
import fs from "node:fs";
import path from "node:path";

const [appsDir = "data/apps", outDir = "database", criteriaPath = "schema/criteria.json"] =
  process.argv.slice(2);

function readJson(p) {
  return JSON.parse(fs.readFileSync(p, "utf8").replace(/^\uFEFF/, ""));
}

function domainOf(url) {
  try {
    const raw = String(url || "").trim();
    if (!raw || raw === "unknown") return "";
    const u = new URL(raw.includes("://") ? raw : `https://${raw}`);
    return u.hostname.replace(/^www\./, "").toLowerCase();
  } catch {
    return "";
  }
}

// --- схема: если criteriaPath читается, проверки ведутся по ней ---
let schema = null;
try {
  schema = readJson(criteriaPath);
} catch {
  schema = null;
}
const schemaFields = schema && Array.isArray(schema.fields) ? schema.fields : [];
const fieldOrder = schemaFields.map((f) => String(f.key || "")).filter(Boolean);
const requiredKeys = schemaFields.filter((f) => f && f.required && f.key).map((f) => String(f.key));
if (requiredKeys.length === 0) {
  // схема недоступна — базовый набор обязательных полей
  requiredKeys.push(
    "name", "slug", "website", "category", "descriptionShort",
    "descriptionLong", "pricingModel", "openSource", "platforms",
  );
}
const enumChecks = schemaFields
  .filter((f) => f && f.key && Array.isArray(f.allowedValues) && f.allowedValues.length > 0)
  .map((f) => ({
    key: String(f.key),
    allowed: new Set(f.allowedValues.map((v) => String(v))),
    isArray: f.type === "string[]",
  }));
const featureKeys = schema && Array.isArray(schema.features)
  ? new Set(schema.features.map((f) => String(f.key || "")).filter(Boolean))
  : null;
const booleanKeys = new Set(schemaFields.filter((f) => f && f.type === "boolean" && f.key).map((f) => String(f.key)));
const numberKeys = new Set(schemaFields.filter((f) => f && f.type === "number" && f.key).map((f) => String(f.key)));

// --- читаем батчи ---
const problems = [];
const records = [];
let fileCount = 0;
if (fs.existsSync(appsDir)) {
  const files = fs.readdirSync(appsDir).filter((x) => x.endsWith(".json")).sort();
  for (const f of files) {
    const p = path.join(appsDir, f);
    let arr;
    try {
      arr = readJson(p);
    } catch (e) {
      problems.push({ file: p, record: "", issue: `файл не читается как JSON: ${e.message}` });
      continue;
    }
    if (!Array.isArray(arr)) {
      problems.push({ file: p, record: "", issue: "ожидается JSON-массив записей" });
      continue;
    }
    fileCount += 1;
    for (const r of arr) {
      if (r && typeof r === "object" && !Array.isArray(r)) records.push(r);
    }
  }
} else {
  problems.push({ file: appsDir, record: "", issue: "каталог с исследованными батчами не найден" });
}

// --- лёгкая нормализация + проверки ---
const seenSlug = new Set();
const seenDomain = new Map();
const clean = [];
for (const r of records) {
  const label = typeof r.slug === "string" && r.slug ? r.slug : String(r.name || "?");

  for (const k of booleanKeys) {
    if (typeof r[k] === "string") {
      const v = r[k].trim().toLowerCase();
      if (["true", "yes", "да", "1"].includes(v)) r[k] = true;
      else if (["false", "no", "нет", "0"].includes(v)) r[k] = false;
    }
  }
  for (const k of numberKeys) {
    if (typeof r[k] === "string" && r[k].trim() !== "" && !Number.isNaN(Number(r[k]))) r[k] = Number(r[k]);
  }

  for (const k of requiredKeys) {
    const v = r[k];
    const empty =
      v === undefined || v === null ||
      (typeof v === "string" && v.trim() === "") ||
      (Array.isArray(v) && v.length === 0);
    if (empty) problems.push({ file: "", record: label, issue: `не заполнено обязательное поле ${k}` });
  }

  for (const ec of enumChecks) {
    const v = r[ec.key];
    if (v === undefined || v === null || v === "" || v === "unknown") continue;
    if (ec.isArray) {
      if (!Array.isArray(v)) {
        problems.push({ file: "", record: label, issue: `${ec.key}: ожидается массив значений` });
        continue;
      }
      for (const el of v) {
        const s = String(el);
        if (s && s !== "unknown" && !ec.allowed.has(s)) {
          problems.push({ file: "", record: label, issue: `${ec.key}: недопустимое значение «${s}»` });
        }
      }
    } else if (typeof v === "string" && !ec.allowed.has(v)) {
      problems.push({ file: "", record: label, issue: `${ec.key}: недопустимое значение «${v}»` });
    }
  }

  if (featureKeys && Array.isArray(r.features)) {
    for (const el of r.features) {
      const s = String(el);
      if (s && !featureKeys.has(s)) problems.push({ file: "", record: label, issue: `features: неизвестный признак «${s}»` });
    }
  }

  const slug = typeof r.slug === "string" ? r.slug.trim() : "";
  if (!slug) {
    problems.push({ file: "", record: label, issue: "нет slug" });
    continue;
  }
  if (seenSlug.has(slug)) {
    problems.push({ file: "", record: label, issue: "дубликат slug — оставлена первая запись" });
    continue;
  }
  const dom = domainOf(r.website);
  if (dom) {
    if (seenDomain.has(dom)) {
      problems.push({ file: "", record: label, issue: `дубликат сайта — совпадает с записью «${seenDomain.get(dom)}»` });
      continue;
    }
    seenDomain.set(dom, slug);
  }
  seenSlug.add(slug);
  clean.push(r);
}

// --- запись результатов ---
fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(path.join(outDir, "problems.json"), JSON.stringify(problems, null, 2), "utf8");

const extras = [...new Set(clean.flatMap((r) => Object.keys(r)))].filter((k) => !fieldOrder.includes(k));
const cols = [...fieldOrder, ...extras];
function csvCell(v) {
  if (v === undefined || v === null) return "";
  let s;
  if (Array.isArray(v)) s = v.map((x) => String(x)).join("; ");
  else if (typeof v === "object") s = JSON.stringify(v);
  else s = String(v);
  s = s.replace(/\r?\n/g, " ").trim();
  return /[",;]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}
const rows = [cols.join(",")].concat(clean.map((r) => cols.map((c) => csvCell(r[c])).join(",")));
fs.writeFileSync(path.join(outDir, "apps.csv"), `\uFEFF${rows.join("\r\n")}`, "utf8");
fs.writeFileSync(path.join(outDir, "apps.json"), JSON.stringify(clean, null, 2), "utf8");

const byCategory = new Map();
for (const r of clean) {
  const c = typeof r.category === "string" && r.category ? r.category : "unknown";
  byCategory.set(c, (byCategory.get(c) || 0) + 1);
}
const stats = {
  total: clean.length,
  files: fileCount,
  problems: problems.length,
  openSource: clean.filter((r) => r.openSource === true).length,
  byCategory: [...byCategory.entries()]
    .map(([category, apps]) => ({ category, apps }))
    .sort((a, b) => b.apps - a.apps),
};
fs.writeFileSync(path.join(outDir, "stats.json"), JSON.stringify(stats, null, 2), "utf8");

console.log(JSON.stringify({ records: records.length, kept: clean.length, problems: problems.length }));
if (problems.length > 0) process.exitCode = 1;
