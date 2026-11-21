#!/usr/bin/env node
// Builds data-site/alternatives-content/FreshBooks.json from the curator+fact-checker
// material, then validates it READ-ONLY against the same rules as tools/apply-alternatives.mjs.
import fs from "node:fs";
import path from "node:path";

const root = "D:/Projects/finance-apps-directory";
const pkg = {
  target: "freshbooks",
  urlKey: "freshbooks",
  targetSlug: "freshbooks",
  targetName: "FreshBooks",
  title: "FreshBooks Alternatives: 12 Verified Picks for 2026",
  description:
    "FreshBooks alternatives checked against vendor pricing in November 2026: free plans at Wave, ZipBooks and Square, cheaper freelancer tools, and full Xero accounting.",
  intro:
    "FreshBooks isn't going anywhere — our November 8, 2026 check of freshbooks.com/pricing confirmed every catalog figure: Lite at $23/month for up to 5 billable clients, Plus at $43 for 50, Premium at $70 for unlimited, Select by quote, Payroll at $40/month plus $6 per user, team seats at $11 each, roughly 10% off for annual payment, and a 30-day free trial with no credit card. Switching is therefore a choice, and the pricing ladder is usually the reason: cheaper tiers are capped by billable clients, payroll and extra seats are paid add-ons, and a freelancer who sends a handful of invoices a month can pay a fraction of $23. Below are 12 alternatives, each re-checked against the vendor's own pricing page on that date: genuinely free plans at Wave, ZipBooks and Square Invoices, cheaper freelancer invoicing at Invoice Simple, Bonsai and QuickBooks Solopreneur, UK-first tax filing at FreeAgent, unlimited-user accounting in Xero, done-for-you Bench bookkeeping, Expensify for expense-heavy teams, HoneyBook for client-work management, and Oracle NetSuite when the business has outgrown every small-business tool here.",
  alternatives: [
    {
      slug: "wave",
      blurb:
        "The most direct free replacement: Starter is $0 for invoicing, expense tracking and receipt scanning; Pro is $19/month or $190/year; human accounting advisors start at $149/month. Online payments cost 2.9% + $0.60 per transaction, verified on waveapps.com/pricing in November 2026.",
      bestFor: "anyone who wants FreshBooks' core toolkit for free",
    },
    {
      slug: "quickbooks-solopreneur",
      blurb:
        "Intuit's tier for one-person businesses: a free plan with 2 invoices, 5 mileage trips and 1 contractor payment per month, and Lite at $20/month ($10 for the first 3 months) with tax estimates built in. Annual billing takes about 10% off, and the page shows an upgrade path to Simple Start at $38/month (promo $19).",
      bestFor: "solo operators who want quarterly tax estimates from day one",
    },
    {
      slug: "zipbooks",
      blurb:
        "The free Starter plan covers unlimited invoices and unlimited vendors and customers, with one bank connection — a fair starting point for a solo service business. Smarter is $15/month and Sophisticated $35/month when you want auto-categorization, bank reconciliation and deeper reports; Accountant pricing is by quote.",
      bestFor: "a genuinely free start that grows into paid tiers",
    },
    {
      slug: "square-invoices",
      blurb:
        "Square's $0 plan includes invoicing with no monthly fee — you pay per transaction: 3.3% + $0.30 for online card payments on the free plan (2.9% + $0.30 on paid plans), 1% for ACH via invoice with a $1 minimum and $10 cap, and 3.5% + $0.15 for manual card entry. Paid tiers are Square Plus $49 and Square Premium $149 per month per location, and invoicing now ships with every Square plan.",
      bestFor: "sellers already running on Square hardware and POS",
    },
    {
      slug: "invoice-simple",
      blurb:
        "Phone-first invoicing at prices FreshBooks doesn't reach: Essentials $6.99/month for 3 invoices, Plus $14.99 for 10 and Premium $21.99 for unlimited — or $69.99, $149.99 and $219.99 a year. There is no permanent free plan; a 14-day mobile trial stands in for one. Android, iOS and web.",
      bestFor: "mobile users who send only a few invoices a month",
    },
    {
      slug: "bonsai",
      blurb:
        "A freelancer workspace where invoicing sits beside contracts, proposals, time tracking and expenses. Annual pricing undercuts FreshBooks at every level: Basic $15/month ($9 annually), Essentials $25 ($19), Premium $39 ($29) and Elite $59 ($49, minimum three users). Runs on the web with macOS, iOS and Android apps.",
      bestFor: "freelancers who need contracts and proposals with invoices",
    },
    {
      slug: "honeybook",
      blurb:
        "A client-flow suite for creatives and event professionals: scheduling, contracts and invoices in one pipeline with an AI assistant. A 30-day free trial requires no credit card; plans are Starter $36/month ($29 annually), Essentials $59 ($49) and Premium $129 ($109), plus payment-processing fees.",
      bestFor: "booked-out creatives managing the whole client journey",
    },
    {
      slug: "xero",
      blurb:
        "The full-accounting step up: Early $27/month (quotes, 20 invoices and 5 bills per month), Growing $59, and Established $97 adding multi-currency, projects and expense claims. Unlimited users on every plan is the contrast with FreshBooks' $11 per member, and US payroll is a $36/month add-on plus $6 per employee. A 30-day trial is available.",
      bestFor: "teams outgrowing per-client and per-seat pricing",
    },
    {
      slug: "freeagent",
      blurb:
        "UK-first accounting with tax filing built for local rules: £33/month for limited companies, £19 for sole traders, £27 for partnerships and £10 for landlords, half price for the first 6 months, and free for NatWest, RBS and Ulster Bank business customers (Mettle needs one transaction a month). The US version runs about $27/month.",
      bestFor: "UK freelancers and limited companies needing tax filing",
    },
    {
      slug: "bench",
      blurb:
        "Human bookkeepers instead of software: Bench Light $199/month for businesses up to $250K revenue, Bench $399 and Bench with Tax $649, with 20% off on annual billing and a full-service tax add-on from $300/month. It shut down abruptly in December 2024 and relaunched in January 2025 under Employer.com — worth knowing before you commit your books.",
      bestFor: "owners who would rather hand the books to a human",
    },
    {
      slug: "expensify",
      blurb:
        "The expense-report specialist FreshBooks isn't: receipt scanning with SmartScan, expense reports and spend management, plus invoicing, at Collect $5/member/month or Control $18/member/month billed annually ($36 pay-per-use), as low as $9 with the Expensify Card. Pricing renders dynamically on expensify.com, so confirm current tiers there.",
      bestFor: "teams whose monthly pain is expenses, not invoicing",
    },
    {
      slug: "oracle-netsuite",
      blurb:
        "The endpoint for companies that outgrow every tool above: financials, invoicing, payments, multi-currency and reconciliation in one ERP. NetSuite publishes no prices — everything is quoted — so the catalog's figures (roughly $99–199 per full user monthly, a $1,000–2,500/month license, ~$25,000 implementation) are integrator estimates, not official numbers.",
      bestFor: "businesses that need an ERP, not an invoicing app",
    },
  ],
  faq: [
    {
      q: "Are there free alternatives to FreshBooks?",
      a: "Yes — three of the twelve have a $0 tier, all re-verified in November 2026: Wave Starter (free invoicing and expense tracking; payments cost 2.9% + $0.60 per transaction), ZipBooks Starter (unlimited invoices and vendors/customers, one bank connection) and Square Invoices' free plan (3.3% + $0.30 per online card payment). QuickBooks Solopreneur adds a fourth free option limited to 2 invoices, 5 mileage trips and 1 contractor per month.",
    },
    {
      q: "Which FreshBooks alternatives are cheapest for a solo freelancer?",
      a: "Invoice Simple's Essentials at $6.99/month for 3 invoices ($69.99 a year) and Bonsai Basic at $9/month billed annually are the lowest paid prices in this set; Wave and ZipBooks cost nothing at starter level. FreshBooks Lite's $23/month buys up to 5 billable clients, so a low-volume freelancer saves on any of these — the trade-off is fewer accounting features.",
    },
    {
      q: "Do any FreshBooks alternatives work offline?",
      a: "Nothing in this set is truly offline-first: these are cloud services that sync online. Our catalog flags a mobile offline mode for FreshBooks itself and for Wave, but Wave's own site describes web-based tools that need an internet connection, so treat offline capability as unconfirmed until you test it. If offline-first is the priority, our catalog separately tracks desktop and offline accounting apps such as GnuCash and Manager.",
    },
    {
      q: "Is Bench still in business?",
      a: "Yes, with a caveat worth knowing: Bench shut down abruptly on December 27, 2024 and relaunched in January 2025 under Employer.com, which our check of bench.co confirmed. Current plans are Bench Light $199, Bench $399 and Bench with Tax $649 per month (20% off billed annually). The service is real bookkeepers doing your books, so keep your own exports current regardless of vendor.",
    },
    {
      q: "Which alternative handles payroll like FreshBooks?",
      a: "FreshBooks sells Payroll as a $40/month add-on plus $6 per user. In this set, Xero Payroll costs $36/month plus $6 per employee in the US, Wave offers a payroll add-on from $25/month, and Bench's bookkeeping tiers move tax work to its team. The invoicing-focused picks — Invoice Simple, Bonsai, HoneyBook, ZipBooks and Square Invoices — don't cover payroll.",
    },
    {
      q: "What's the best FreshBooks alternative for a growing team?",
      a: "Xero, on price structure alone: unlimited users on all plans versus FreshBooks' $11 per member, and Established at $97/month adds multi-currency, projects and expense claims. If the team has genuinely outgrown small-business software, Oracle NetSuite is the next bracket — quoted pricing for an ERP that covers financials, invoicing and multi-currency in one system.",
    },
  ],
  sources: [
    "https://www.freshbooks.com/pricing",
    "https://www.waveapps.com/pricing",
    "https://quickbooks.intuit.com/solopreneur/",
    "https://zipbooks.com/pricing/",
    "https://squareup.com/us/en/invoices",
    "https://squareup.com/us/en/invoices/pricing",
    "https://www.invoicesimple.com/pricing",
    "https://www.hellobonsai.com/pricing",
    "https://www.honeybook.com/pricing",
    "https://www.xero.com/us/pricing-plans/",
    "https://www.freeagent.com/pricing",
    "https://www.freeagent.com/us/pricing",
    "https://www.bench.co/pricing",
    "https://www.bench.co/press-release",
    "https://www.expensify.com/pricing",
    "https://www.netsuite.com",
  ],
};

