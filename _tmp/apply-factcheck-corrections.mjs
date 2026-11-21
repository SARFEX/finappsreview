// Applies fact-checker corrections (top-crypto-tax-services run, 2026-11-08)
// to database/apps.json and data-site/digest/taxes.json.
// Surgical raw-text replacements scoped to the target app card slices,
// so the rest of these large files is untouched byte-for-byte.
import fs from "node:fs";

const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const read = (p) => fs.readFileSync(root + p, "utf8");
const write = (p, s) => fs.writeFileSync(root + p, s);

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

// ---------- database/apps.json ----------
{
  const raw = read("database/apps.json");

  // slice bounds are recomputed before every swap — earlier swaps shift offsets
  const bounds = (text, slug) => {
    const a = text.indexOf('"slug": "' + slug + '"');
    const b = text.indexOf('"slug":', a + 1);
    if (a < 0 || b < 0) { console.error(`FAIL: ${slug} slice not found`); process.exit(1); }
    return [a, b];
  };

  let next = raw;

  // 1) priceDetails — verbatim from the correction
  next = swap("apps.json koinly.priceDetails", next,
    '"priceDetails": "Free — indefinitely (without downloading reports); paid plans for the tax year: New Investor ~$49, Hobbyist ~$99, Trader ~$179 (up to ~$399 depending on region and number of transactions)"',
    '"priceDetails": "Free — indefinitely ($0, up to 10,000 transactions; no report downloads); paid plans are per tax year: Newbie $49 (100 transactions), Hodler $99 (1,000), Trader from $199 (3,000+); above Trader — Pro plan with additional transactions purchased in-app (up to 100,000 on regular accounts)"',
    ...bounds(next, "koinly"));

  // 2) pricingUrl — /prices/ is a 404; live page is /pricing/
  next = swap("apps.json koinly.pricingUrl", next,
    '"pricingUrl": "https://koinly.io/prices/"',
    '"pricingUrl": "https://koinly.io/pricing/"',
    ...bounds(next, "koinly"));

  // 3a) descriptionLong — free-plan cap (verbatim from the correction)
  next = swap("apps.json koinly.descriptionLong (free plan)", next,
    "the free plan, with no transaction limit, provides portfolio tracking and a tax preview but no report downloads",
    "the free plan is capped at 10,000 transactions and provides portfolio tracking and a tax preview but no report downloads ('Koinly is free to use until you need a report')",
    ...bounds(next, "koinly"));

  // 3b) descriptionLong — same plan-name/price change inside the parenthetical
  next = swap("apps.json koinly.descriptionLong (plan names)", next,
    "Plans are purchased per tax year (roughly $49/$99/$179 depending on transaction count, up to ~$399)",
    "Plans are purchased per tax year (Newbie $49 for 100 transactions, Hodler $99 for 1,000, Trader from $199 for 3,000+; above Trader, the Pro plan adds extra transactions purchased in-app)",
    ...bounds(next, "koinly"));

  // 4) platforms — official Android app exists; iOS stays out (TestFlight-only)
  next = swap("apps.json koinly.platforms", next,
    '"platforms": [\n   "web"\n  ]',
    '"platforms": [\n   "web",\n   "android"\n  ]',
    ...bounds(next, "koinly"));

  // 5) coinledger.descriptionLong — founder surname per official about page;
  //    "Kansas City" kept as-is per fact-checker note (historical claim, not refuted)
  next = swap("apps.json coinledger.descriptionLong (founder)", next,
    "founded in 2018 in Kansas City (US) by three co-founders — David Kemmerling, Lucas Wyland, and Mitchell Cookson",
    "founded in 2018 in Kansas City (US) by three co-founders — David Kemmerer, Lucas Wyland, and Mitchell Cookson",
    ...bounds(next, "coinledger"));

  if (failures) process.exit(1);
  write("database/apps.json", next);
  console.log("database/apps.json written");
}

// ---------- data-site/digest/taxes.json ----------
{
  const raw = read("data-site/digest/taxes.json");
  const bounds = (text, slug) => {
    const a = text.indexOf('"slug": "' + slug + '"');
    const b = text.indexOf('"slug":', a + 1);
    if (a < 0 || b < 0) { console.error(`FAIL: taxes.json ${slug} slice not found`); process.exit(1); }
    return [a, b];
  };

  let next = raw;
  next = swap("taxes.json koinly.priceDetails", next,
    '"priceDetails": "Free — indefinitely (without downloading reports); paid plans for the tax year: New Investor ~$49, Hobbyist ~$99, Trader ~$179 (up to ~$399 depending on region and number of transactions)"',
    '"priceDetails": "Free — indefinitely ($0, up to 10,000 transactions; no report downloads); paid plans are per tax year: Newbie $49 (100 transactions), Hodler $99 (1,000), Trader from $199 (3,000+); above Trader — Pro plan with additional transactions purchased in-app (up to 100,000 on regular accounts)"',
    ...bounds(next, "koinly"));
  next = swap("taxes.json koinly.platforms", next,
    '"platforms": [\n   "web"\n  ]',
    '"platforms": [\n   "web",\n   "android"\n  ]',
    ...bounds(next, "koinly"));

  if (failures) process.exit(1);
  write("data-site/digest/taxes.json", next);
  console.log("data-site/digest/taxes.json written");
}
console.log("DONE, failures:", failures);
