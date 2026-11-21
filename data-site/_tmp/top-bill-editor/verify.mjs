// Verification for the rewritten top-best-bill-reminder-apps content.
// Replicates the 12-gram logic of tools/check-uniqueness.mjs with the draft
// applied, plus constraint checks from the ask.
import fs from "node:fs";
import path from "node:path";

const root = path.resolve(process.cwd());
const draft = JSON.parse(fs.readFileSync(path.join(root, "data-site/_tmp/top-bill-editor/draft.json"), "utf8"));
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site/tops.json"), "utf8"));
const pairs = JSON.parse(fs.readFileSync(path.join(root, "data-site/compare-pairs.json"), "utf8"));
const orig = JSON.parse(fs.readFileSync(path.join(root, "data-site/tops-content/top-best-bill-reminder-apps.json"), "utf8"));

const SLUG = "top-best-bill-reminder-apps";
const words = (s) => String(s || "").toLowerCase().match(/[a-z0-9']+/g) || [];
const gramsOf = (s) => {
  const w = words(s);
  const out = [];
  for (let i = 0; i + 12 <= w.length; i++) out.push(w.slice(i, i + 12).join(" "));
  return out;
};

// Simulate: apply draft intro/why/faq to the target page
const applied = tops.map((t) =>
  t.slug === SLUG ? { ...t, intro: draft.intro, why: draft.why, faq: draft.faq } : t
);

const grams = new Map();
const addGrams = (key, text) => {
  for (const g of gramsOf(text)) {
    if (!grams.has(g)) grams.set(g, []);
    grams.get(g).push(key);
  }
};
for (const p of pairs) {
  addGrams(`compare:${[p.aSlug, p.bSlug].sort().join("-vs-")}`,
    [p.why, p.verdict, ...(p.keyDifferences || []), p.pickAIf, p.pickBIf].join(" "));
}
for (const t of applied) {
  addGrams(`top:${t.slug}`, [t.intro, t.why, ...(t.faq || []).map((f) => f.a)].join(" "));
}

const offenders = new Map();
for (const [g, keys] of grams) {
  const uniq = [...new Set(keys)];
  if (uniq.length > 1) for (const k of uniq) {
    if (!offenders.has(k)) offenders.set(k, []);
    offenders.get(k).push(g);
  }
}
const targetOff = offenders.get(`top:${SLUG}`);
console.log("== 12-gram collisions for top:" + SLUG + " ==");
if (!targetOff) console.log("PASS: no 12-gram of the draft text appears on any other page (tops+compares)");
else {
  console.log("FAIL:", targetOff.length, "colliding grams");
  for (const g of targetOff.slice(0, 20)) console.log("  -", g);
}

// Constraint checks
const fails = [];
const ok = (cond, msg) => { if (!cond) fails.push(msg); console.log((cond ? "PASS" : "FAIL") + ": " + msg); };

ok(draft.intro.length >= 200, `intro length ${draft.intro.length} >= 200`);
ok(draft.intro.split("\n\n").length >= 2, `intro paragraphs: ${draft.intro.split("\n\n").length}`);
ok(draft.why.length > 0, `why length ${draft.why.length}`);
const wSent = draft.why.split(/(?<=[.!?])\s+/).length;
console.log(`INFO: why sentences ~${wSent}`);
ok(draft.faq.length >= 3 && draft.faq.length <= 5, `faq count ${draft.faq.length} in 3..5`);

const order = orig.order;
ok(JSON.stringify(draft.apps.map(a => a.slug)) === JSON.stringify(order), "apps slugs == order");
ok(JSON.stringify(draft.top3.map(t => t.slug)) === JSON.stringify(orig.top3.map(t => t.slug)), "top3 slugs unchanged");
for (let i = 0; i < 3; i++) {
  ok(JSON.stringify(draft.top3[i]) === JSON.stringify(draft.apps[i]), `top3[${i}] === apps[${i}] (duplicate requirement)`);
}
for (const a of draft.apps) {
  ok(a.whyHere.length >= 50, `${a.slug} whyHere ${a.whyHere.length} >= 50`);
  ok(a.strengths.length >= 2 && a.strengths.length <= 3, `${a.slug} strengths ${a.strengths.length} in 2..3`);
  ok(a.lacked.length >= 15, `${a.slug} lacked ${a.lacked.length} >= 15`);
}
const banned = /carries no rank|editorial pick without a rank/i;
const allText = JSON.stringify(draft);
ok(!banned.test(allText), "no banned 'carries no rank / editorial pick without a rank' formula");
ok(draft.intro.toLowerCase().indexOf("monarch") === -1 && draft.intro.toLowerCase().indexOf("rocket") === -1 && draft.intro.toLowerCase().indexOf("simplifi") === -1 && draft.intro.toLowerCase().indexOf("bobby") === -1 && draft.intro.toLowerCase().indexOf("wallos") === -1, "intro lists no apps");
const paaQs = ["What happened to the Prism bill pay app?","What is the best free bill tracker app?","Do I need a bill tracker app if I use autopay?","What is the difference between a bill tracker and a subscription tracker?","Can one app do bills, subscriptions and spending?","Is there a free bill reminder app that doesn't require linking a bank account?"];
ok(draft.faq.every(f => paaQs.includes(f.q)), "all faq questions come from the paa list");

// Fact spot-checks against digest cards
const digest = {};
for (const f of ["personal-finance", "budgeting"]) {
  let data = JSON.parse(fs.readFileSync(path.join(root, `data-site/digest/${f}.json`), "utf8"));
  if (!Array.isArray(data)) data = data.apps || data.cards || data.items || [];
  for (const a of data) digest[a.slug] = { ...a, _file: f };
}
const facts = [
  ["monarch-money", "4.89", "appStoreRating"], ["monarch-money", 116321, "ratingsCount", "roughly 116,000"],
  ["monarch-money", "cashflowProjection", "features", "cash-flow projection"], ["monarch-money", "sharedAccess", "features", "shared access"],
  ["rocket-money", "4.5", "googlePlayRating"], ["rocket-money", 141000, "ratingsCount", "roughly 141,000"],
  ["quicken-simplifi", "4.54", "appStoreRating"], ["quicken-simplifi", "November 29, 2026", "priceDetails"],
  ["bobby", "4.75", "appStoreRating"], ["bobby", 8029, "ratingsCount", "roughly 8,000"],
  ["bobby", "offlineMode", "features", "offline mode"], ["wallos", "multiCurrency", "features", "multi-currency"], ["wallos", "budgeting", "features", "budget"],
];
for (const [slug, needle, field, rounded] of facts) {
  const card = digest[slug];
  const raw = card ? JSON.stringify(card[field]) : null;
  const inCard = raw && raw.toLowerCase().includes(String(needle).toLowerCase());
  const inDraft = allText.toLowerCase().includes((rounded || needle).toLowerCase());
  ok(card && inCard && inDraft, `fact ${slug}/${field}: "${needle}" in digest card=${!!inCard}, used in draft as "${rounded || needle}"=${inDraft}`);
}
ok(allText.includes("134 apps carry it, 132 of them active"), "why keeps catalog counts from original why (134 carried / 132 active)");

console.log("\n== RESULT ==");
console.log(fails.length === 0 ? "ALL CONSTRAINT CHECKS PASS" : `FAILURES: ${fails.length}`);
for (const f of fails) console.log("  -", f);
