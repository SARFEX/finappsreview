// One-off validation of data-site/tops-content/top-net-worth-investment-trackers.json
// Mirrors every check in tools/apply-tops-content.mjs WITHOUT merging into tops.json.
const fs = require("fs");
const path = require("path");
const root = "D:/Projects/finance-apps-directory";
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));
const pkg = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops-content", "top-net-worth-investment-trackers.json"), "utf8"));
const catsSrc = fs.readFileSync(path.join(root, "site", "src", "data", "categories.ts"), "utf8");
const labelsBlock = catsSrc.match(/FEATURE_LABELS[^=]*=\s*\{([\s\S]*?)\n\}/);
const validFeatures = new Set([...(labelsBlock ? labelsBlock[1].matchAll(/([a-zA-Z]+)\s*:/g) : [])].map(m => m[1]));

const bySlug = new Map(apps.map(a => [a.slug, a]));
const problems = [];
const ok = (cond, msg) => { console.log((cond ? "PASS" : "FAIL") + "  " + msg); if (!cond) problems.push(msg); };

console.log("== lengths ==");
console.log("title:", pkg.title.length, "|", pkg.title);
console.log("description:", pkg.description.length, "|", pkg.description);
console.log("intro:", pkg.intro.length);
console.log("order:", pkg.order.length, "entries");

ok(pkg.slug && !!tops.find(t => t.slug === pkg.slug), "slug exists in tops.json");
ok(Array.isArray(pkg.order) && pkg.order.length >= 5 && pkg.order.length <= 25, `order is 5..25 (now ${pkg.order.length})`);
ok(new Set(pkg.order).size === pkg.order.length, "no duplicates in order");
for (const s of pkg.order) {
  const app = bySlug.get(s);
  ok(!!app, `order slug in database: ${s}`);
  if (app) ok(app.status !== "discontinued", `order slug not discontinued: ${s} (${app.status})`);
}
ok(Array.isArray(pkg.top3) && pkg.top3.length === 3, "top3 has exactly 3 items");
pkg.top3.forEach((t3, i) => {
  ok(pkg.order[i] === t3.slug, `top3[${i}] (${t3.slug}) matches order[${i}] (${pkg.order[i]})`);
  ok(t3.whyHere && t3.whyHere.trim().length >= 40, `whyHere >= 40 chars for ${t3.slug} (${t3.whyHere.trim().length})`);
  const sentences = t3.whyHere.split(/[.!?]+(?:\s|$)/).filter(s => s.trim()).length;
  console.log(`      whyHere sentences (${t3.slug}): ~${sentences}`);
  ok(Array.isArray(t3.strengths) && t3.strengths.length >= 2, `strengths >= 2 for ${t3.slug} (${t3.strengths.length})`);
  ok(t3.lacked && t3.lacked.trim().length >= 15, `lacked >= 15 chars for ${t3.slug} (${t3.lacked.trim().length})`);
  ok(bySlug.has(t3.slug), `top3 slug in database: ${t3.slug}`);
});
ok(pkg.title && pkg.title.length >= 10 && pkg.title.length <= 70, `title 10..70 (${pkg.title.length})`);
ok(pkg.description && pkg.description.length >= 70 && pkg.description.length <= 170, `description 70..170 (${pkg.description.length})`);
ok(pkg.intro && pkg.intro.trim().length >= 120, `intro >= 120 (${pkg.intro.trim().length})`);
ok(Array.isArray(pkg.faq) && pkg.faq.length >= 3 && pkg.faq.length <= 6, `faq 3..6 items (${pkg.faq.length})`);
for (const item of pkg.faq) {
  ok(item.q && item.q.length >= 15, `faq q >= 15 (${item.q.length}): ${item.q.slice(0, 50)}`);
  ok(item.a && item.a.length >= 40, `faq a >= 40 (${item.a.length}): ${item.q.slice(0, 50)}`);
}
if (pkg.criteriaFeatures !== undefined) {
  for (const f of pkg.criteriaFeatures) ok(validFeatures.has(f), `criteriaFeature key valid: ${f}`);
}
// onbalance conditional requirement (apply tool lines 93-103)
const ob = bySlug.get("onbalance");
const top = tops.find(t => t.slug === pkg.slug);
const feats = Array.isArray(pkg.criteriaFeatures) ? pkg.criteriaFeatures : (top.criteria.features || []);
const fitFeatures = feats.every(x => Array.isArray(ob.features) && ob.features.includes(x));
const fitPricing = (pkg.pricingModel ?? top.criteria.pricingModel) === ob.pricingModel;
const fitCategory = (pkg.criteriaCategory ?? top.criteria.category) ? (pkg.criteriaCategory ?? top.criteria.category) === ob.category : true;
if (fitFeatures && fitPricing && fitCategory) ok(pkg.order.includes("onbalance"), "onbalance in order (required)");
else console.log("INFO  onbalance requirement not triggered (fitFeatures=" + fitFeatures + " fitPricing=" + fitPricing + ") — onbalance present in order anyway: " + pkg.order.includes("onbalance"));
// rendering check: which order entries will actually match the FINAL criteria on the site
const finalFeatures = pkg.criteriaFeatures ?? top.criteria.features;
const finalPricing = pkg.pricingModel ?? top.criteria.pricingModel;
const finalCategory = pkg.criteriaCategory ?? top.criteria.category;
const matched = s => {
  const a = bySlug.get(s);
  return finalFeatures.every(f => a.features.includes(f)) &&
    (!finalPricing || a.pricingModel === finalPricing) &&
    (!finalCategory || a.category === finalCategory);
};
const visible = pkg.order.filter(matched);
const hidden = pkg.order.filter(s => !matched(s));
console.log("INFO  order entries matching final criteria (visible ranks): " + visible.join(", "));
console.log("INFO  order entries NOT matching final criteria (dropped from ranked list by site/src/pages/top/[slug].astro): " + hidden.join(", "));
// free/freemium sanity for features cited in copy
for (const s of ["copilot-money", "quicken-simplifi-3", "moneywiz", "capitally", "origin"]) {
  const a = bySlug.get(s);
  ok(a.features.includes("netWorth") && a.features.includes("investmentTracking"), `${s} has netWorth+investmentTracking`);
}
ok(Array.isArray(pkg.sources) && pkg.sources.length > 0, `sources present (${pkg.sources.length})`);
console.log(problems.length === 0 ? "\nALL CHECKS PASSED" : `\nPROBLEMS: ${problems.length}`);
process.exitCode = problems.length ? 1 : 0;
