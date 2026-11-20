#!/usr/bin/env node
/**
 * tops-v3-merge.mjs — мержит пул предотбора с кандидатами ресёрчеров.
 * Вход:  data-site/tops-v3-candidates-slim.json (детерминированный шортлист)
 *        data-site/tops-v3-research/<slug>.json  (кандидаты из внешних подборок)
 * Выход: data-site/tops-v3-pool/<slug>.json — {slug, title, onbalanceFits,
 *        incumbents, pool: [{slug, preScore, breakdown, source}]} (≤21 позиция)
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const slim = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops-v3-candidates-slim.json"), "utf8"));
const researchDir = path.join(root, "data-site", "tops-v3-research");
const outDir = path.join(root, "data-site", "tops-v3-pool");
fs.mkdirSync(outDir, { recursive: true });

let missingResearch = 0;
const lines = [];
for (const t of slim) {
  const pool = t.candidates.map((c) => ({ ...c, source: "shortlist" }));
  const inPool = new Set(pool.map((c) => c.slug));
  let added = 0;
  let skippedUnknown = 0;
  const rPath = path.join(researchDir, `${t.slug}.json`);
  if (fs.existsSync(rPath)) {
    const r = JSON.parse(fs.readFileSync(rPath, "utf8"));
    for (const rc of r.candidates || []) {
      if (added >= 5 || pool.length >= 21) break;
      if (!rc.slugIfKnown || inPool.has(rc.slugIfKnown)) continue;
      inPool.add(rc.slugIfKnown);
      pool.push({ slug: rc.slugIfKnown, preScore: null, breakdown: null, source: "research" });
      added += 1;
    }
    if ((r.candidates || []).some((c) => !c.slugIfKnown)) skippedUnknown = r.candidates.filter((c) => !c.slugIfKnown).length;
  } else {
    missingResearch += 1;
  }
  fs.writeFileSync(
    path.join(outDir, `${t.slug}.json`),
    JSON.stringify(
      { slug: t.slug, title: t.title, onbalanceFits: t.onbalanceFits, incumbents: t.incumbents, pool },
      null,
      1,
    ),
    "utf8",
  );
  lines.push(`${t.slug}: pool ${pool.length} (+${added} research${skippedUnknown ? `, ${skippedUnknown} вне базы` : ""})`);
}
console.log(JSON.stringify({ tops: slim.length, missingResearch }));
console.log(lines.join("\n"));
