#!/usr/bin/env node
/**
 * apply-old-apps-verdicts.mjs — вердикты проверки 15 старых unknown-приложений.
 * alive → active (+год/сайт по доказательствам); renamed → активен под новым
 * брендом (сайт по проверке); dead → discontinued + пояснение. [--dry]
 * toptracker пропущен: карточка удалена ранее как не-финансовая (трекер времени).
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dry = process.argv.includes("--dry");

const ALIVE = {
  "1money": { year: 2026, note: "Verified 2026-02: Google Play listing active (PixelRush), v3.6.1 released 2026-02-26." },
  "financial-soccer": { year: 2026, note: "Verified 2026: financialsoccer.com live and playable, footer (c) 2026 Visa." },
  flectra: { year: 2026, website: "https://flectrahq.com", note: "flectra.com is dead; the product lives at flectrahq.com, GitHub active (2026-05)." },
  "jiwa-financials": { year: 2025, note: "Verified: jiwa.com.au active, news content dated 2025-11-30." },
  kachinga: { year: 2026, note: "Verified 2026: kachinga.com live (allowance app + prepaid card)." },
  finalino: { year: 2025, note: "Verified 2025: German Taschengeld app by Finatix live on Google Play." },
  zenvesto: { year: 2026, note: "Verified 2026: portfolio tracker operational (promoted 2026-05)." },
  mywallst: { year: 2026, note: "Verified 2026: mywallst.com active, fresh content 2026-10/11." },
};

const RENAMED = {
  "teampay-2": {
    status: "active",
    fix: { website: "https://app.teampay.co" },
    note: "Acquired by Paystand (2024-04); teampay.com is down, the product operates as Teampay by Paystand at app.teampay.co.",
  },
};

const DEAD = {
  "complete-id": { note: "Closed to new enrollments (2026 reviews); existing Costco members retain access." },
  "star-banks-adventure": { note: "Absent from the US App Store; starbanksadventure.com unresponsive (last availability ~2021)." },
  moneybhai: { note: "moneybhai.moneycontrol.com redirects to the Moneycontrol homepage; game shut down after the SEBI 2024 circular." },
  equitysim: { note: "equitysim.com redirects to the founder's personal site; product defunct since ~2022." },
  woli: { note: "Service termination notice: announced 2025-06-12, services ceased 2025-08-13." },
};

const appsPath = path.join(root, "database", "apps.json");
const apps = JSON.parse(fs.readFileSync(appsPath, "utf8").replace(/^\uFEFF/, ""));
const bySlug = new Map(apps.map((a) => [a.slug, a]));
const report = { alive: [], renamed: [], dead: [], skipped: [] };

function apply(slug, { status, note, fix = {} }) {
  const a = bySlug.get(slug);
  if (!a) { report.skipped.push(slug + " (нет карточки)"); return; }
  a.status = status;
  a.verificationNotes = note;
  for (const [k, v] of Object.entries(fix)) a[k] = v;
}

for (const [slug, v] of Object.entries(ALIVE)) {
  const a = bySlug.get(slug);
  if (!a) { report.skipped.push(slug); continue; }
  apply(slug, { status: "active", note: v.note, fix: { ...(v.website ? { website: v.website } : {}), ...((v.year && (a.yearLatestRelease || 0) < v.year) ? { yearLatestRelease: v.year } : {}) } });
  report.alive.push(slug);
}
for (const [slug, v] of Object.entries(RENAMED)) {
  const a = bySlug.get(slug);
  if (!a) { report.skipped.push(slug); continue; }
  apply(slug, v);
  report.renamed.push(slug);
}
for (const [slug, v] of Object.entries(DEAD)) {
  const a = bySlug.get(slug);
  if (!a) { report.skipped.push(slug); continue; }
  apply(slug, { status: "discontinued", note: v.note });
  report.dead.push(slug);
}

// --- data/apps синхронизация ---
const appsDir = path.join(root, "data", "apps");
let partFilesTouched = 0;
const touched = new Set([...Object.keys(ALIVE), ...Object.keys(RENAMED), ...Object.keys(DEAD)].filter((s) => bySlug.has(s)));
if (fs.existsSync(appsDir)) {
  for (const f of fs.readdirSync(appsDir).filter((x) => x.endsWith(".json"))) {
    const p = path.join(appsDir, f);
    const arr = JSON.parse(fs.readFileSync(p, "utf8").replace(/^\uFEFF/, ""));
    if (!Array.isArray(arr) || !arr.some((r) => touched.has(r.slug))) continue;
    for (const r of arr) {
      const updated = bySlug.get(r.slug);
      if (updated && touched.has(r.slug)) Object.assign(r, updated);
    }
    if (!dry) fs.writeFileSync(p, JSON.stringify(arr, null, 1), "utf8");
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
  fs.writeFileSync(appsPath, JSON.stringify(apps, null, 1), "utf8");
  const schema = JSON.parse(fs.readFileSync(path.join(root, "schema", "criteria.json"), "utf8"));
  const fieldOrder = (schema.fields || []).map((f) => f.key).filter(Boolean);
  const extras = [...new Set(apps.flatMap((r) => Object.keys(r)))].filter((k) => !fieldOrder.includes(k));
  const cols = [...fieldOrder, ...extras];
  const rows = [cols.join(",")].concat(apps.map((r) => cols.map((c) => csvCell(r[c])).join(",")));
  fs.writeFileSync(path.join(root, "database", "apps.csv"), `\uFEFF${rows.join("\r\n")}`, "utf8");
}

console.log(JSON.stringify({ dry, partFilesTouched, report }, null, 1));