// ---------- validation (mirror of tools/apply-alternatives.mjs, read-only) ----------
const problems = [];
const apps = JSON.parse(
  fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""),
);
const targets = JSON.parse(fs.readFileSync(path.join(root, "data-site", "alternatives-targets.json"), "utf8"));
const bySlug = new Map(apps.map((a) => [a.slug, a]));

const target = targets.find((t) => t.name === pkg.targetName || (pkg.targetSlug && t.slug === pkg.targetSlug));
if (!target) problems.push("target не найден в alternatives-targets.json");
if (!pkg.urlKey || !/^[a-z0-9-]{2,60}$/.test(pkg.urlKey)) problems.push("urlKey некорректен");
if (!Array.isArray(pkg.alternatives) || pkg.alternatives.length < 6 || pkg.alternatives.length > 12)
  problems.push("alternatives должен быть 6..12");
const slugs = pkg.alternatives.map((a) => a.slug);
if (new Set(slugs).size !== slugs.length) problems.push("дубликаты в alternatives");
for (const s of slugs) {
  const app = bySlug.get(s);
  if (!app) problems.push(`slug вне базы: ${s}`);
  else if (app.status === "discontinued") problems.push(`discontinued: ${s}`);
  else if (pkg.targetSlug && s === pkg.targetSlug) problems.push(`альтернатива совпадает с целью: ${s}`);
}
for (const a of pkg.alternatives) {
  if (!a.blurb || a.blurb.trim().length < 60) problems.push(`blurb для ${a.slug} короче 60`);
  if (!a.bestFor || a.bestFor.trim().length < 15) problems.push(`bestFor для ${a.slug} короче 15`);
}
if (!pkg.title || pkg.title.length < 15 || pkg.title.length > 70) problems.push("title должен быть 15..70");
if (!pkg.description || pkg.description.length < 70 || pkg.description.length > 170)
  problems.push("description должен быть 70..170");
