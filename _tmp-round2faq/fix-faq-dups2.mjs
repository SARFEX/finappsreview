// Вторая порция: исправляет неверные цели в fix-faq-dups (пара была в другом
// пакете) и оставшиеся повторы в засеянных раундом-1 ответах.
import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const keyOf = (a, b) => [a, b].sort().join("|");

const edits = [
  {
    file: "data-site/compare-texts/top-subscription-trackers-offline.json",
    pair: "cashew|cashjot",
    from: "Cashew Pro at $1.49/month versus CashJot Plus at $2.99/month — Cashew also offers $11.99/year and a $19.99 lifetime, against CashJot's $14.99/year and $29.99 lifetime.",
    to: "Cashew Pro asks $1.49 monthly against CashJot Plus at $2.99 — annually Cashew takes $11.99 with a $19.99 forever option, while CashJot wants $14.99 or $29.99 for lifetime.",
  },
  {
    file: "data-site/compare-texts/top-free-offline-finance-trackers.json",
    pair: "monefy|onbalance",
    from: "the Premium tier is an auto-renewing subscription, listed at $59.99 on the US App Store without a stated billing period.",
    to: "the Premium tier renews automatically — the US App Store lists $59.99 and never states the billing period.",
  },
  {
    file: "data-site/compare-texts/top-subscription-trackers-offline.json",
    pair: "cashjot|vento",
    from: "CashJot Plus: $2.99/month, $14.99/year or $29.99 lifetime. Vento Premium: $3.99/month or $29.99/year, with lifetime at $79.99.",
    to: "CashJot Plus is $2.99 per month, $14.99 per year or a one-time $29.99. Vento Premium wants $3.99 per month or $29.99 per year, and $79.99 buys it for good.",
  },
  {
    file: "data-site/compare-legacy-texts-2.json",
    pair: "onbalance|moneybook",
    from: "Both: onbalance has no price, no ads and no in-app purchases on either store, and MoneyBook's own terms keep writing and reading your notes free forever. Neither sells a subscription.",
    to: "Both: neither store listing of onbalance shows a price, an ad label or an in-app purchase, and MoneyBook's own terms keep writing and reading your notes free forever. Neither sells a subscription.",
  },
  {
    file: "data-site/compare-legacy-texts-1.json",
    pair: "onbalance|frappe-books",
    from: "the app carries no price, no ads and no in-app purchases on either store listing",
    to: "the app carries neither a price, nor an ad label, nor in-app purchases on its two store listings",
  },
  {
    file: "data-site/compare-texts/top-offline-business-accounting.json",
    pair: "frappe-books|gnucash",
    from: "Yes — it keeps books in a local database on Windows, macOS or Linux, and offline mode is among its listed features; reports such as P&L and the balance sheet compute locally.",
    to: "Yes — Frappe Books stores the ledger in a local database on Windows, macOS and Linux, offline mode is among its listed features, and reports such as P&L and the balance sheet compute locally.",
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
  if (!src) { problems.push(e.file + " " + e.pair + ": fragment not found: " + e.from.slice(0, 60)); continue; }
  src.a = src.a.replace(e.from, e.to);
  ok++;
  const raw = fs.readFileSync(root + e.file, "utf8");
  const m = raw.match(/\n( +)"texts"/);
  fs.writeFileSync(root + e.file, JSON.stringify(pkg, null, m ? m[1].length - 1 : 1), "utf8");
}
console.log("rephrased:", ok, "of", edits.length);
for (const p of problems) console.error("PROBLEM: " + p);
if (problems.length) process.exitCode = 1;
