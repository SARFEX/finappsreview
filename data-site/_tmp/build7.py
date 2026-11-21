# -*- coding: utf-8 -*-
# Part 7 legacy compare texts. Facts sourced only from data-site/digest/<category>.json cards
# (extracted into data-site/_tmp_cards7.json) and cross-checked against uniqueness-report.json
# template n-grams (Cashew pricing, Ramp geography phrases) which are deliberately avoided.
import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

OUT = r"D:\Projects\finance-apps-directory\data-site\compare-legacy-texts-7.json"

texts = [
 {
  "a": "taxfix", "b": "steuerbot",
  "why": "Taxfix or Steuerbot comes down to who prepares the return: Taxfix's Expert mode starts at €99.99 and hands the declaration to a tax specialist, while Steuerbot has you file yourself for a flat €39.99 — free when the refund stays under €100. Both are German chat-style apps on Android, iOS and web, but the feature sets split: Taxfix adds receipt scanning and auto-categorization, whereas Steuerbot's card lists only filing and estimates, with expert support answering within 24 hours. Taxfix also prices a joint spousal return at about €59.99–79.99 and submits through the official ELSTER interface. Ratings: Taxfix holds 4.7 on Google Play from 137,000 ratings, Steuerbot 4.8 on the App Store and 4.7 on Google Play from 82,000 total.",
  "verdict": "Taxfix suits German filers who want a specialist to prepare and submit the return — including spouses filing jointly at roughly €59.99–79.99. Steuerbot fits confident self-filers who want the refund calculated before paying and pay nothing when it is under €100.",
  "keyDifferences": [
   "Price per declaration: Taxfix Basic from €39.99 and Expert from €99.99; Steuerbot free until submission, then €39.99, waived for refunds under €100",
   "Scope: Taxfix adds receipt scanning and auto-categorization; Steuerbot lists only filing and estimates plus expert support within 24 hours",
   "Spousal filing: Taxfix quotes about €59.99–79.99 for a joint return; Steuerbot's card has no spousal tariff",
   "Ratings: Taxfix 4.7 on Google Play from 137,000 ratings; Steuerbot 4.8 App Store and 4.7 Google Play from 82,000"
  ],
  "pickAIf": "you want a tax professional to prepare and submit your German return, including joint spousal declarations",
  "pickBIf": "you file yourself, want the refund estimate before paying, and expect less than €100 back",
  "description": "Taxfix vs Steuerbot: two German tax-return apps compared on price per declaration, Expert preparation, receipt scanning, spousal filing, platforms and ratings."
 },
 {
  "a": "koinx", "b": "waltio",
  "why": "Which of the two fits depends on where you pay tax: KoinX generates crypto reports under Indian rules with an optional assisted ITR filing by an expert, while Waltio is built around the rules of France and other European countries. Reach differs too — KoinX connects 800+ exchanges and covers DeFi and NFTs for users from 100+ countries, whereas Waltio links 700+ exchanges, wallets and blockchains including staking, claiming over 150,000 users. KoinX runs in the browser only; Waltio adds an Android app. On money, KoinX charges from about ₹115 per report (about ₹6,097 at 5,000 transactions, up to roughly ₹4,250 with an assisted ITR feed), while Waltio bills at report download from €39 to €999 a year by transaction volume, according to reviews.",
  "verdict": "KoinX fits India-based crypto investors who need ITR-ready reports and, if desired, expert-assisted filing. Waltio targets holders taxed in France and other European countries who want DeFi and staking covered plus a mobile app.",
  "keyDifferences": [
   "Jurisdiction: KoinX computes tax under Indian rules with assisted ITR filing; Waltio targets France and other European countries",
   "Platforms: KoinX is web-only; Waltio offers web plus Android",
   "Pricing: KoinX reports from about ₹115 and roughly ₹6,097 for 5,000 transactions; Waltio downloads run €39–€999 a year by volume",
   "Integrations: KoinX lists 800+ exchanges with DeFi and NFTs; Waltio connects 700+ exchanges, wallets and blockchains with staking"
  ],
  "pickAIf": "you file taxes in India and want ITR-ready crypto reports, optionally prepared with an expert",
  "pickBIf": "you are taxed in France or another European country and want staking and DeFi handled with an Android app",
  "description": "KoinX vs Waltio: crypto tax tools for India versus France and Europe, compared on report pricing, assisted filing, exchange integrations, DeFi and platforms."
 },
 {
  "a": "anaplan", "b": "pigment",
  "why": "Anaplan remains the classic choice for complex, large-scale enterprise deployments on its proprietary in-memory Hyperblock engine, while Pigment positions itself as the faster, more modern FP&A platform for finance, sales and HR teams. Both are subscription services quoted on request only — a Nebraska public contract records Anaplan's Connected Planning Professional User at about $1,950 per user per year, with admin and model-builder tariffs noticeably higher. Platform coverage differs: Anaplan ships web, iOS and Android clients, Pigment lists the web only. Pigment's feature set adds financial statements on top of the budgeting, cash flow projection, AI assistant and shared access both platforms list.",
  "verdict": "Anaplan fits large enterprises running company-wide connected planning across finance, sales, HR and operations, with mobile apps alongside the web. Pigment suits finance teams that want a newer web-based planning tool with AI, consolidation and dashboards, priced per seats and scenarios.",
  "keyDifferences": [
   "Pricing: Anaplan has a public benchmark of about $1,950/user/year for professional users; Pigment quotes only by platform access, seats and scenarios",
   "Platforms: Anaplan provides web, iOS and Android clients; Pigment lists web only",
   "Features: Pigment adds financial statements; both list budgeting, reports, cash flow projection, an AI assistant and shared access",
   "Positioning: Pigment is positioned as a faster, more modern alternative to Anaplan and Workday Adaptive"
  ],
  "pickAIf": "your enterprise needs complex, large-scale connected planning across many departments with mobile access",
  "pickBIf": "your finance team wants a modern web-first FP&A tool with AI, consolidation and dashboards on a quote-based plan",
  "description": "Anaplan vs Pigment: enterprise connected planning on the Hyperblock engine against a newer web-based FP&A platform, compared on pricing, features and apps."
 },
 {
  "a": "planfakt", "b": "finolog",
  "why": "For a small Russian company that wants packaged management reporting without building it in a spreadsheet, PlanFact is the more automated pick, while Finolog lets you start free — accounts, counterparties, invoicing — and pay 3,990 ₽ a month for full accounting. PlanFact automatically builds the three core reports (cash flow, P&L, balance sheet), keeps a payment calendar and forecasts cash gaps, with turnkey implementations in 1–2 months and integrations into Russian banks. Tariffs differ: PlanFact runs from 2,050 ₽/month up to 11,933 ₽/month on the Full plan (24-month payment), Finolog charges 3,990 ₽/month or 2,499 ₽/month billed yearly, sells Care (17,990 ₽) and Findirector (from 49,990 ₽) services and is free for NPOs. PlanFact's card also lists multi-currency, offline mode and an AI assistant; Finolog counters with a 14-day trial.",
  "verdict": "PlanFact suits small and mid-sized businesses that want turnkey management accounting with bank integrations, cash-gap forecasts and a payment calendar on fixed rouble tariffs. Finolog fits smaller teams that begin free with invoicing and counterparties and add full accounting when needed.",
  "keyDifferences": [
   "Tariffs: PlanFact starts at 2,050 ₽/month up to 11,933 ₽/month (24-month payment, 7 days free); Finolog has a free tier, then 3,990 ₽/month or 2,499 ₽/month yearly",
   "Implementation: PlanFact delivers turnkey setups in 1–2 months with Russian bank integrations; Finolog is self-serve with paid Care and Findirector services",
   "Features: PlanFact adds multi-currency, offline mode and an AI assistant; Finolog includes invoicing, a 14-day trial and free access for NPOs",
   "Ratings: PlanFact 4.38 on the App Store from 21 ratings; Finolog 4.0 from 38 ratings"
  ],
  "pickAIf": "you need the three core management reports, a payment calendar and cash-gap forecasts set up turnkey",
  "pickBIf": "you want to start free with invoicing and counterparties, then pay only for full accounting",
  "description": "PlanFact vs Finolog: Russian management-accounting services compared on tariffs, free tiers, turnkey implementation, bank integrations and cash-gap forecasts."
 },
 {
  "a": "travelspend", "b": "tricount",
  "why": "Travelers logging a trip budget with offline entry, automatic currency conversion and statistics by day, category and country need TravelSpend; groups that only divide shared costs can take Tricount, which is free with no ads, subscriptions or limits under bunq. TravelSpend splits expenses between companions and calculates debts, and its Premium at about 5.99 CAD a month unlocks custom categories, photos, total debts, CSV export and custom exchange rates. Tricount claims 20M+ users and lets participants take part without installing the app. Ratings: Tricount counts 280,000 (4.8 App Store, 4.9 Google Play) against 11,400 at 4.8 on both stores for TravelSpend.",
  "verdict": "TravelSpend fits travelers who want one journal for trip budgets, offline expenses, multi-currency conversion and companion debt splitting. Tricount suits ad-hoc groups sharing costs once, where some members will not install anything and nobody has to pay.",
  "keyDifferences": [
   "Price: Tricount is free with no ads, subscriptions or limits after the bunq purchase; TravelSpend Premium costs about 5.99 CAD/month",
   "Scope: TravelSpend keeps trip budgets and statistics by day, category and country; Tricount centers on settling shared group expenses",
   "Participants: Tricount works for members without the app installed; TravelSpend shares trips between users of its Android and iOS apps",
   "Ratings: Tricount 4.8 App Store and 4.9 Google Play from 280,000 ratings; TravelSpend 4.8 on both stores from 11,400"
  ],
  "pickAIf": "you travel on a budget and want offline logging, day and country statistics, and debt splitting with companions",
  "pickBIf": "your group needs to divide shared costs once, free, with no ads and no app for some members",
  "description": "TravelSpend vs Tricount: a trip-budget tracker with offline entry and debt splitting against a free group-settlement app, compared on features and ratings."
 },
 {
  "a": "1money", "b": "cashew",
  "why": "If Android is your only device, 1Money does the job; if you also use iOS or the web and want open-source code, Cashew is the broader tracker. Both are freemium and work without bank sync, storing data locally: 1Money keeps multiple accounts, multi-currency, budgets and savings goals, while Cashew adds subscription tracking, debt payoff plans and budget cycles matched to your cash flow. Pricing transparency differs — Cashew Pro lists $11.99 a year, $1.49 monthly or a single $19.99 lifetime payment, whereas 1Money's Premium comes through in-app purchases at unpublished prices. Store evidence also differs: Cashew shows 4.9 on the App Store and 4.89 on Google Play from 28,000 ratings, while 1Money's listing has no rating figures, though trackers count 5M+ installs.",
  "verdict": "1Money suits Android-only users who want a simple offline expense tracker with accounts, budgets and goals, accepting in-app Premium pricing. Cashew fits multi-device users who value open-source code, transparent Pro tiers and extras like subscription and debt tracking.",
  "keyDifferences": [
   "Platforms: 1Money runs on Android only; Cashew covers Android, iOS and web",
   "Open source: Cashew is built with Flutter and published as open source; 1Money is closed",
   "Pro pricing: Cashew Pro lists $1.49 monthly, $11.99 yearly and a one-time $19.99 lifetime option; 1Money's in-app Premium prices are unpublished",
   "Features: Cashew adds subscription tracking and debt payoff plans; both cover budgets, goals, multi-currency and offline use"
  ],
  "pickAIf": "you use only Android and want a lightweight offline tracker with multiple accounts and currencies",
  "pickBIf": "you want an open-source tracker on iOS, Android and web with a lifetime license option",
  "description": "1Money vs Cashew: freemium expense trackers compared on Android-only versus iOS and web, open-source code, Pro pricing, debt features and store ratings."
 },
 {
  "a": "wave", "b": "quickbooks-solopreneur",
  "why": "Pick Wave when client billing comes first — invoicing, estimates and accounting are free on its Starter plan; pick QuickBooks Solopreneur when the job is separating personal and business transactions with quarterly tax estimates. The paid ladders differ: Wave Pro costs $19 a month ($190 a year) and adds automatic bank imports and priority support, while Solopreneur's Lite runs $20 a month ($10 for the first three months) with an upgrade path to QuickBooks Simple Start at $38. Scope follows the audience: Wave lists bank reconciliation, financial statements, payroll and payment acceptance at 2.9% + $0.60 per transaction, whereas Solopreneur stays single-user with mileage tracking on the QuickBooks Online platform. Wave belongs to H&R Block with the US and Canada as main markets; Solopreneur's free plan caps at 1 user, 2 invoices and 5 mileage trips a month.",
  "verdict": "Wave fits freelancers and micro-businesses, mainly in the US and Canada, that want free invoicing plus real accounting with payroll and card payments. QuickBooks Solopreneur suits one-person businesses centered on separating personal and business finances, mileage and quarterly tax estimates.",
  "keyDifferences": [
   "Free tier: Wave Starter includes invoicing and accounting free; Solopreneur's free plan allows 1 user, 2 invoices and 5 mileage trips per month",
   "Paid plans: Wave Pro is $19/month or $190/year; Solopreneur Lite is $20/month (promo $10 for 3 months) with Simple Start at $38/month",
   "Scope: Wave lists bank reconciliation, financial statements and payroll; Solopreneur is single-user with mileage and quarterly tax estimates",
   "Payments: Wave accepts cards at 2.9% + $0.60 per transaction; no payment processing is listed on Solopreneur's card"
  ],
  "pickAIf": "you bill clients regularly and want free invoicing with full accounting, payroll and card acceptance as you grow",
  "pickBIf": "you run a one-person business and mainly need personal/business separation, mileage and quarterly tax estimates",
  "description": "Wave vs QuickBooks Solopreneur: free invoicing with full accounting against Intuit's single-user tier, compared on free limits, plan prices and tax tools."
 },
 {
  "a": "ynab", "b": "coinkeeper-2",
  "why": "Zero-based budgeting where every dollar gets a job is YNAB's entire method, while CoinKeeper leans on a visual coin-card interface with family access — choose by method rather than by price alone. Price structures differ: YNAB charges $14.99 a month or $109 a year after a 34-day trial, whereas CoinKeeper's Platinum is 399 ₽ a month, 1,490 ₽ a year or a one-time 2,990 ₽ license, with Platinum Plus at 599 ₽/2,490 ₽/14,990 ₽. CoinKeeper also keeps a limited free version — 10 categories, 1 income source, with ads — where YNAB's card lists only the trial. Beyond overlapping budgets, goals, reports and auto-categorization, CoinKeeper adds investment tracking, an AI assistant and multi-currency, and YNAB lists a debt payoff plan with bank connections.",
  "verdict": "YNAB fits budgeters who want a strict zero-based method with bank connections and real-time sync across web and mobile at $109 a year. CoinKeeper suits visual budgeters, especially in Russia, who want quick coin-card entry, family access and a one-time Platinum license.",
  "keyDifferences": [
   "Price: YNAB is $14.99/month or $109/year after a 34-day trial; CoinKeeper Platinum is 399 ₽/month, 1,490 ₽/year or a one-time 2,990 ₽",
   "Free tier: CoinKeeper has a limited free version (10 categories, 1 income source, ads); YNAB's card lists only the 34-day trial",
   "Method: YNAB is built on zero-based budgeting with every dollar assigned a job; CoinKeeper uses a coin-card drag interface with family access",
   "Features: CoinKeeper adds investment tracking, an AI assistant and multi-currency; YNAB lists a debt payoff plan and bank connections"
  ],
  "pickAIf": "you want a strict zero-based budgeting method with a 34-day trial, bank connections and real-time sync",
  "pickBIf": "you prefer fast coin-card expense entry, family access and a one-time lifetime license priced in roubles",
  "description": "YNAB vs CoinKeeper: zero-based budgeting method with a yearly plan against a coin-card tracker with a lifetime license, compared on prices and features."
 },
 {
  "a": "expensify", "b": "ramp",
  "why": "Expensify charges per member — Collect at $5 and Control at $18 monthly ($36 pay-per-use, from $9 with an annual plan plus Expensify Card usage) — while Ramp runs its core platform free and earns on card interchange, selling Ramp Plus at $15 per user per month plus a platform fee. Geography separates them: Expensify serves companies in 200+ countries, whereas Ramp issues cards in four regions — the US, Canada, the UK and the EEA — with Enterprise supporting local currency in 30+ countries. Product center differs too: Ramp's base package is unlimited virtual and physical cards with AI-driven savings detection claiming an average 5% saving, while Expensify ties SmartScan, ACH reimbursements, invoicing and bill pay to its corporate card. A final marker: Expensify's card flags it as open source, Ramp's as closed.",
  "verdict": "Expensify fits teams worldwide that want structured expense reports, SmartScan receipt capture and ACH reimbursements on predictable per-member pricing. Ramp suits US, Canadian, UK and EEA companies ready to run spending on its cards and keep the platform itself free.",
  "keyDifferences": [
   "Pricing: Expensify Collect is $5/member/month and Control $18 (from $9 with annual + card use); Ramp's core is free and Plus is $15/user/month plus a platform fee",
   "Coverage: Expensify claims 200+ countries; Ramp covers four card regions — US, Canada, UK, EEA — with local currency in 30+ countries on Enterprise",
   "Model: Ramp funds a free base platform from card interchange with unlimited virtual and physical cards; Expensify monetizes per-member plans and its card",
   "Open source: Expensify's card marks it open source; Ramp's lists it as closed"
  ],
  "pickAIf": "you need expense reports, SmartScan receipt capture and ACH reimbursements across many countries on per-member pricing",
  "pickBIf": "your US or EEA company will put spending on Ramp's cards and wants spend management without a base subscription",
  "description": "Expensify vs Ramp: per-member expense plans against a free interchange-funded spend platform, compared on pricing, cards, country coverage and AI savings."
 }
]

