#!/usr/bin/env node
/**
 * apply-status-verdicts.mjs — применяет вердикты веб-проверки статусов к
 * database/apps.json (и data/apps/), перегенерирует apps.csv. [--dry] — отчёт.
 *
 * ALIVE — ошибочный discontinued → active.
 * RENAMED — продукт поглощён/переименован: карточка остаётся со статусом
 *   discontinued и пояснением в verificationNotes (поиск «SigFig» должен
 *   находить ответ «теперь это Tandems», а не 404).
 * DEAD — подтверждённое закрытие: статус discontinued + пояснение.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dry = process.argv.includes("--dry");

const ALIVE = {
  "seedly-2": { year: 2026, note: "Verified 2026-11: seedly.sg fully functional." },
  alphawallet: { year: 2024, note: "Verified: site up, GitHub Android release v3.87 (2024-12)." },
  zapper: { year: 2026, note: "Verified 2026: zapper.xyz serves a live portfolio feed." },
  billiant: { year: 2026, note: "Verified 2026: site live and sales-oriented." },
  ellevest: { year: 2026, note: "Verified 2026: advisory/planning operating; automated investing was discontinued 2025-04 (accounts moved to Betterment)." },
  "nu-invest": { year: 2026, note: "Verified 2026: nu.com.br redirects to nubank.com.br; Nubank operating." },
};

const RENAMED = {
  sigfig: { newName: null, note: "Rebranded as Tandems (2025-09); the SigFig consumer product no longer exists under the old name." },
  bento: { newName: "U.S. Bank Spend Management", note: "Acquired by U.S. Bank; bentoforbusiness.com redirects to the U.S. Bank Spend Management page." },
  "visma-lnn": { newName: "Visma.net Payroll", note: "Visma Lønn end-of-life 2024-12-31; replaced by cloud Visma.net Payroll." },
  "mr-cooper": { newName: "Rocket Mortgage", note: "Rocket Companies acquisition closed 2025-10-01; mrcooper.com is a sunset page directing customers to Rocket." },
  accointing: { newName: "blockpit", note: "accointing.com 301-redirects to blockpit.io (Blockpit AG, the acquirer)." },
  flink: { newName: "Webull Mexico", note: "Acquired by Webull; Flink brand fully rebranded as Webull Mexico (2025-04)." },
};

const DEAD = {
  "yoroi-wallet": { fix: { latestVersion: null, yearLatestRelease: 2025 }, note: "Rebranded to SecondFi (2025-11) then wound down by EMURGO after a security incident; last release v5.9 (2025-06); no v7.0.5 exists." },
  tabtrader: { note: "Permanent shutdown reported 2026-08; site stale." },
  oxygen: { note: "Site shows 'Oxygen services are currently unavailable' (placeholder since 2025-10)." },
  "will-bank": { note: "Extrajudicial liquidation decreed by the Central Bank of Brazil 2026-01-21; site shows liquidator notices." },
  earlybird: { note: "Acquired by Acorns 2025-05; accounts closed 2025-06-23; earlybird.io parked." },
  finmark: { note: "Original Finmark product ended availability 2026-04-01 after the BILL acquisition (official cofounder letter)." },
  "small-world": { note: "Collapsed into administration 2024-06/07 (Guardian, MoneySavingExpert); domain now hosts unrelated content." },
  dosh: { note: "Consumer app decommissioned by Cardlytics 2025-02-28; dosh.com is a parked lander." },
  exmo: { note: "Closure announced 2026-07 after UK sanctions (2026-05-26); site shows wind-down and liquidation notices." },
  kuna: { note: "Official notice on kuna.io: trading ceased 2025-03-31, full shutdown 2025-04-30." },
  productiv: { note: "SaaS management platform sunset 2026-08 (access cut 2026-08-06)." },
  "irs-direct-file": { note: "IRS confirmed Direct File will not be available for the 2026 filing season; irs.gov/directfile returns 404." },
  "budget-zen": { note: "Developer statement: 'Budget Zen is no longer maintained' (GitHub, 2025-02)." },
};

const appsPath = path.join(root, "database", "apps.json");
const apps = JSON.parse(fs.readFileSync(appsPath, "utf8").replace(/^\uFEFF/, ""));
const bySlug = new Map(apps.map((a) => [a.slug, a]));
const report = { alive: [], renamed: [], dead: [], missing: [] };

function apply(slug, { status, note, fix = {}, newName = null }) {
  const a = bySlug.get(slug);
  if (!a) { report.missing.push(slug); return; }
  a.status = status;
  a.verificationNotes = note;
  for (const [k, v] of Object.entries(fix)) a[k] = v;
  if (newName) a.name = newName;
}

for (const [slug, v] of Object.entries(ALIVE)) {
  apply(slug, { status: "active", note: v.note, fix: (v.year && (bySlug.get(slug)?.yearLatestRelease || 0) < v.year) ? { yearLatestRelease: v.year } : {} });
  report.alive.push(slug);
}
for (const [slug, v] of Object.entries(RENAMED)) {
  apply(slug, { status: "discontinued", note: v.note, newName: v.newName });
  report.renamed.push(slug);
}
for (const [slug, v] of Object.entries(DEAD)) {
  apply(slug, { status: "discontinued", note: v.note, fix: v.fix || {} });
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
