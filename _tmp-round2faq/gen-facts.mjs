// Генератор компактных фактов-листов для авторинга FAQ патчей (round 2).
import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1").replace(/\\/g, "/");
// root = D:/Projects/finance-apps-directory/
const read = (p) => JSON.parse(fs.readFileSync(root + p, "utf8"));
const trim = (s, n) => String(s || "").replace(/\s+/g, " ").trim().slice(0, n);

const osOf = (c) => {
  if (c.openSource === true) return "yes";
  if (c.openSource === false) {
    if (c.sourceAvailable) return "src-avail" + (c.sourceAvailableLicense ? "(" + c.sourceAvailableLicense + ")" : "");
    return "no";
  }
  return String(c.openSource);
};

const line = (slug, c, src) => [
  slug, "| " + (c?.name ?? "MISSING"),
  "| src:" + src,
  "| cat:" + (c?.category ?? "?"), "| price:" + (c?.pricingModel ?? "?"),
  "| plat:" + (c?.platforms || []).join(","),
  "| feats:" + (c?.features || []).join(","),
  "| os:" + osOf(c || {}),
  "| status:" + (c?.status || "active"),
  "| pd:" + trim(c?.priceDetails, 280),
  "| ds:" + trim(c?.descriptionShort, 230),
].join(" ");

const groups = read("data-site/compare-groups.json");
const db = read("database/apps.json");
const bySlug = new Map(db.map((a) => [a.slug, a]));

for (const g of groups) {
  const cards = new Map(g.cards.map((c) => [c.slug, c]));
  const out = [];
  for (const p of g.pairs) {
    for (const slug of [p.a, p.b]) {
      const c = cards.get(slug) || bySlug.get(slug);
      out.push(line(slug, c, cards.has(slug) ? "group-card" : "database"));
    }
    out.push("  --- pair end ---");
  }
  fs.writeFileSync(root + "_tmp-round2faq/facts-" + g.top + ".txt", out.join("\n"));
}
console.log("group facts files:", groups.length);

const digest = new Map();
const digestFiles = fs.readdirSync(root + "data-site/digest").filter((x) => x.endsWith(".json") && x !== "all-index.json");
// сначала индекс (даёт slug), затем детальные карточки по категориям перезаписывают
const idx = read("data-site/digest/all-index.json");
if (Array.isArray(idx)) for (const c of idx) if (c.slug) digest.set(c.slug, { ...c, _src: "all-index" });
for (const f of digestFiles) {
  const arr = read("data-site/digest/" + f);
  if (Array.isArray(arr)) for (const c of arr) if (c.slug && (c.priceDetails || c.descriptionShort)) digest.set(c.slug, { ...c, _src: f });
}
const legacyFiles = fs.readdirSync(root + "data-site").filter((f) => /^compare-legacy-texts.*\.json$/.test(f));
for (const lf of legacyFiles) {
  const pkg = read("data-site/" + lf);
  const slugs = new Set();
  for (const t of pkg.texts || []) { slugs.add(t.a); slugs.add(t.b); }
  const out = [];
  let miss = 0;
  for (const s of slugs) {
    const c = digest.get(s) || bySlug.get(s);
    if (!c) { out.push(s + " !!MISSING"); miss++; continue; }
    out.push(line(s, c, c._src || "database"));
  }
  fs.writeFileSync(root + "_tmp-round2faq/facts-" + lf.replace(".json", "") + ".txt", out.join("\n"));
  console.log(lf, "apps:", slugs.size, miss ? "MISSING:" + miss : "");
}