plan = [("taxfix","steuerbot"),("koinx","waltio"),("anaplan","pigment"),("planfakt","finolog"),
        ("travelspend","tricount"),("1money","cashew"),("wave","quickbooks-solopreneur"),
        ("ynab","coinkeeper-2"),("expensify","ramp")]

errs = []
# a/b must match the plan order
for t,(a,b) in zip(texts, plan):
    if t["a"] != a or t["b"] != b:
        errs.append(f"order mismatch: got {t['a']}-{t['b']} expected {a}-{b}")

def sentences(s):
    s2 = re.sub(r"(\d)\.(\d)", r"\1_\2", s)          # protect decimals
    parts = [p for p in re.split(r"[.!?]+(?:\s|$)", s2) if p.strip()]
    return len(parts)

openers = []
descs = []
for t in texts:
    tag = f"{t['a']}-vs-{t['b']}"
    w, v = t["why"], t["verdict"]
    if len(w) < 140: errs.append(f"{tag}: why too short ({len(w)})")
    ns = sentences(w)
    if not (2 <= ns <= 4): errs.append(f"{tag}: why has {ns} sentences")
    if len(v) < 80: errs.append(f"{tag}: verdict too short ({len(v)})")
    kd = t["keyDifferences"]
    if not (2 <= len(kd) <= 4): errs.append(f"{tag}: {len(kd)} keyDifferences")
    for i,k in enumerate(kd):
        if len(k) < 25: errs.append(f"{tag}: keyDiff[{i}] too short ({len(k)})")
    if len(t["pickAIf"]) < 30: errs.append(f"{tag}: pickAIf too short ({len(t['pickAIf'])})")
    if len(t["pickBIf"]) < 30: errs.append(f"{tag}: pickBIf too short ({len(t['pickBIf'])})")
    d = t["description"]
    if not (150 <= len(d) <= 160): errs.append(f"{tag}: description length {len(d)}")
    if "…" in d or "..." in d: errs.append(f"{tag}: ellipsis in description")
    openers.append(" ".join(w.split()[:4]))
    descs.append(d)

if len(set(openers)) != len(openers):
    errs.append(f"first-4-words collision: {openers}")
if len(set(descs)) != len(descs):
    errs.append("duplicate description")

print("opener first-4-words:", *openers, sep="\n  ")
for t in texts:
    print(f"{t['a']}-vs-{t['b']}: why={len(t['why'])}ch/{sentences(t['why'])}sent verdict={len(t['verdict'])} desc={len(t['description'])} kd={len(t['keyDifferences'])}")

if errs:
    print("VALIDATION ERRORS:")
    [print(" -", e) for e in errs]
    sys.exit(1)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"texts": texts}, f, ensure_ascii=False, indent=2)
print("OK ->", OUT, f"({len(texts)} texts)")
