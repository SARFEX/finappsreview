#!/usr/bin/env node
/**
 * build-plan.mjs — объединяет сырые списки приложений (discoveryDir/*.json),
 * убирает дубликаты (по домену сайта и по нормализованному названию), исключает
 * уже исследованные, присваивает slug и нарезает план исследования на батчи.
 *
 * Использование:
 *   node tools/build-plan.mjs [discoveryDir] [appsDir] [planDir]
 * Сводка печатается в stdout, проблемы — в stderr. Код возврата всегда 0,
 * если каталог плана записан.
 */
import fs from "node:fs";
import path from "node:path";

const [discoveryDir = "data/discovery", appsDir = "data/apps", planDir = "data/plan"] =
  process.argv.slice(2);
const BATCH_SIZE = 12;

const CYR = {
  а: "a", б: "b", в: "v", г: "g", д: "d", е: "e", ё: "e", ж: "zh", з: "z",
  и: "i", й: "y", к: "k", л: "l", м: "m", н: "n", о: "o", п: "p", р: "r",
  с: "s", т: "t", у: "u", ф: "f", х: "h", ц: "ts", ч: "ch", ш: "sh",
  щ: "sch", ъ: "", ы: "y", ь: "", э: "e", ю: "yu", я: "ya",
};

function readJson(p) {
  return JSON.parse(fs.readFileSync(p, "utf8").replace(/^\uFEFF/, ""));
}

function slugify(name) {
  const lower = String(name).toLowerCase();
  let out = "";
  for (const ch of lower) {
    if (Object.prototype.hasOwnProperty.call(CYR, ch)) out += CYR[ch];
    else if (/[a-z0-9]/.test(ch)) out += ch;
    else if (/[\s_/.+#()&,:'"!?-]/.test(ch)) out += "-";
  }
  return out.replace(/-+/g, "-").replace(/^-|-$/g, "");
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

function normalizeName(name) {
  return String(name).toLowerCase().replace(/[^a-z0-9а-яё]+/gi, "");
}

// --- 1. сырые списки ---
const seeds = [];
if (fs.existsSync(discoveryDir)) {
  const files = fs.readdirSync(discoveryDir).filter((f) => f.endsWith(".json")).sort();
  for (const f of files) {
    const p = path.join(discoveryDir, f);
    let parsed;
    try {
      parsed = readJson(p);
    } catch (e) {
      console.error(`skip ${p}: не JSON (${e.message})`);
      continue;
    }
    const arr = Array.isArray(parsed) ? parsed : Array.isArray(parsed && parsed.apps) ? parsed.apps : null;
    if (!arr) {
      console.error(`skip ${p}: ожидается JSON-массив`);
      continue;
    }
    for (const s of arr) {
      if (!s || typeof s.name !== "string" || !s.name.trim()) continue;
      seeds.push({
        name: s.name.trim(),
        website: typeof s.website === "string" ? s.website.trim() : "",
        category: typeof s.category === "string" ? s.category.trim() : "",
        note: typeof s.note === "string" ? s.note.trim() : "",
      });
    }
  }
} else {
  console.error(`каталог ${discoveryDir} не найден`);
}

// --- 2. уже исследованные (исключаются из плана) ---
const doneSlugs = new Set();
const doneDomains = new Set();
if (fs.existsSync(appsDir)) {
  for (const f of fs.readdirSync(appsDir).filter((x) => x.endsWith(".json"))) {
    let arr;
    try {
      arr = readJson(path.join(appsDir, f));
    } catch {
      continue;
    }
    if (!Array.isArray(arr)) continue;
    for (const r of arr) {
      if (r && typeof r.slug === "string" && r.slug) doneSlugs.add(r.slug);
      const d = domainOf(r && r.website);
      if (d) doneDomains.add(d);
    }
  }
}

// --- 3. дедупликация ---
const domRecords = new Map(); // домен -> запись
const nameRecords = new Map(); // нормализованное имя -> запись (без сайта)
for (const s of seeds) {
  const dom = domainOf(s.website);
  if (dom) {
    const prev = domRecords.get(dom);
    if (!prev) domRecords.set(dom, { ...s, domain: dom });
    else {
      if (!prev.category && s.category) prev.category = s.category;
      if (!prev.note && s.note) prev.note = s.note;
    }
    continue;
  }
  const key = normalizeName(s.name);
  if (!key) continue;
  const prev = nameRecords.get(key);
  if (!prev) nameRecords.set(key, { ...s, domain: "" });
  else if (!prev.website && s.website) prev.website = s.website;
}

// запись без сайта, чьё название совпадает с записью с сайтом, — дубликат
const domNames = new Set([...domRecords.values()].map((r) => normalizeName(r.name)));
const unique = [...domRecords.values()];
for (const [, rec] of nameRecords) {
  if (domNames.has(normalizeName(rec.name))) continue;
  unique.push(rec);
}

// --- 4. slug и фильтр уже исследованных ---
const usedSlugs = new Set(doneSlugs);
function makeSlug(rec) {
  let base = slugify(rec.name);
  if (!base) {
    const d = rec.domain || domainOf(rec.website);
    if (d) base = slugify(d.split(".")[0]);
  }
  if (!base) base = "app";
  let s = base;
  let i = 2;
  while (usedSlugs.has(s)) {
    s = `${base}-${i}`;
    i += 1;
  }
  usedSlugs.add(s);
  return s;
}

const fresh = [];
for (const rec of unique) {
  if (rec.domain && doneDomains.has(rec.domain)) continue;
  fresh.push({
    slug: makeSlug(rec),
    name: rec.name,
    website: rec.website || "unknown",
    category: rec.category || "unknown",
    note: rec.note,
  });
}

// --- 5. нарезка на батчи ---
fs.mkdirSync(planDir, { recursive: true });
for (const f of fs.readdirSync(planDir)) {
  if (/^batch-.+\.json$/.test(f) || f === "index.json" || f === "coverage.json") {
    fs.rmSync(path.join(planDir, f));
  }
}
const index = [];
for (let i = 0; i < fresh.length; i += BATCH_SIZE) {
  const id = `b${String(Math.floor(i / BATCH_SIZE) + 1).padStart(3, "0")}`;
  const chunk = fresh.slice(i, i + BATCH_SIZE);
  const rel = `${planDir.split(path.sep).join("/")}/batch-${id}.json`;
  fs.writeFileSync(path.join(planDir, `batch-${id}.json`), JSON.stringify(chunk, null, 2), "utf8");
  index.push({ id, path: rel, count: chunk.length });
}
fs.writeFileSync(path.join(planDir, "index.json"), JSON.stringify(index, null, 2), "utf8");

const cov = new Map();
for (const r of fresh) {
  const c = r.category || "unknown";
  cov.set(c, (cov.get(c) || 0) + 1);
}
const coverage = [...cov.entries()]
  .map(([category, apps]) => ({ category, apps }))
  .sort((a, b) => b.apps - a.apps);
fs.writeFileSync(path.join(planDir, "coverage.json"), JSON.stringify(coverage, null, 2), "utf8");

console.log(JSON.stringify({ seeds: seeds.length, unique: unique.length, fresh: fresh.length, batches: index.length }));
