#!/usr/bin/env node
// Read-only validation of the Monarch Money alternatives package.
// Mirrors the checks in tools/apply-alternatives.mjs (lines 46-81) without
// writing alternatives.json or the apply report.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const targets = JSON.parse(fs.readFileSync(path.join(root, "data-site", "alternatives-targets.json"), "utf8"));
const pkgPath = path.join(root, "data-site", "alternatives-content", "Monarch Money.json");
const pkg = JSON.parse(fs.readFileSync(pkgPath, "utf8")); // throws if not valid JSON

const bySlug = new Map(apps.map((a) => [a.slug, a]));
const problems = [];
const tag = pkg.target;

const target = targets.find((t) => t.name === pkg.targetName || (pkg.targetSlug && t.slug === pkg.targetSlug));
if (!target) problems.push("target not found in alternatives-targets.json");
if (!pkg.urlKey || !/^[a-z0-9-]{2,60}$/.test(pkg.urlKey)) problems.push(`urlKey invalid (${pkg.urlKey})`);
const n = Array.isArray(pkg.alternatives) ? pkg.alternatives.length : 0;
if (n < 6 || n > 12) problems.push(`alternatives must be 6..12 (got ${n})`);
const slugs = pkg.alternatives.map((a) => a.slug);
if (new Set(slugs).size !== slugs.length) problems.push("duplicate slugs in alternatives");
for (const s of slugs) {
  const app = bySlug.get(s);
  if (!app) problems.push(`slug outside database: ${s}`);
  else if (app.status === "discontinued") problems.push(`discontinued slug: ${s}`);
  else if (pkg.targetSlug && s === pkg.targetSlug) problems.push(`alternative equals target: ${s}`);
}
for (const a of pkg.alternatives) {
  if (!a.blurb || a.blurb.trim().length < 60) problems.push(`blurb too short for ${a.slug} (${a.blurb ? a.blurb.trim().length : 0})`);
  if (!a.bestFor || a.bestFor.trim().length < 15) problems.push(`bestFor too short for ${a.slug}`);
}
if (!pkg.title || pkg.title.length < 15 || pkg.title.length > 70) problems.push(`title out of 15..70 (${pkg.title ? pkg.title.length : 0})`);
if (!pkg.description || pkg.description.length < 70 || pkg.description.length > 170) problems.push(`description out of 70..170 (${pkg.description ? pkg.description.length : 0})`);
if (!pkg.intro || pkg.intro.trim().length < 200) problems.push(`intro too short (${pkg.intro ? pkg.intro.trim().length : 0})`);
if (!Array.isArray(pkg.faq) || pkg.faq.length < 3 || pkg.faq.length > 6) problems.push(`faq must be 3..6 (got ${pkg.faq ? pkg.faq.length : 0})`);
else for (const item of pkg.faq) {
  if (!item.q || item.q.length < 15) problems.push("faq question too short");
  if (!item.a || item.a.length < 40) problems.push("faq answer too short");
}
const ob = bySlug.get("onbalance");
const targetCard = pkg.targetSlug ? bySlug.get(pkg.targetSlug) : null;
const personalTarget = (targetCard && ["budgeting", "personal-finance"].includes(targetCard.category || "")) || pkg.targetName === "Mint";
if (ob && ob.status !== "discontinued" && personalTarget && !slugs.includes("onbalance")) {
  problems.push("personal-finance target without onbalance among alternatives");
}
if (!Array.isArray(pkg.sources) || pkg.sources.length === 0) problems.push("sources missing");

console.log(JSON.stringify({
  targetFound: !!target,
  urlKey: pkg.urlKey,
  alternatives: n,
  faqCount: pkg.faq.length,
  titleLen: pkg.title.length,
  descriptionLen: pkg.description.length,
  introLen: pkg.intro.trim().length,
  minBlurbLen: Math.min(...pkg.alternatives.map((a) => a.blurb.trim().length)),
  minBestForLen: Math.min(...pkg.alternatives.map((a) => a.bestFor.trim().length)),
  sources: pkg.sources.length,
  onbalanceIncluded: slugs.includes("onbalance"),
  targetCategory: targetCard ? targetCard.category : null,
  problems: problems.length,
}, null, 1));
for (const p of problems) console.error("PROBLEM: " + p);
process.exitCode = problems.length ? 1 : 0;
