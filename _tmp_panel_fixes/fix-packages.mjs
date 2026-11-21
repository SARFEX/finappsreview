// Adds `relatedTops` to the 6 featured top packages and `apps` detail cards
// (positions 4+ of the editorial cut) to the three long-tail-heavy tops.
// Grounded in database/apps.json digests pulled on 2026-11-11.
import fs from 'node:fs';
import path from 'node:path';

const dir = 'D:/Projects/finance-apps-directory/data-site/tops-content';

const relatedTops = {
  'top-best-multiuser-finance-apps': [
    { slug: 'top-best-budgeting-apps', note: 'household budgeting picks that pair well with shared finance apps' },
    { slug: 'top-best-bill-reminder-apps', note: 'shared households also need reminders before bills hit' },
    { slug: 'top-free-budgeting-with-goals', note: 'free goal-based budgeting for couples starting out' },
  ],
  'top-best-bill-reminder-apps': [
    { slug: 'top-best-budgeting-apps', note: 'budgeting apps that keep the bill calendar in context' },
    { slug: 'top-best-multiuser-finance-apps', note: 'for couples sharing one subscription and one bill calendar' },
    { slug: 'top-subscription-trackers-offline', note: 'tracks the recurring charges behind the bills' },
  ],
  'top-best-cashflow-forecast-apps': [
    { slug: 'top-best-corporate-finance-tools', note: 'the wider corporate finance stack around the cash forecast' },
    { slug: 'top-corporate-spend-management', note: 'spend control that feeds the forecast with reliable outflows' },
  ],
  'top-best-ai-finance-assistants': [
    { slug: 'top-best-budgeting-apps', note: 'classic budgeting picks if the AI-first approach feels premature' },
    { slug: 'top-free-budgeting-with-goals', note: 'free goal-based budgeting without an assistant' },
  ],
  'top-best-retirement-planning-apps': [
    { slug: 'top-best-investment-tracking-apps', note: 'track the portfolio your retirement plan draws on' },
    { slug: 'top-net-worth-investment-trackers', note: 'net worth dashboards that show retirement progress' },
    { slug: 'top-free-trading-portfolio-analytics', note: 'free portfolio analytics for the DIY investor' },
  ],
  'top-best-credit-score-apps': [
    { slug: 'top-debt-payoff-apps-freemium', note: 'paying debt down is the fastest lever on the score' },
    { slug: 'top-best-budgeting-apps', note: 'the budgeting foundation under a healthy credit profile' },
  ],
};

