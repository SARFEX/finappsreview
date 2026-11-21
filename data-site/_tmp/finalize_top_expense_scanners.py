# Finalize top-expense-report-scanners:
# apply fact-checker correction (why: twelve -> nineteen/twelve/tail) + card-grounded polish.
# Facts sourced from data-site/digest/expense-management.json and digest/business-accounting.json (onbalance).
import json

PATH = r"D:\Projects\finance-apps-directory\data-site\tops-content\top-expense-report-scanners.json"

d = json.load(open(PATH, encoding="utf-8"))

# ---------- why (correction applied: nineteen active services, twelve ranked, three in tail;
#               subscription-only narrative fixed to match criteria.pricingModel=subscription) ----------
d["why"] = (
    "The pair of required features mirrors the job to be done: a scanner without expense reports leaves "
    "employees retyping approved data, and an expense module without receipt capture lets paper back in at "
    "the first corporate card transaction. Nineteen active catalog services in expense-management clear both "
    "bars (receiptScanning + expenseReports); the editorial order ranks twelve of them, and the page's 'Full "
    "catalog match' tail shows three more (bakuraku, bill-dock, minute7). The tail applies the catalog's "
    "subscription-only pricing filter, so it lists only those three: the freemium services outside the order — "
    "receiptsai, simplywise, nqoodlet — and itemize, whose pricing model the catalog leaves unknown, do not "
    "appear there. The ranked twelve mixes five freemium and seven subscription services, every one sells a "
    "paid plan, and no purely free app enters the ranking. onbalance marks the opposite edge: a free, offline "
    "cash-flow planner for solopreneurs whose catalog card lists manual entry but neither required feature, so "
    "it stays out."
)

# ---------- intro ----------
d["intro"] = (
    "Expensify, Ramp and SAP Concur are the best receipt scanner apps and services of 2026: Expensify turns "
    "receipt photos into approved reports with unlimited SmartScan on a free plan and flat $5-per-member "
    "pricing, Ramp attaches AI-assembled expense reports to a free, card-funded spend platform, and SAP Concur "
    "bills enterprises per expense report from $7 while plugging into SAP ERP. Nineteen active catalog services "
    "in expense-management clear both hard requirements — receipt scanning and expense reports — and this "
    "ranking orders twelve of them by scanning quality, approval workflow, accounting integrations and price. "
    "Prices for the top three were re-checked against the vendors' own pages in November 2026, and the "
    "shortlist was read against six 2026 expert roundups, including Bill.com, Forbes Advisor, People Managing "
    "People and OFX. The live search results for best receipt scanner apps tell the same story: Bill.com, "
    "Forbes Advisor and Fyle — names we already cite — sit in the current top ten alongside QuickBooks, Rho, "
    "Setapp and Spark Receipt. The list deliberately mixes pricing models: freemium platforms with working free "
    "tiers — Expensify's Submit and Ramp's interchange-funded core — stand next to pure subscriptions, from the "
    "accountant-facing Dext to the enterprise suite SAP Concur. Seven participants run pure subscriptions, five "
    "are freemium with paid tiers, every one sells a paid plan, and no purely free app qualified. What "
    "separates the leaders is what happens after the photo: OCR that survives crumpled receipts, an approval "
    "chain that does not stall, and a clean hand-off of the finished report to accounting."
)

