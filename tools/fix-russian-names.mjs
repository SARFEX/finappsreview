#!/usr/bin/env node
/**
 * fix-russian-names.mjs — латинизирует кириллические имена карточек
 * (используются официальные латинские написания брендов), сливает дубль
 * «Мой налог» и откатывает коллизию accointing→blockpit. [--dry]
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dry = process.argv.includes("--dry");

const NAMES = {
  planfakt: "PlanFact",
  "sberbank-onlayn": "SberBank Online",
  "vtb-onlayn": "VTB Online",
  "alfa-bank": "Alfa-Bank",
  gazprombank: "Gazprombank",
  "rayffayzen-onlayn": "Raiffeisen Online Russia",
  sovkombank: "Sovcombank Online",
  "mts-bank": "MTS Money",
  "pochta-bank": "Post Bank Online",
  tochka: "Tochka",
  "ak-bars-onlayn": "Ak Bars Online",
  psb: "PSB",
  ubrir: "UBRD Mobile Bank",
  "houm-bank": "Home Bank",
  belarusbank: "Belarusbank",
  mbank: "Mbank",
  alif: "Alif",
  yunistrim: "Unistream",
  sbpey: "SBPay",
  yukassa: "YooKassa",
  robokassa: "Robokassa",
  prodamus: "Prodamus",
  split: "Split",
  halva: "Halva (Sovcombank)",
  "bks-mir-investitsiy": "BCS World of Investments",
  mosbirzha: "Moscow Exchange",
  alor: "Alor",
  drebedengi: "Drebedengi",
  "kontur-buhgalteriya": "Kontur Accounting",
  "kontur-elba": "Kontur Elba",
  "moe-delo": "Moe Delo",
  sbis: "Saby (SBIS)",
  moysklad: "MoySklad",
  "galaktika-erp": "Galaktika ERP",
  "moy-nalog": "Moy Nalog",
  "nalogi-fl": "Nalogi FL",
  "kontur-ekstern": "Kontur Extern",
  takskom: "Takskom",
  "yandeks-arenda": "Yandex Rent",
  evotor: "Evotor",
  knopka: "Knopka",
  buhsoft: "BukhSoft",
  ndflka: "NDFLka",
  "dzen-mani": "Dzen Money",
  monetal: "Monetal",
  "lubava-dohody-rashody": "Lubava",
  "dengi-ok": "Dengi OK",
  hanimani: "HoneyMoney",
  "domashnyaya-buhgalteriya": "Home Accounting",
  tyazhelovato: "Tyazhelovato",
  finolog: "Finolog",
};

// accointing поглощён blockpit, но имя "Blockpit" уже занято существующей карточкой:
// возвращаем оригинальное имя, ответ о ребрендинге — в verificationNotes (уже записан).
const REVERT = { accointing: "Accointing" };

// Дубль того же продукта (официальное приложение ФНС «Мой налог»): мёртвый/лишний
// дубль удаляется, данные переносятся в карточку с чистым slug.
const MERGE = [{ keep: "moy-nalog", drop: "moy-nalog-2" }];

const appsPath = path.join(root, "database", "apps.json");
const apps = JSON.parse(fs.readFileSync(appsPath, "utf8").replace(/^\uFEFF/, ""));
const bySlug = new Map(apps.map((a) => [a.slug, a]));
const isEmpty = (v) => v === undefined || v === null || v === "" ||
  (Array.isArray(v) && v.length === 0) || v === "unknown";

const report = { renamed: 0, reverted: [], merged: [] };

for (const [slug, name] of Object.entries(NAMES)) {
  const a = bySlug.get(slug);
  if (a && a.name !== name) { a.name = name; report.renamed += 1; }
}
for (const [slug, name] of Object.entries(REVERT)) {
  const a = bySlug.get(slug);
  if (a) { a.name = name; report.reverted.push(slug); }
}
for (const { keep, drop } of MERGE) {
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
  bySlug.delete(drop);
  report.merged.push({ keep, drop, ok: true });
}

const kept = apps.filter((a) => bySlug.has(a.slug));

// --- data-site пары ---
const pairsPath = path.join(root, "data-site", "compare-pairs.json");
const pairs = JSON.parse(fs.readFileSync(pairsPath, "utf8"));
const pairsKept = pairs.filter((p) => bySlug.has(p.aSlug) && bySlug.has(p.bSlug));
const droppedPairs = pairs.length - pairsKept.length;

// --- data/apps батчи ---
const appsDir = path.join(root, "data", "apps");
let partFilesTouched = 0;
const dropSet = new Set(MERGE.map((m) => m.drop));
const keptCards = new Map(kept.map((a) => [a.slug, a]));
const renameSlugs = new Set(Object.keys(NAMES));
if (fs.existsSync(appsDir)) {
  for (const f of fs.readdirSync(appsDir).filter((x) => x.endsWith(".json"))) {
    const p = path.join(appsDir, f);
    const arr = JSON.parse(fs.readFileSync(p, "utf8").replace(/^\uFEFF/, ""));
    if (!Array.isArray(arr)) continue;
    const touches = arr.some((r) => dropSet.has(r.slug) || renameSlugs.has(r.slug) || r.slug === "accointing");
    if (!touches) continue;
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