const apps = {
  'top-best-multiuser-finance-apps': [
    {
      slug: 'splitwise',
      whyHere: 'Splitwise keeps the who-owes-whom ledger that couples, roommates and trips actually need day to day: groups hold shared expenses with a payer and shares per entry, the service minimizes the number of mutual transfers and shows final balances, and recurring and multi-currency expenses are supported. The core is free; Pro adds receipt scanning, charts and an ad-free interface.',
      strengths: [
        'Free group ledger: shared expenses with payers and shares, automatic minimization of mutual transfers and final balances',
        'Multi-currency and recurring expenses; Pro (about $39.99/year or $2.99–4.99/month) adds receipt scanning, charts and no ads',
        'The biggest user base in this top: 10M+ Google Play installs and roughly 195,000 store ratings',
      ],
      lacked: 'It settles shares, it does not plan spending: there are no envelopes, goals or net worth, so a household that wants a joint budget still needs a second tool. The store verdict, about 4.0 across roughly 195,000 ratings, is the lowest among the heavily rated apps here.',
    },
    {
      slug: 'goodbudget',
      whyHere: 'Goodbudget runs the classic envelope method with sharing built into the design: income is allocated into regular and annual envelopes that both partners spend from, and the vendor positions shared budgeting for couples and families as the primary use case. The free plan covers 20 envelopes on 2 devices with a year of history; Premium at $10/month or $80/year adds unlimited envelopes, 5 devices and automatic sync of US banks.',
      strengths: [
        'Envelope budgeting designed for couples and families: shared envelopes sync between devices under one household plan',
        'A working free tier: 20 envelopes (10 regular + 10 annual), 2 devices and 1 year of history, with no trial clock',
        'Premium is clearly priced at $10/month or $80/year and unlocks unlimited envelopes and accounts, 5 devices and 7 years of history',
      ],
      lacked: 'Automatic bank syncing exists only on Premium and only for US banks, so international households stay on manual entry. The store verdicts diverge sharply in the catalog snapshot: 4.7 on the App Store against about 2.0 on Google Play.',
    },
    {
      slug: 'actual-budget',
      whyHere: 'Actual Budget is the free and open-source pick: one envelope budget that lives on your own devices, synced between partners through your own or a managed server with the budget file encrypted end-to-end. It is community-maintained (the actualbudget/actual repo carries roughly 30,000 GitHub stars under the MIT license), and the only optional cost is about $1.50 a month for managed hosting.',
      strengths: [
        'Completely free and open source (MIT): envelope budgets, account tracking and reports with no subscriptions or ads',
        'Local-first and private: the budget file is encrypted end-to-end, and sync runs through your own server or managed hosting at about $1.50/month',
        'Runs in any browser, plus native Windows, macOS and Linux apps',
      ],
      lacked: 'There is nothing to install-and-forget: self-hosting or managed hosting is part of the setup, there are no native mobile apps (phones get the web interface), and the catalog lists no App Store or Google Play rating.',
    },
    {
      slug: 'wallet-by-budgetbakers',
      whyHere: 'Wallet by BudgetBakers is the scale pick of the ranking: the Czech developer claims 14M+ downloads and 15,000+ bank connections, and the catalog store snapshot is the largest here — about 388,000 ratings averaging 4.6 on Google Play and 4.56 on the App Store. Family sharing sits next to budgets, goals, net worth and automatic categorization; bank sync and automation live behind the Premium subscription.',
      strengths: [
        'The deepest rating base here: roughly 388,000 store ratings at 4.6 (Google Play) and 4.56 (App Store)',
        'Family and partner sharing next to budgets, goals, net worth and automatic categorization, with 50 interface languages',
        'Core features are free, with bank sync and automation in the Premium subscription tier',
      ],
      lacked: 'Premium pricing is opaque: the catalog records in-app purchase items from $0.99 to $144.99 without a clearly published plan list, and the 14M+ download figure is the vendor\u2019s own claim. Bank sync requires the paid tier.',
    },
    {
      slug: 'pocketsmith',
      whyHere: 'PocketSmith brings the forecasting depth: a transactions calendar with budgeting and daily balance projections up to 60 years ahead, bank feeds across Australia, New Zealand, the UK, Canada and the US, and net worth plus multi-currency on paid plans. The service is built for sharing a household\u2019s finances, and it exposes a public API and an MCP server for connecting AI assistants — unusual for a personal finance tool.',
      strengths: [
        'Balance forecasting up to 60 years ahead on a calendar view — the longest horizon in this ranking',
        'Bank feeds for Australia, New Zealand, the UK, Canada and the US, with multi-currency and net worth tracking',
        'A public API and an MCP server for AI assistants, plus a 14-day return guarantee on paid plans',
      ],
      lacked: 'The free plan is a manual-import starter: 2 accounts, 12 budgets and a 6-month forecast, with unlimited accounts and budgets reserved for paid tiers from $9.99/month billed annually ($14.95 monthly). The catalog lists no store ratings, so the verdict rests on the vendor\u2019s claimed 399,000+ users rather than an aggregate score.',
    },
    {
      slug: 'monee',
      whyHere: 'Monee is the no-strings option: a shared household budget with chat-style quick entry and no ads, no subscriptions, no sign-up and no tracking, financed by optional tip purchases ($1.29–$14.49). Shared access for family or roommates, device sync, recurring transactions, any world currency and data export are all included free, and the store verdict is strong where it exists — 4.91 on the App Store and 4.6 on Google Play.',
      strengths: [
        'Genuinely free: every feature included, no advertising, subscriptions or sign-up; the developer monetizes through optional tips ($1.29–$14.49)',
        'Shared budget access for family or roommates, with sync between devices, recurring transactions and CSV import/export',
        '4.91 on the App Store and 4.6 on Google Play in the catalog snapshot, across iPhone, iPad, Mac and Android',
      ],
      lacked: 'Everything is entered by hand — there is no bank sync — the rating base is small (about 2,500 ratings), and the catalog could not determine where the data lives.',
    },
    {
      slug: 'onbalance',
      whyHere: 'onbalance closes the ranking as the privacy-first, offline option: a free cash-flow planner for personal finances and small ventures that works without internet, encrypts data end-to-end and, by design, has no bank connections or external integrations to share data with. Ledgers can be shared with a partner through invite links, and cash-flow projection is built in.',
      strengths: [
        'Free with no in-app purchases and no advertising, per the App Store and Google Play listings',
        'Offline-first with end-to-end encryption and no external integrations or data sharing by design',
        'Cash-flow planning across multiple ventures, with ledgers shareable through partner invite links',
      ],
      lacked: 'The product is young — the first App Store release shipped in August 2025 — and the catalog lists no store ratings yet. There is no bank sync and no web or desktop version. Disclosed for transparency: onbalance is the catalog\u2019s own free app, listed for its real, free partner sharing rather than for who built it.',
    },
  ],

  'top-best-cashflow-forecast-apps': [
    {
      slug: 'liveplan',
      whyHere: 'LivePlan is the planning-suite entry: it walks you through a business plan, automatically builds forecast P&L, balance sheet and cash flow statements, then tracks the plan against actual results on a performance dashboard. Pricing is published and is the cheapest entry in this top at $20/month ($15/month billed annually), with Premium at $40/month ($30 annual) and a 35-day money-back guarantee; the developer claims more than 1 million small businesses served.',
      strengths: [
        'Lowest published entry price in the top: $20/month, or $15/month billed annually (Premium $40/$30), with a 35-day money-back guarantee',
        'Automatic financial statements plus a plan-versus-actual dashboard, pitch deck templates and metric tracking',
        'Step-by-step plan building with samples and industry-specific guidance for small businesses',
      ],
      lacked: 'The cash forecast is embedded in a business-plan workflow — heavier than a team that only needs a 13-week cash view requires — and the catalog lists no store ratings. It runs in the browser only.',
    },
    {
      slug: 'pulse',
      whyHere: 'Pulse is the narrow specialist: since 2008 it has done one job — cash flow. Manually entered or imported transactions (with a QuickBooks Online connection) become a cash flow worksheet and income and expense reports by day, week, month or year, with recurring inflows and payments, plan-versus-actual comparison and shareable forecasts. Pulse Basics at $29/month after a 30-day trial is the lowest published monthly price among the dedicated forecasters here.',
      strengths: [
        'Focused entirely on cash flow planning: a worksheet plus income and expense reports at daily to yearly granularity',
        'Published tiers — Basics $29/month, Small Business $59/month, Premium $89/month — after a 30-day free trial',
        'Plan-versus-actual comparison, recurring items and published or shared forecasts',
      ],
      lacked: 'Data entry leans manual: QuickBooks Online is the notable automatic connection, and multiple accounts arrive only on the higher tiers. The catalog lists no store ratings, and there is nothing beyond cash flow — no statements or full budgeting.',
    },
    {
      slug: 'centime',
      whyHere: 'Centime is the mid-market pick: an AI-based 13-week rolling cash forecast (the vendor claims 96% accuracy) anchored in live accounts payable and receivable data inside your ERP, with payables automation, per-customer collections scenarios and spend management around it. It targets companies with roughly $10–200 million in revenue and sells by module — AP, AR, cash flow prediction and expense management.',
      strengths: [
        'A 13-week AI cash forecast with scenarios and KPIs, claimed at 96% accuracy, fed by live AP/AR data',
        'Forecasting plus payables and receivables automation and financing options in one mid-market platform',
        'Works inside the existing ERP rather than replacing it',
      ],
      lacked: 'Prices are not published — everything is quote-based — so budgeting a subscription means a sales cycle. For a small business the AP/AR machinery is overkill, and the catalog lists no store ratings.',
    },
    {
      slug: 'agicap',
      whyHere: 'Agicap is the European liquidity platform: automatic collection from 300+ banks and 150+ accounting and ERP systems, real-time liquidity views and cash flow forecasts, with Treasury, Payables, Receivables and Payments modules around the core. The Lyon-based vendor claims more than 8,000 customers across 12 countries, which makes it the strongest fit where the finance stack is European.',
      strengths: [
        'Broad European connectivity: integrations with 300+ banks and 150+ accounting and ERP systems',
        'Real-time liquidity monitoring and forecasts, with a multi-company mode for groups',
        'A modular product line (Treasury, AP, AR, Payments) that grows with the finance team',
      ],
      lacked: 'Pricing is on request only, the subscription is annual with a minimum of 12 months, and the trial runs just a few days — the least transparent buying process in this top. The catalog lists no store ratings.',
    },
    {
      slug: 'futrli',
      whyHere: 'Futrli, developed as \u201cFutrli by Sage\u201d after the 2021 acquisition, automates the deep end: Predict produces Direct and Indirect three-way forecasts (P&L, balance sheet, cash flow) up to 36 months ahead with scenario planning, alongside management reports and KPI dashboards. It connects to Xero, QuickBooks, Sage Accounting and MYOB and accepts Excel uploads, with entry pricing from \u20ac35 per company per month in the Sage Marketplace.',
      strengths: [
        'Automatic three-way forecasting (Direct and Indirect methods) up to 36 months with scenario planning',
        'Management reports and KPI dashboards included, with connections to Xero, QuickBooks, Sage and MYOB plus Excel upload',
        'Published entry pricing from \u20ac35 per company/month, with a trial period',
      ],
      lacked: 'Per-company pricing complicates multi-entity budgeting, and tariffs vary by region and feature set. The catalog lists no store ratings, and the Sage acquisition ties the roadmap to Sage\u2019s ecosystem.',
    },
    {
      slug: 'dryrun',
      whyHere: 'Dryrun is the scenario tool for people who juggle entities: interactive what-if forecasts built from QuickBooks Online, Xero and other sources, showing receivables, payables, recurring expenses and budgets across daily, weekly and 13-week views with monthly aggregation. Consolidation across business units, locations and currencies targets CFOs and fractional CFOs working across multiple companies.',
      strengths: [
        'Interactive what-if scenarios over live accounting data, with receivables and payables visible inside the forecast',
        'Consolidation across multiple business units, locations and currencies for multi-entity finance',
        'Daily, weekly and 13-week forecasts plus monthly aggregation for long-term strategy',
      ],
      lacked: 'The vendor publishes no price list — catalog sources put plans at roughly $49 to $299 per month (Starter/Pro/Business) with Enterprise and Partner tiers on request, so treat those figures as indicative. The catalog lists no store ratings.',
    },
    {
      slug: 'spotlight-reporting',
      whyHere: 'Spotlight Reporting is the accountants\u2019 entry: consolidated reporting across multiple organizations, KPI dashboards, white-labelling under the firm\u2019s brand, and the separate Spotlight Forecasting module for three-way forecasts with scenario comparison. Xero integration runs deeper than a decade, importing actuals, budgets and tracking categories; the suite is sold by organization count — Business at about $35/month for one organization, Advisor at about $329/month for a Reporting + Forecasting + Dashboards package across 10–20 organizations.',
      strengths: [
        'Purpose-built for firms, franchises and multi-entity groups: consolidated reporting, KPI dashboards and white-labelling',
        'Spotlight Forecasting adds three-way forecasts (P&L, balance sheet, cash flow) with scenario comparison',
        'More than a decade of deep Xero integration, with imports of actuals, budgets and tracking categories',
      ],
      lacked: 'It is priced for practices, not single businesses: the full suite lands at about $329/month (Advisor, 10–20 organizations), and each additional organization adds roughly $50–150/month. Regional prices vary, and the catalog carries no store ratings.',
    },
    {
      slug: 'syft-analytics',
      whyHere: 'Syft Analytics closes the top as the reporting-first pick: interactive financial statements, KPI dashboards, multi-entity consolidation and forecasts with AI-driven insights, built for sharing — reports go to clients and colleagues and can be commented on collaboratively. Owned by Xero since 2024, it reaches small businesses as Xero Analytics inside Xero\u2019s own plans; historical standalone pricing was $19/$39/$79 per user per month by tier.',
      strengths: [
        'Interactive, collaborative reporting: share reports with comments across statements, dashboards and forecasts',
        'Multi-entity consolidation and AI-driven insights on accounting data',
        'For Xero users the functionality arrives inside existing Xero plans (Xero Analytics), with no separate subscription',
      ],
      lacked: 'Standalone pricing is effectively retired after the Xero acquisition — no separate price list is published — so the value case depends on already running Xero or another supported accounting platform. Historical per-user tiers ($19–$79) predate the change, and the catalog lists no store ratings.',
    },
  ],

  'top-best-bill-reminder-apps': [
    {
      slug: 'bobby',
      whyHere: 'Bobby holds position four as the manual-entry alternative: a minimalist iPhone subscription tracker where you add each recurring charge yourself, pick the billing period and currency, and get a running monthly and yearly total plus notifications before the next charge. Data stays on the device or in your personal iCloud with no bank connections; the free version covers a limited number of subscriptions and Pro is a one-time purchase of roughly $2.99–$7.99 — no subscription.',
      strengths: [
        'No bank links and no account: entries are manual, and data lives on the device or in your personal iCloud',
        'One-time Pro purchase (about $2.99–$7.99 depending on platform and region) instead of a subscription',
        '4.75 on the App Store across roughly 8,000 ratings, with widgets and themes',
      ],
      lacked: 'iPhone only — no Android, web or desktop app — and every bill must be entered by hand, so nothing is caught automatically. The free tier caps the number of subscriptions you can track.',
    },
    {
      slug: 'wallos',
      whyHere: 'Wallos is the self-hosted end of the ranking: a free, open-source (GPL-3.0) web app deployed via Docker or on your own server, tracking subscriptions with categories and billing dates, spending statistics, a payment calendar and notifications by email, Telegram and other channels. Multi-currency works with rates via the Fixer API, family members are supported, and a PWA interface covers phones — all without sending your data anywhere.',
      strengths: [
        'Free and open source (GPL-3.0), self-hosted: subscription data never leaves your own server',
        'Payment calendar, statistics and notifications via email, Telegram and other channels; multi-currency via the Fixer API',
        'Family members supported, with a PWA interface for mobile use',
      ],
      lacked: 'You need a server (Docker or your own hosting) and some maintenance appetite; there is no native mobile app — the PWA stands in for one — and the catalog lists no store ratings.',
    },
  ],
};

const KEY_ORDER = ['slug', 'title', 'description', 'intro', 'order', 'top3', 'apps', 'faq', 'why',
  'criteriaFeatures', 'criteriaCategory', 'pricingModel', 'relatedTops', 'datePublished', 'lastUpdated', 'sources'];

for (const [slug, rel] of Object.entries(relatedTops)) {
  const file = path.join(dir, `${slug}.json`);
  const raw = fs.readFileSync(file, 'utf8');
  const pkg = JSON.parse(raw);
  pkg.relatedTops = rel;
  if (apps[slug]) {
    if (pkg.apps) throw new Error(`${slug}: apps already present`);
    pkg.apps = apps[slug];
  }
  const out = {};
  for (const k of KEY_ORDER) if (pkg[k] !== undefined) out[k] = pkg[k];
  for (const k of Object.keys(pkg)) if (!(k in out)) out[k] = pkg[k];
  const m = raw.match(/\r?\n(\s+)"/);
  const indent = m ? m[1].length : 2;
  fs.writeFileSync(file, JSON.stringify(out, null, indent) + '\n', 'utf8');
  console.log(`${slug}: relatedTops=${rel.length}${apps[slug] ? `, apps cards=${apps[slug].length}` : ''} (indent ${indent})`);
}
