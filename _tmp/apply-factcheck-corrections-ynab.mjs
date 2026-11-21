// Applies fact-checker corrections (YNAB alternatives run, 2026-11-08)
// to database/apps.json and data-site/digest/budgeting.json + personal-finance.json.
// Surgical raw-text replacements scoped to the target app card slices,
// so the rest of these large files is untouched byte-for-byte.
// Corrections (from the fact-checker report):
//  1. quicken-simplifi.priceDetails  — real Quicken offer: $3.99 first year, renews $6.99, billed annually
//  2. copilot-money.priceDetails     — App Store card shows $18/month and $109/year (not $13/$95)
//  3. pocketguard.platforms          — +web ("Available on web, iOS, and Android")
//  4. pocketguard.yearLatestRelease  — null -> 2026 (iOS 5.20.7, 2026-11-05)
//  5. empower-personal-dashboard.yearLatestRelease — null -> 2026 (release 2026-10-15)
import fs from "node:fs";

const root = "D:/Projects/finance-apps-directory";
const read = (p) => fs.readFileSync(root + "/" + p, "utf8");
const write = (p, s) => fs.writeFileSync(root + "/" + p, s);

// timestamped backups, kept in _tmp
for (const p of ["database/apps.json", "data-site/digest/budgeting.json", "data-site/digest/personal-finance.json"]) {
  fs.copyFileSync(root + "/" + p, root + "/_tmp/ynab-pre-corrections." + p.replace(/\//g, "__") + ".bak");
}

let failures = 0;
const swap = (label, text, from, to, lo, hi) => {
  const scope = lo === undefined ? text : text.slice(lo, hi);
  const n = scope.split(from).length - 1;
  if (n !== 1) {
    console.error(`FAIL ${label}: expected 1 occurrence, found ${n}`);
    failures++;
    return text;
  }
  const out = scope.replace(from, to);
  console.log(`ok   ${label}`);
  return lo === undefined ? out : text.slice(0, lo) + out + text.slice(hi);
};

const QS_PRICE_OLD = '"priceDetails": "No free plan; standardly about $5.99/month with annual payment (promotional prices were found from $2.99/month); trial period"';
const QS_PRICE_NEW = '"priceDetails": "No free plan; officially $3.99/month for the first year when ordered directly from Quicken (offer valid through November 29, 2026, 11:59 PT), renewing at $6.99/month; billed annually"';
const PG_PLATFORMS_OLD = '"platforms": [\n   "ios",\n   "android"\n  ],';
const PG_PLATFORMS_NEW = '"platforms": [\n   "ios",\n   "android",\n   "web"\n  ],';
const YEAR_OLD = '"yearLatestRelease": null,';
const YEAR_NEW = '"yearLatestRelease": 2026,';
const COPILOT_OLD = "the App Store card shows tariff products of $13/month and $95/year";
const COPILOT_NEW = "the App Store card shows subscription products of $18/month and $109/year";

const bounds = (text, slug) => {
  const a = text.indexOf('"slug": "' + slug + '"');
  const b = text.indexOf('"slug":', a + 1);
  if (a < 0 || b < 0) { console.error(`FAIL: ${slug} slice not found`); process.exit(1); }
  return [a, b];
};

// ---------- database/apps.json ----------
{
  let next = read("database/apps.json");
  next = swap("apps.json quicken-simplifi.priceDetails", next, QS_PRICE_OLD, QS_PRICE_NEW, ...bounds(next, "quicken-simplifi"));
  next = swap("apps.json pocketguard.platforms", next, PG_PLATFORMS_OLD, PG_PLATFORMS_NEW, ...bounds(next, "pocketguard"));
  next = swap("apps.json pocketguard.yearLatestRelease", next, YEAR_OLD, YEAR_NEW, ...bounds(next, "pocketguard"));
  next = swap("apps.json copilot-money.priceDetails (App Store part)", next, COPILOT_OLD, COPILOT_NEW, ...bounds(next, "copilot-money"));
  next = swap("apps.json empower-personal-dashboard.yearLatestRelease", next, YEAR_OLD, YEAR_NEW, ...bounds(next, "empower-personal-dashboard"));
  if (failures) process.exit(1);
  write("database/apps.json", next);
  console.log("database/apps.json written");
}

// ---------- data-site/digest/budgeting.json ----------
{
  let next = read("data-site/digest/budgeting.json");
  next = swap("budgeting.json quicken-simplifi.priceDetails", next, QS_PRICE_OLD, QS_PRICE_NEW, ...bounds(next, "quicken-simplifi"));
  next = swap("budgeting.json pocketguard.platforms", next, PG_PLATFORMS_OLD, PG_PLATFORMS_NEW, ...bounds(next, "pocketguard"));
  next = swap("budgeting.json pocketguard.yearLatestRelease", next, YEAR_OLD, YEAR_NEW, ...bounds(next, "pocketguard"));
  if (failures) process.exit(1);
  write("data-site/digest/budgeting.json", next);
  console.log("data-site/digest/budgeting.json written");
}

// ---------- data-site/digest/personal-finance.json ----------
{
  let next = read("data-site/digest/personal-finance.json");
  next = swap("personal-finance.json copilot-money.priceDetails (App Store part)", next, COPILOT_OLD, COPILOT_NEW, ...bounds(next, "copilot-money"));
  next = swap("personal-finance.json empower-personal-dashboard.yearLatestRelease", next, YEAR_OLD, YEAR_NEW, ...bounds(next, "empower-personal-dashboard"));
  if (failures) process.exit(1);
  write("data-site/digest/personal-finance.json", next);
  console.log("data-site/digest/personal-finance.json written");
}
console.log("DONE, failures:", failures);
