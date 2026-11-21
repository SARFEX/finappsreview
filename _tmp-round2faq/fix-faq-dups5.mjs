// Пятая порция: Hunter Vault / Goodbudget / SAP-ERP / onbalance-free / Saxo custody.
import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const keyOf = (a, b) => [a, b].sort().join("|");

const edits = [
  {
    file: "data-site/compare-texts/top-gamified-finance-apps.json",
    pair: "fortune-city|hunter-vault",
    from: "Hunter Vault: its Awakened Hunter premium is a one-time $15.99 purchase with no subscription.",
    to: "Hunter Vault: its Awakened Hunter premium is bought once for $15.99 — a subscription never enters the picture.",
  },
  {
    file: "data-site/compare-texts/top-gamified-finance-apps.json",
    pair: "hunter-vault|modak",
    from: "Hunter Vault's Awakened Hunter premium is a one-time $15.99 purchase — explicitly no subscription.",
    to: "Hunter Vault sells Awakened Hunter as a single $15.99 payment, and the app states there is no subscription.",
  },
  {
    file: "data-site/compare-texts/top-debt-payoff-apps-freemium.json",
    pair: "hunter-vault|pocketguard",
    from: "Hunter Vault's Awakened Hunter premium is a one-time $15.99 purchase with no subscription, and its free core works offline without an account.",
    to: "Hunter Vault's premium (Awakened Hunter) costs $15.99 once and never renews; its free core works offline without an account.",
  },
  {
    file: "data-site/compare-texts/top-free-budgeting-with-goals.json",
    pair: "banzai|goodbudget",
    from: "Free with 10 regular and 10 annual envelopes, 1 account, 2 devices and 1 year of history; Premium is $10/month or $80/year with US bank auto-sync and unlimited envelopes. Banzai is free for its audience.",
    to: "The free plan holds 10 regular plus 10 annual envelopes on 1 account across 2 devices with 1 year of history; Premium ($10/month or $80/year) adds US bank auto-sync and unlimited envelopes. Banzai costs its audience nothing.",
  },
  {
    file: "data-site/compare-texts/top-corporate-spend-management.json",
    pair: "ramp|sap-concur",
    from: "deep integration with SAP ERP/S/4HANA and other financial systems is its defining trait",
    to: "deep integration with SAP ERP/S/4HANA and other financial systems is what sets it apart",
  },
  {
    file: "data-site/compare-texts/top-expense-report-scanners.json",
    pair: "dext|sap-concur",
    from: "deep integration with SAP ERP/S/4HANA and other financial systems is its defining trait",
    to: "SAP ERP/S/4HANA and other financial systems integrate deeply — that is Concur's defining trait",
  },
  {
    file: "data-site/compare-texts/top-corporate-spend-management.json",
    pair: "brex|sap-concur",
    from: "integration with SAP ERP/S/4HANA and other financial systems is its core strength",
    to: "SAP ERP/S/4HANA and other financial systems are where Concur integrates deepest",
  },
  {
    file: "data-site/compare-texts/top-net-worth-investment-trackers.json",
    pair: "monarch-money|onbalance",
    from: "onbalance — no price, no ads, no in-app purchases on either store.",
    to: "onbalance costs nothing — its store pages carry no price tag, no ads and no purchases.",
  },
  {
    file: "data-site/compare-texts/top-corporate-spend-management.json",
    pair: "bakuraku|onbalance",
    from: "onbalance — no price, no ads, no in-app purchases on either store.",
    to: "onbalance is free — neither store page lists a price, an ad or a purchase.",
  },
  {
    file: "data-site/compare-texts/top-free-trading-portfolio-analytics.json",
    pair: "saxo|webull",
    from: "a custody fee of 0.15%, 0.12% or 0.09% per year depending on tier (Classic, Platinum, VIP)",
    to: "custody costs 0.15% yearly on Classic, 0.12% on Platinum and 0.09% on VIP",
  },
];

let ok = 0;
const problems = [];
for (const e of edits) {
  const pkg = JSON.parse(fs.readFileSync(root + e.file, "utf8"));
  const t = (pkg.texts || []).find((x) => keyOf(x.a, x.b) === keyOf(...e.pair.split("|")));
  if (!t) { problems.push(e.file + " " + e.pair + ": pair not found"); continue; }
  const item = (t.faq || []).find((x) => x.a.includes(e.to));
  if (item) { ok++; continue; }
  const src = (t.faq || []).find((x) => x.a.includes(e.from));
  if (!src) { problems.push(e.file + " " + e.pair + ": fragment not found: " + e.from.slice(0, 70)); continue; }
  src.a = src.a.replace(e.from, e.to);
  ok++;
  const raw = fs.readFileSync(root + e.file, "utf8");
  const m = raw.match(/\n( +)"texts"/);
  fs.writeFileSync(root + e.file, JSON.stringify(pkg, null, m ? m[1].length - 1 : 1), "utf8");
}
console.log("rephrased:", ok, "of", edits.length);
for (const p of problems) console.error("PROBLEM: " + p);
if (problems.length) process.exitCode = 1;