# ---------- top3 (polish; all facts card-verified, official-site verified by fact-check) ----------
top3 = {
    "expensify": {
        "whyHere": (
            "The roundups we read agree on the winner: Expensify's own guide, Bill.com, People Managing People "
            "and OFX each rank it first or best overall for expense management. The catalog card bundles the "
            "whole receipt-to-reimbursement path — scanning, expense reports, approvals, plus invoicing and "
            "spend management — in one product sold from freelancers to large companies, a reach Expensify puts "
            "at 200+ countries and territories. The free Submit plan carries unlimited SmartScan, so capture is "
            "not gated behind a trial or a scan count."
        ),
        "strengths": [
            "Unlimited SmartScan receipt scanning on the free Submit plan — capture works from day one, not on "
            "a scan-count or time-limited trial",
            "Collect costs a flat $5 per member per month, so a heavy filer costs the same as a light one; "
            "Control is $18 annual or $36 pay-per-use",
            "One product covers scan, report, approval and ACH reimbursement, with the Expensify Card, bill pay "
            "and invoicing alongside, on web, iOS and Android",
        ],
        "lacked": (
            "The advanced Control tier is self-serve rather than custom-priced: $18 per member per month on an "
            "annual subscription or $36 pay-per-use, softened to a $9 floor only for annual Expensify Card "
            "users via a discount of up to 50%. Against Collect's flat $5, that is $4 more per member at best "
            "and $31 more at pay-per-use."
        ),
    },
    "ramp": {
        "whyHere": (
            "Ramp is the card-first counterpoint: Bill.com names it best for a broad spend platform, OFX picks "
            "it for US businesses, and Fyle's 2026 Ramp-vs-Expensify comparison keeps it in the same "
            "conversation as the leader. The core platform costs nothing because Ramp earns on card "
            "interchange, and the required features — receipt scanning, AI-assembled expense reports, savings "
            "detection — sit on top of unlimited virtual and physical cards. The paid Ramp Plus layer is $15 "
            "per user per month plus a platform fee scaled to team size."
        ),
        "strengths": [
            "A genuinely free core with unlimited virtual and physical corporate cards; the paid Ramp Plus "
            "layer costs $15 per user per month",
            "Ramp's AI assistant carries a company-claimed ~5% average saving on company spend — savings "
            "detection runs beside the scanner, not as an add-on",
            "Receipt capture, expense reports and spend management on web, iOS and Android; the Enterprise "
            "plan adds local-currency card issuing in 30+ countries",
        ],
        "lacked": (
            "Coverage is weighted to North America and Western Europe: cards come from Peoples Trust in Canada "
            "and Stripe entities in the UK and EEA, and local-currency issuing in 30+ countries sits behind the "
            "Enterprise plan. The Plus platform fee is also unpublished — Ramp scales it to team size — so the "
            "$15-per-user list price is not the full cost."
        ),
    },
    "sap-concur": {
        "whyHere": (
            "For large organizations, SAP Concur is the pick in both comparisons we read: Bill.com's table "
            "names it best for large enterprises and OFX selects it for complex travel-and-expense workflows. "
            "The scope is wider than a single report — receipt capture, report approval, corporate travel, "
            "invoice processing and an AI assistant, with integration into SAP ERP and other financial systems. "
            "Pricing meters output rather than seats: from $7 per expense report on Base and $11 on Plus, with "
            "unlimited users on every tier."
        ),
        "strengths": [
            "Enterprise T&E depth since SAP's $8.3B acquisition in 2014: receipt capture, approvals, travel and "
            "invoices in one system",
            "Per-report pricing from $7 (Base) / $11 (Plus) with unlimited users, so cost tracks report volume "
            "instead of headcount",
            "SAP ERP integration plus web, iOS and Android clients for the filers and approvers on both ends",
        ],
        "lacked": (
            "The Premium tier moves to a custom quote that depends on configuration and integrations, so "
            "budgeting requires a sales cycle. Per-report fees also scale with filing habits: at $7 per report, "
            "one employee filing four reports a month costs $28 — more than five Expensify Collect seats at $5 "
            "each."
        ),
    },
}