if (!pkg.intro || pkg.intro.trim().length < 200) problems.push("intro короче 200");
if (pkg.faq !== undefined) {
  if (!Array.isArray(pkg.faq) || pkg.faq.length < 3 || pkg.faq.length > 6) problems.push("faq должен быть 3..6");
  else
    for (const item of pkg.faq) {
      if (!item.q || item.q.length < 15) problems.push("вопрос faq слишком короткий");
      if (!item.a || item.a.length < 40) problems.push("ответ faq слишком короткий");
    }
}

// ---------- metrics ----------
const metrics = {
  title: pkg.title.length,
  description: pkg.description.length,
  intro: pkg.intro.trim().length,
  minBlurb: Math.min(...pkg.alternatives.map((a) => a.blurb.length)),
  minBestFor: Math.min(...pkg.alternatives.map((a) => a.bestFor.length)),
  faqCount: pkg.faq.length,
  minQ: Math.min(...pkg.faq.map((f) => f.q.length)),
  minA: Math.min(...pkg.faq.map((f) => f.a.length)),
};

const outDir = path.join(root, "data-site", "alternatives-content");
fs.mkdirSync(outDir, { recursive: true });
const outPath = path.join(outDir, "FreshBooks.json");
if (problems.length === 0) {
  fs.writeFileSync(outPath, JSON.stringify(pkg, null, 1), "utf8");
}
const roundTrip = JSON.parse(fs.readFileSync(outPath, "utf8"));
console.log(
  JSON.stringify({ problems, metrics, written: outPath, roundTripOk: roundTrip.title === pkg.title }, null, 1),
);
if (problems.length > 0) process.exitCode = 1;
