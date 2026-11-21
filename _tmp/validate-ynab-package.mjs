// Read-only replica of tools/apply-alternatives.mjs checks for ONE package.
// No writes: run with `node _tmp/validate-ynab-package.mjs`
import fs from "node:fs";
import path from "node:path";

const root = path.resolve("D:/Projects/finance-apps-directory");
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const targets = JSON.parse(fs.readFileSync(path.join(root, "data-site", "alternatives-targets.json"), "utf8"));
const pkg = JSON.parse(fs.readFileSync(path.join(root, "data-site", "alternatives-content", "YNAB.json"), "utf8"));
const bySlug = new Map(apps.map((a) => [a.slug, a]));
const problems = [];
const tag = pkg.target || "YNAB.json";

const target = targets.find((t) => t.name === pkg.targetName || (pkg.targetSlug && t.slug === pkg.targetSlug));
if (!target) problems.push(`${tag}: target не найден в alternatives-targets.json`);
if (!pkg.urlKey || !/^[a-z0-9-]{2,60}$/.test(pkg.urlKey)) problems.push(`${tag}: urlKey некорректен (${pkg.urlKey})`);
if (!Array.isArray(pkg.alternatives) || pkg.alternatives.length < 6 || pkg.alternatives.length > 12) {
  problems.push(`${tag}: alternatives должен быть 6..12 (сейчас ${Array.isArray(pkg.alternatives) ? pkg.alternatives.length : "нет"})`);
}
const slugs = (pkg.alternatives || []).map((a) => a.slug);
if (new Set(slugs).size !== slugs.length) problems.push(`${tag}: дубликаты в alternatives`);
for (const s of slugs) {
  const app = bySlug.get(s);
  if (!app) problems.push(`${tag}: alternatives содержит slug вне базы: ${s}`);
  else if (app.status === "discontinued") problems.push(`${tag}: alternatives содержит discontinued: ${s}`);
  else if (pkg.targetSlug && s === pkg.targetSlug) problems.push(`${tag}: альтернатива совпадает с целью: ${s}`);
}
for (const a of pkg.alternatives || []) {
  if (!a.blurb || a.blurb.trim().length < 60) problems.push(`${tag}: blurb для ${a.slug} короче 60 символов`);
  if (!a.bestFor || a.bestFor.trim().length < 15) problems.push(`${tag}: bestFor для ${a.slug} короче 15 символов`);
}
if (!pkg.title || pkg.title.length < 15 || pkg.title.length > 70) problems.push(`${tag}: title должен быть 15..70 символов`);
if (!pkg.description || pkg.description.length < 70 || pkg.description.length > 170) problems.push(`${tag}: description должен быть 70..170 символов`);
if (!pkg.intro || pkg.intro.trim().length < 200) problems.push(`${tag}: intro короче 200 символов`);
if (pkg.faq !== undefined) {
  if (!Array.isArray(pkg.faq) || pkg.faq.length < 3 || pkg.faq.length > 6) problems.push(`${tag}: faq должен быть 3..6 вопросов`);
  else for (const item of pkg.faq) {
    if (!item.q || item.q.length < 15) problems.push(`${tag}: вопрос faq слишком короткий`);
    if (!item.a || item.a.length < 40) problems.push(`${tag}: ответ faq слишком короткий`);
  }
}
// onbalance обязан быть среди альтернатив «личных» целей
const ob = bySlug.get("onbalance");
const targetCard = pkg.targetSlug ? bySlug.get(pkg.targetSlug) : null;
const personalTarget = (targetCard && ["budgeting", "personal-finance"].includes(targetCard.category || "")) || pkg.targetName === "Mint";
if (ob && ob.status !== "discontinued" && personalTarget && !slugs.includes("onbalance")) {
  problems.push(`${tag}: цель — личные финансы/бюджетинг, onbalance должен быть среди альтернатив`);
}
console.log(JSON.stringify({
  target: pkg.target,
  urlKey: pkg.urlKey,
  matchedTarget: target ? { slug: target.slug, name: target.name } : null,
  titleLen: pkg.title?.length,
  descriptionLen: pkg.description?.length,
  introLen: pkg.intro?.trim().length,
  altCount: pkg.alternatives?.length,
  blurbLens: (pkg.alternatives || []).map((a) => a.blurb.trim().length),
  bestForLens: (pkg.alternatives || []).map((a) => a.bestFor.trim().length),
  faqCount: pkg.faq?.length,
  sourcesCount: pkg.sources?.length,
  problems,
}, null, 1));
process.exitCode = problems.length ? 1 : 0;