# ---------- apps (positions 4-12; every fact from the catalog cards) ----------
apps = {
    "dext": {
        "whyHere": (
            "Dext (formerly Receipt Bank) is the accountant-facing pick: receipts and invoices arrive by photo "
            "or email, the data is extracted, and it flows automatically into accounting systems. The card "
            "names accounting and bookkeeping firms and their small-business clients as the main users."
        ),
        "strengths": [
            "Capture by photo or email with extraction that publishes straight into accounting systems",
            "Business plans from ~$31.50/month (5 users, 250 documents/month); practice plans run "
            "~$17.70–$25.64 per client/month with a 10-client minimum",
            "Multi-currency and auto-categorization in the feature set; annual payment cuts the price by up to "
            "20%",
        ],
        "lacked": (
            "Subscription only — no free tier — and the entry business plan caps volume at 250 documents a "
            "month for 5 users."
        ),
    },
    "shoeboxed": {
        "whyHere": (
            "Shoeboxed covers the paper end of the problem: receipts can go out in the company's prepaid Magic "
            "Envelope, where humans scan and categorize them, or you scan them yourself with the app. The "
            "output is positioned as IRS-ready reports for freelancers and small businesses."
        ),
        "strengths": [
            "Prepaid Magic Envelope turns paper receipts into scanned, categorized data without your own "
            "scanner work",
            "Four published tiers: Starter $9/month, Pro $29/month, Plus $79/month, Paper Plus $179/month, "
            "each with a discounted annual price",
            "Auto-categorization plus reports and charts on web, Android and iOS",
        ],
        "lacked": (
            "Subscription only — the catalog lists no free tier, and the cheapest entry is Starter at $9/month "
            "($97/year); multi-currency support is also absent from the feature set."
        ),
    },
    "veryfi": {
        "whyHere": (
            "Veryfi is the developer-facing option: an OCR platform whose mobile app and API recognize "
            "receipts, invoices and bank statements in any format, language and currency, returning structured "
            "JSON. It serves expense teams and developers through the same extraction engine."
        ),
        "strengths": [
            "API and app recognize receipts, invoices and bank statements and return structured JSON",
            "Multi-currency, auto-categorization and bank reconciliation in the feature set",
            "Free plan for API evaluation; API Starter from $500/month (~$0.16 per invoice per third-party "
            "reviews)",
        ],
        "lacked": (
            "The API entry point starts at $500/month, and the consumer app's subscription price is not "
            "published by Veryfi — the catalog quotes ~$13.75/month 'according to reviews'."
        ),
    },
    "sparkreceipt": {
        "whyHere": (
            "SparkReceipt is an AI scanner built for freelancers and the self-employed: it scans paper and PDF "
            "receipts, auto-categorizes spending and prepares tax reports, with 190 currencies, bank statement "
            "reconciliation and mileage tracking. The founder first built it for his own bookkeeping."
        ),
        "strengths": [
            "Catalog store ratings: 4.8 on the App Store and 4.6 on Google Play",
            "One Elite plan at $16.65/month billed annually ($199.98/year) already includes 3 seats; an extra "
            "user costs $58/year",
            "190 currencies, bank statement reconciliation and mileage tracking beside receipt scanning",
        ],
        "lacked": (
            "No free tier — a 7-day trial, then a single Elite plan billed annually at $199.98/year, with no "
            "month-to-month option in the catalog."
        ),
    },
    "autoentry": {
        "whyHere": (
            "AutoEntry, a Sage service, extracts data from receipts, invoices, bank statements and expense "
            "reports — including line-level detail — and publishes it into Sage, Xero or QuickBooks. Documents "
            "go in by photo, email or file upload."
        ),
        "strengths": [
            "Line-level recognition for invoices and statements, published straight into Sage, Xero or "
            "QuickBooks",
            "Credit pricing from ~$17/month (£14) for 50 credits — 1 credit per invoice, 2 with line positions, "
            "3 per statement page",
            "One-time packages exist beside the monthly credit plans",
        ],
        "lacked": (
            "Credit accounting makes cost uneven: a statement page costs 3 credits and an invoice with line "
            "positions 2, so heavy months can burn the 50-credit base plan (~$17/month) quickly."
        ),
    },
    "wellybox": {
        "whyHere": (
            "WellyBox flips the workflow: instead of photographing receipts, it finds them automatically in "
            "your email (Gmail, Office 365), collects paper ones through a WhatsApp chatbot, and extracts the "
            "data with AI and OCR. It targets freelancers, small businesses and accountants."
        ),
        "strengths": [
            "Automatic document collection from email and portals (Amazon, eBay) with no manual scanning",
            "Paper receipts come in through a WhatsApp chatbot",
            "Published tiers: Basic $19/month, Business $49/month, Enterprise $99/month on annual billing "
            "($59/$124 month-to-month above Basic)",
        ],
        "lacked": (
            "Web only — the catalog lists no mobile apps — and there is no free tier, just a trial period "
            "before the $19/month Basic plan."
        ),
    },
    "smart-receipts": {
        "whyHere": (
            "Smart Receipts is the mobile-first budget pick: a free app for Android and iOS with manual entry "
            "and basic reports, known for customizable PDF and CSV reports for business trips, taxes and "
            "hand-offs to an accountant. The catalog shows a 2026 release and a 4.8 App Store rating."
        ),
        "strengths": [
            "Free tier covers receipt scanning with manual entry and basic reports; 4.8 App Store rating in "
            "the catalog",
            "Customizable PDF and CSV reports group expenses from 'folders' and categories",
            "Pro at $99.99/year ($8.33/month) or $12.99/month; Max at $139/year ($11.58/month) or $17.99/month",
        ],
        "lacked": (
            "The free tier runs on the mobile apps only and stops at basic reports; Pro costs $99.99/year — "
            "$40/year more than one Expensify Collect seat at $5/month — and the catalog lists no bank "
            "reconciliation."
        ),
    },
    "foreceipt": {
        "whyHere": (
            "Foreceipt turns photos of receipts, invoices and slips into structured expenses for reporting and "
            "taxes, with data synced between the mobile apps and the web version and reports exported to "
            "Excel/PDF. The Canadian developer Relayin Corporation has run it since 2014."
        ),
        "strengths": [
            "Free tier: 100 receipts with 12 months of storage — the full scan-to-report path at zero cost",
            "Individual $5/month billed annually (or $6.99 month-to-month) raises the cap to 200 receipts per "
            "month; Business $12/month covers 2 participants with unlimited receipts",
            "Reports export to Excel/PDF; sync between mobile devices and the web version",
        ],
        "lacked": (
            "The free tier caps receipts at 100 and storage at 12 months, and the feature set lists no bank "
            "reconciliation."
        ),
    },
    "receipt-ai": {
        "whyHere": (
            "Receipt-AI takes input by SMS and email: you text a photo of a receipt, the AI extracts the data "
            "and syncs the expense into Xero and QuickBooks Online. The catalog names duplicate detection as "
            "the other distinguishing feature, and the service targets small businesses and finance teams."
        ),
        "strengths": [
            "Receipts submitted by SMS or email — no capture app step required",
            "Syncs with Xero and QuickBooks Online; duplicate detection included",
            "Free start with 10 receipts; Pro $29/user/month covers 100 receipts, with higher plans up to "
            "$299/month",
        ],
        "lacked": (
            "Web only — the catalog lists no mobile apps — and the free tier stops at 10 receipts, so ongoing "
            "use requires Pro at $29/user/month."
        ),
    },
}

for item in d["top3"]:
    item.update(top3[item["slug"]])

order = d["order"]
existing = {a["slug"]: a for a in d.get("apps", [])}
d["apps"] = []
for slug in order:
    if slug in apps:
        entry = existing.get(slug, {"slug": slug})
        entry.update(apps[slug])
        d["apps"].append(entry)

# ---------- criteria pricingModel: match tops.json criteria + curated.ts enforcement ----------
d["pricingModel"] = "subscription"

# ---------- metadata: bump lastUpdated (convention of sibling tops; no datePublished existed) ----------
d["lastUpdated"] = "2026-11-13"

with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
    f.write("\n")

print("written", PATH)
