import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const pairs = JSON.parse(fs.readFileSync(root + "data-site/compare-pairs.json", "utf8"));

const cnt = (s) => (String(s || "").match(/\$59/g) || []).length;
const gm = pairs.find((p) => p.aSlug === "gnucash" && p.bSlug === "manager");
const fm = pairs.find((p) => p.aSlug === "frappe-books" && p.bSlug === "manager");
console.log("gnucash|manager: $59 in why/verdict/keyDiff/desc/pick:", cnt(gm.why), cnt(gm.verdict), cnt(gm.keyDifferences.join(" ")), cnt(gm.description), cnt(gm.pickAIf + gm.pickBIf));
console.log("frappe|manager:  $59 in why/verdict/keyDiff/desc/pick:", cnt(fm.why), cnt(fm.verdict), fm.keyDifferences.join(" ").match(/\$59/g)?.length || 0, cnt(fm.description), cnt(fm.pickAIf + fm.pickBIf));

const de = pairs.find((p) => p.aSlug === "dext" && p.bSlug === "expensify");
console.log("dext|expensify: open-source phrase in why+keyDiffs:", (de.why + de.keyDifferences.join(" ")).match(/publishes its source code/g)?.length);
console.log("dext|expensify: why sentences:", de.why.split(/(?<=[.!?])\s+/).map((s) => s.split(/\s+/).length).join(","));

const withFaq = pairs.filter((p) => Array.isArray(p.faq));
console.log("pairs with faq:", withFaq.length, "of", pairs.length, "| sizes:", [...new Set(withFaq.map((p) => p.faq.length))].join(","));
const bad = [];
for (const p of withFaq) for (const it of p.faq) if (it.q.trim().length < 15 || it.a.trim().length < 40) bad.push(p.aSlug + "|" + p.bSlug);
console.log("faq validation violations in DB:", bad.length ? bad.join(", ") : "none");

// R9 проверка tops.json
const tops = JSON.parse(fs.readFileSync(root + "data-site/tops.json", "utf8"));
const t = tops.find((x) => x.slug === "top-free-offline-finance-trackers");
console.log("R9: top3 =", t.top3.map((p) => p.slug).join(","), "| onbalance order pos:", t.order.indexOf("onbalance") + 1, "| apps has onbalance:", t.apps.some((a) => a.slug === "onbalance"));
// остальные топы не задеты: order/top3 на месте
for (const slug of ["top-offline-business-accounting", "top-open-core-business-accounting", "top-corporate-spend-management"]) {
  const x = tops.find((y) => y.slug === slug);
  console.log("untouched check:", slug, "order:", x.order.length, "top3:", x.top3.map((p) => p.slug).join(","));
}
