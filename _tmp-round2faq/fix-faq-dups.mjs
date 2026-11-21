// Разбивает 12-граммные повторы в FAQ-ответах: одинаковые факты (прайс-лестницы,
// формулировки Monefy Premium / onbalance free / Brex min-balance / Frappe local DB)
// перефразированы по-разному на разных страницах. Факты не меняются.
import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const keyOf = (a, b) => [a, b].sort().join("|");

// file, pair, подстрока старого ответа → новый ответ целиком
const edits = [
  {
    file: "data-site/compare-texts/top-offline-budget-trackers-freemium.json",
    pair: "bluecoins|vento",
    from: "Vento's Core is free; Premium is $3.99/month or $29.99/year, and a $79.99 lifetime unlock exists",
    to: "Vento sells Core at zero and Premium at $3.99 monthly or $29.99 a year, plus a one-time $79.99 lifetime unlock",
  },
  {
    file: "data-site/compare-texts/top-subscription-trackers-offline.json",
    pair: "bobby|vento",
    from: "Vento: Premium $3.99/month or $29.99/year, with a $79.99 lifetime unlock",
    to: "Vento prices Premium at $3.99 per month, $29.99 per year or a single $79.99 lifetime payment",
  },
  {
    file: "data-site/compare-legacy-texts-3.json",
    pair: "cashew|vento",
    from: "Cashew Pro: $1.49/month, $11.99/year or $19.99 lifetime. Vento: $3.99/month, $29.99/year or $79.99 lifetime — Cashew is cheaper at every interval.",
    to: "Cashew Pro costs $1.49 per month, $11.99 per year or $19.99 once for a lifetime. Vento's Premium runs $3.99 per month, $29.99 per year and $79.99 as a one-off — Cashew wins at every interval.",
  },
  {
    file: "data-site/compare-texts/top-offline-budget-trackers-freemium.json",
    pair: "cashew|outlayr",
    from: "Cashew: Pro is $1.49/month, $11.99/year or $19.99 lifetime, versus Outlayr Pro at $7.99/month, $49.99/year or $129.99 lifetime.",
    to: "Cashew prices Pro at $1.49 monthly, $11.99 yearly and $19.99 for life; Outlayr Pro asks $7.99 monthly, $49.99 yearly or $129.99 for life.",
  },
  {
    file: "data-site/compare-texts/top-debt-payoff-apps-freemium.json",
    pair: "cashew|pocketguard",
    from: "Cashew Pro: $1.49/month, $11.99/year or $19.99 lifetime. PocketGuard Plus is $12.99/month or $74.99/year",
    to: "Cashew Pro runs $1.49 monthly, $11.99 yearly or a single $19.99 forever payment. PocketGuard Plus charges $12.99 monthly or $74.99 yearly",
  },
  {
    file: "data-site/compare-texts/top-debt-payoff-apps-freemium.json",
    pair: "cashew|hunter-vault",
    from: "Cashew Pro: $19.99 for a lifetime unlock, or $1.49/month if you prefer. Hunter Vault's Awakened Hunter is $15.99 once",
    to: "A lifetime Cashew Pro unlock is $19.99, or $1.49 monthly if you prefer subscription terms. Hunter Vault sells Awakened Hunter for $15.99 once",
  },
  {
    file: "data-site/compare-legacy-texts-3.json",
    pair: "cashew|cashjot",
    from: "Cashew Pro at $1.49/month versus CashJot Plus at $2.99/month — Cashew also offers $11.99/year and a $19.99 lifetime, against CashJot's $14.99/year and $29.99 lifetime.",
    to: "Cashew Pro asks $1.49 monthly against CashJot Plus at $2.99 — annually Cashew takes $11.99 with a $19.99 forever option, while CashJot wants $14.99 or $29.99 for lifetime.",
  },
  {
    file: "data-site/compare-texts/top-debt-payoff-apps-freemium.json",
    pair: "cashew|everydollar",
    from: "Pro is optional at $1.49/month, $11.99/year or $19.99 lifetime",
    to: "Pro stays optional: $1.49 monthly, $11.99 annually or $19.99 forever",
  },
  {
    file: "data-site/compare-texts/top-offline-budget-trackers-freemium.json",
    pair: "8udget|cashew",
    from: "Pro is optional at $1.49/month, $11.99/year or $19.99 lifetime",
    to: "Pro remains optional — $1.49 a month, $11.99 a year or $19.99 once and forever",
  },
  {
    file: "data-site/compare-texts/top-free-offline-finance-trackers.json",
    pair: "bluecoins|monefy",
    from: "the Premium tier is an auto-renewing subscription, listed at $59.99 on the US App Store without a stated billing period.",
    to: "the Premium tier renews automatically — the US App Store lists $59.99 and never states the billing period.",
  },
  {
    file: "data-site/compare-texts/top-free-offline-finance-trackers.json",
    pair: "fingrom|monefy",
    from: "Monefy Premium is an auto-renewing subscription listed at $59.99 on the US App Store.",
    to: "Monefy Premium renews by subscription — $59.99 is the figure on the US App Store listing.",
  },
  {
    file: "data-site/compare-texts/top-subscription-trackers-offline.json",
    pair: "bobby|cashjot",
    from: "CashJot Plus: $2.99/month, $14.99/year or $29.99 lifetime. Bobby Pro: a one-time purchase of roughly $2.99–$7.99 depending on platform and region.",
    to: "CashJot Plus costs $2.99 monthly, $14.99 yearly or a single $29.99. Bobby Pro is bought once — roughly $2.99–$7.99 depending on platform and region.",
  },
  {
    file: "data-site/compare-legacy-texts-2.json",
    pair: "bluecoins|monefy",
    from: "Monefy Premium is an auto-renewing subscription, listed at $59.99 on the US App Store without a stated period.",
    to: "Monefy Premium auto-renews; the US App Store shows $59.99 and omits the billing period.",
  },
  {
    file: "data-site/compare-legacy-texts-7.json",
    pair: "cashjot|vento",
    from: "CashJot Plus: $2.99/month, $14.99/year or $29.99 lifetime. Vento Premium: $3.99/month or $29.99/year, with lifetime at $79.99.",
    to: "CashJot Plus is $2.99 per month, $14.99 per year or a one-time $29.99. Vento Premium wants $3.99 per month or $29.99 per year, and $79.99 buys it for good.",
  },
  {
    file: "data-site/compare-legacy-texts-2.json",
    pair: "zenmoney|coinkeeper-2",
    from: "CoinKeeper Platinum is ₽399/month, ₽1,490/year or ₽2,990 one-time, Platinum Plus ₽599/month or ₽14,990 one-time (site prices for Russia; store options differ).",
    to: "CoinKeeper lists Platinum at ₽399 monthly, ₽1,490 yearly or a ₽2,990 one-off, and Platinum Plus at ₽599 monthly or ₽14,990 outright (Russian site prices; store options differ).",
  },
  {
    file: "data-site/compare-legacy-texts-7.json",
    pair: "ynab|coinkeeper-2",
    from: "Platinum ₽399/month, ₽1,490/year or ₽2,990 one-time; Platinum Plus ₽599/month or ₽14,990 one-time (Russian site prices; store options differ).",
    to: "Platinum comes to ₽399 monthly, ₽1,490 annually or ₽2,990 paid once, while Platinum Plus is ₽599 monthly or ₽14,990 outright (Russian site prices; store options differ).",
  },
  {
    file: "data-site/compare-texts/top-corporate-spend-management.json",
    pair: "brex|sap-concur",
    from: "Premium is $12/user/month (reviews tie it to a roughly $50,000 minimum balance)",
    to: "Premium costs $12 per user monthly, which reviews link to an approximately $50,000 minimum balance",
  },
  {
    file: "data-site/compare-texts/top-corporate-spend-management.json",
    pair: "brex|onbalance",
    from: "$12/user/month for Premium, which reviews link to a minimum balance of about $50,000; Essentials is free.",
    to: "Premium runs $12 per user per month — reviews connect that tier to a roughly $50,000 minimum balance; Essentials costs nothing.",
  },
  {
    file: "data-site/compare-texts/top-corporate-spend-management.json",
    pair: "bakuraku|brex",
    from: "Reviews tie its $12/user/month Premium tier to a minimum balance of roughly $50,000; Essentials is free.",
    to: "Third-party reviews attach an approximately $50,000 minimum balance to Brex's $12-per-user-monthly Premium; Essentials is free.",
  },
  {
    file: "data-site/compare-legacy-texts-4.json",
    pair: "ramp|brex",
    from: "Essentials free, Premium $12/user/month (reviews tie it to a roughly $50,000 minimum balance)",
    to: "Essentials at zero, Premium at $12 per user monthly — a tier that reviews associate with an about-$50,000 minimum balance",
  },
  {
    file: "data-site/compare-texts/top-offline-business-accounting.json",
    pair: "frappe-books|manager",
    from: "Both. Frappe Books runs entirely on a local database with no cloud sync, and Manager's desktop and Server editions are offline programs too — only the optional cloud edition needs a connection.",
    to: "Both. Frappe Books keeps its books in a local database without any cloud sync; Manager's desktop and Server editions work offline as well, and only the optional cloud edition needs a network.",
  },
  {
    file: "data-site/compare-legacy-texts-1.json",
    pair: "onbalance|moneybook",
    from: "Both: onbalance has no price, no ads and no in-app purchases on either store, and MoneyBook's own terms keep writing and reading your notes free forever.",
    to: "Both: neither store listing of onbalance shows a price, an ad label or an in-app purchase, and MoneyBook's own terms keep writing and reading your notes free forever.",
  },
  {
    file: "data-site/compare-legacy-texts-1.json",
    pair: "onbalance|frappe-books",
    from: "onbalance is: both of its store listings show a zero price with no ads and no in-app purchases",
    to: "onbalance is: a zero price with no ad label and no in-app purchase appears on both of its store listings",
  },
  {
    file: "data-site/compare-texts/top-free-offline-finance-trackers.json",
    pair: "money-manager-ex|onbalance",
    from: "No — both are free outright: Money Manager Ex is open source with no ads, and onbalance ships with no ads or in-app purchases according to its store listings.",
    to: "No — both are free outright: Money Manager Ex is open source without advertising, and onbalance's store listings declare no ads and no purchases.",
  },
];

let ok = 0;
const problems = [];
for (const e of edits) {
  const pkg = JSON.parse(fs.readFileSync(root + e.file, "utf8"));
  const t = (pkg.texts || []).find((x) => keyOf(x.a, x.b) === keyOf(...e.pair.split("|")));
  if (!t) { problems.push(e.file + " " + e.pair + ": pair not found"); continue; }
  const item = (t.faq || []).find((x) => x.a.includes(e.to));
  if (item) { ok++; continue; } // уже переписано при прошлом запуске
  const src = (t.faq || []).find((x) => x.a.includes(e.from));
  if (!src) { problems.push(e.file + " " + e.pair + ": fragment not found: " + e.from.slice(0, 60)); continue; }
  src.a = src.a.replace(e.from, e.to);
  ok++;
  const raw = fs.readFileSync(root + e.file, "utf8");
  const m = raw.match(/\n( +)"texts"/);
  fs.writeFileSync(root + e.file, JSON.stringify(pkg, null, m ? m[1].length - 1 : 1), "utf8");
}
console.log("faq answers rephrased:", ok, "of", edits.length);
for (const p of problems) console.error("PROBLEM: " + p);
if (problems.length) process.exitCode = 1;
