#!/usr/bin/env node
/**
 * check-competitors.mjs — сопоставляет найденных конкурентов с текущей базой.
 * Читает database/apps.json и discoveryDir/*.json (списки {name, website, category, note}),
 * убирает дубли, делит на уже-в-базе и новых, назначает slug новым, режет новых на батчи.
 *
 * Использование:
 *   node tools/check-competitors.mjs [dbPath] [discoveryDir] [outDir]
 * Пишет в outDir: match.json (сводка + список уже-в-базе), new-batches.json (индекс), new-batch-*.json.
 * Сводку печатает в stdout.
 */
import fs from "node:fs";
import path from "node:path";

const [dbPath = "database/apps.json", discoveryDir = "data/discovery-extra", outDir = "data/plan-extra"] =
  process.argv.slice(2);
const BATCH_SIZE = 10;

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

// --- база ---
const db = readJson(dbPath);
const dbSlugs = new Set(db.map((r) => r.slug));
const dbDomains = new Map(); // домен -> slug
const dbNames = new Map(); // нормализованное имя -> slug
for (const r of db) {
  const d = domainOf(r.website);
  if (d && !dbDomains.has(d)) dbDomains.set(d, r.slug);
  const n = normalizeName(r.name);
  if (n && !dbNames.has(n)) dbNames.set(n, r.slug);
}

// --- сырые списки конкурентов ---
const seeds = [];
if (fs.existsSync(discoveryDir)) {
  for (const f of fs.readdirSync(discoveryDir).filter((x) => x.endsWith(".json")).sort()) {
    const p = path.join(discoveryDir, f);
    let arr;
    try {
      const parsed = readJson(p);
      arr = Array.isArray(parsed) ? parsed : Array.isArray(parsed?.apps) ? parsed.apps : null;
    } catch (e) {
      console.error(`skip ${p}: не JSON (${e.message})`);
      continue;
    }
    if (!arr) {
      console.error(`skip ${p}: ожидается массив`);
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

// --- дедупликация среди конкурентов ---
const domRecords = new Map();
const nameRecords = new Map();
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

const domNames = new Set([...domRecords.values()].map((r) => normalizeName(r.name)));
const unique = [...domRecords.values()];
for (const [, rec] of nameRecords) {
  if (domNames.has(normalizeName(rec.name))) continue;
  unique.push(rec);
}

// --- деление на в-базе / новых ---
const inDb = [];
const fresh = [];
const usedSlugs = new Set(dbSlugs);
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

for (const rec of unique) {
  const dom = rec.domain || domainOf(rec.website);
  const norm = normalizeName(rec.name);
  const matchedSlug = (dom && dbDomains.get(dom)) || dbNames.get(norm) || null;
  if (matchedSlug || dbDomains.has(dom)) {
    inDb.push({ name: rec.name, website: rec.website, category: rec.category, note: rec.note, matchedSlug });
    continue;
  }
  fresh.push({
    slug: makeSlug(rec),
    name: rec.name,
    website: rec.website || "unknown",
    category: rec.category || "unknown",
    note: rec.note,
  });
}

// --- батчи новых ---
fs.mkdirSync(outDir, { recursive: true });
for (const f of fs.readdirSync(outDir)) {
  if (/^new-batch-.+\.json$/.test(f) || f === "match.json" || f === "new-batches.json") {
    fs.rmSync(path.join(outDir, f));
  }
}
const index = [];
for (let i = 0; i < fresh.length; i += BATCH_SIZE) {
  const id = `x${String(Math.floor(i / BATCH_SIZE) + 1).padStart(2, "0")}`;
  const chunk = fresh.slice(i, i + BATCH_SIZE);
  const rel = `${outDir.split(path.sep).join("/")}/new-batch-${id}.json`;
  fs.writeFileSync(path.join(outDir, `new-batch-${id}.json`), JSON.stringify(chunk, null, 2), "utf8");
  index.push({ id, path: rel, count: chunk.length });
}
fs.writeFileSync(path.join(outDir, "new-batches.json"), JSON.stringify(index, null, 2), "utf8");

const match = {
  totalSeeds: seeds.length,
  uniqueCompetitors: unique.length,
  newCount: fresh.length,
  inDbCount: inDb.length,
  batches: index.length,
  inDb,
};
fs.writeFileSync(path.join(outDir, "match.json"), JSON.stringify(match, null, 2), "utf8");

console.log(JSON.stringify({
  seeds: seeds.length,
  unique: unique.length,
  inDb: inDb.length,
  fresh: fresh.length,
  batches: index.length,
}));
