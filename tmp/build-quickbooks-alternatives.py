#!/usr/bin/env python3
# Builds data-site/alternatives-content/QuickBooks.json from the curator+fact-checker
# material (corrections applied: accountedge/gnucash platforms, xero priceDetails),
# then validates it READ-ONLY against the same rules as tools/apply-alternatives.mjs.
import json
import re
import sys
from pathlib import Path

ROOT = Path("D:/Projects/finance-apps-directory")

pkg = {
    "target": "quickbooks-solopreneur",
    "urlKey": "quickbooks",
    "targetSlug": "quickbooks-solopreneur",
    "targetName": "QuickBooks (Online/Solo)",
    "title": "QuickBooks (Online/Solo) Alternatives: 11 Verified Picks for 2026",
    "description": (
        "QuickBooks (Online/Solo) alternatives checked in November 2026: free Wave, "
        "GnuCash and Manager, offline desktop tools, freelancer suites and Xero unlimited users."
    ),
    "intro": (
        "QuickBooks (Online/Solo) is alive and current: our November 8, 2026 check of "
        "quickbooks.intuit.com/solopreneur/ confirmed every catalog figure — the Free plan at $0 "
        "(one user, 2 invoices and 5 mileage trips per month, 1 contractor), Lite at $20/month "
        "($10 for the first 3 months), roughly 10% off for annual payment, and an upgrade path to "
        "QuickBooks Simple Start at $38/month (promo $19). Intuit launched Solopreneur in early 2024 "
        "as the successor to QuickBooks Self-Employed, and it stays a deliberately small toolbox: a "
        "single user, income and expenses, mileage and quarterly tax estimates, with no payroll or "
        "bill-pay among its features. That single-seat design, plus the free plan's monthly caps, is "
        "the usual reason people start looking for QuickBooks (Online/Solo) alternatives. The eleven "
        "below were re-checked against vendor pricing on the same date and cover the jobs Solopreneur "
        "doesn't: genuinely free tools (Wave Starter, GnuCash, Manager Desktop, onbalance), desktop "
        "and offline accounting that keeps data on your own machine (AccountEdge, GnuCash, Manager), "
        "unlimited-user cloud accounting (Xero), freelancer suites with contracts and proposals "
        "(FreshBooks, Bonsai), AI-native ledgers for startups (Puzzle, Digits), and Oracle NetSuite "
        "when the company has outgrown every small-business tool here. Vendor-stated figures carry "
        "the vendor's page; anything estimated is labeled as such."
    ),
    "alternatives": [
        {
            "slug": "wave",
            "blurb": (
                "The closest free replacement: Starter is $0 for invoicing, accounting and receipt "
                "scanning, while Pro adds automatic bank transaction imports at $19/month or $190/year. "
                "Online payments cost 2.9% + $0.60 per transaction on the free Starter tier; on Pro the "
                "fee is $0 for the first 10 transactions each month. Human advisory services start at "
                "$149/month, H&R Block has owned Wave since 2019, and payment processing works in the "
                "US and Canada."
            ),
            "bestFor": "solopreneurs who want free invoicing and accounting without Intuit",
        },
        {
            "slug": "xero",
            "blurb": (
                "The full-accounting step up: Early is $27/month with limits of 20 invoices and 5 bills "
                "per month (plus unlimited quotes), Growing is $59, and Established at $97 adds "
                "multi-currency, projects and expense claims. Every plan includes unlimited users — the "
                "contrast with Solopreneur's single seat — and US payroll is a paid add-on at $36/month "
                "plus $6 per employee. A 30-day trial is available."
            ),
            "bestFor": "businesses that need a second pair of hands on the books",
        },
        {
            "slug": "freshbooks",
            "blurb": (
                "An invoicing-first upgrade path: Lite is $23/month for up to 5 billable clients, Plus "
                "$43 for 50, Premium $70 for unlimited, and Select is priced by quote. Payroll runs "
                "$40/month plus $6 per user, extra team members cost $11/month each, annual billing "
                "takes roughly 10% off, and every plan starts with a 30-day free trial."
            ),
            "bestFor": "service businesses that invoice clients and track time weekly",
        },
        {
            "slug": "bonsai",
            "blurb": (
                "A freelancer workspace where invoices sit beside e-signed contracts, proposals, time "
                "tracking and a light CRM. Annual billing undercuts Solopreneur Lite: Basic $15/month "
                "($9 billed annually), Essentials $25 ($19), Premium $39 ($29) and Elite $59 ($49, "
                "minimum three users). It runs on the web with iPhone, Mac and Android apps."
            ),
            "bestFor": "freelancers who want contracts and proposals with their invoices",
        },
        {
            "slug": "accountedge",
            "blurb": (
                "Desktop accounting that runs locally on Mac and Windows — sales, purchases, banking, "
                "payroll, inventory and time billing. Current plans are subscriptions: Pro $20/month, "
                "Network Edition $30/month for 2 users, Hosted $50/month per user and Connect from "
                "$15/month; a one-time Pro license around $399 appears in third-party reports only. "
                "There is no native iOS app — AccountEdge Mobile was discontinued in 2021 — and remote "
                "access goes through the browser-based AccountEdge Connect or AccountEdge Hosted."
            ),
            "bestFor": "owners who want their books stored on their own Mac or PC",
        },
        {
            "slug": "manager",
            "blurb": (
                "The no-strings desktop option: the Desktop edition is free with no limits on time, "
                "transaction volume or ads, and the source-available Server edition (FSL-1.1-Apache-2.0) "
                "ships as free self-hosted builds for Windows, macOS and Linux in the official GitHub "
                "repository. The cloud edition is one flat plan at $59/month with unlimited users and "
                "businesses after a 14-day trial."
            ),
            "bestFor": "double-entry bookkeeping offline without a subscription",
        },
        {
            "slug": "gnucash",
            "blurb": (
                "Free software in the literal sense: GPL-licensed double-entry accounting for Windows, "
                "macOS and Linux that runs fully offline — accounts, journal entries, statement "
                "reconciliation, budgets, investments and reports. There are no official mobile apps; "
                "the former Android companion has been unsupported since 2018 and its Play Store page "
                "is gone. The latest release, 5.17, shipped in September 2026."
            ),
            "bestFor": "offline small-business accounting that costs nothing",
        },
        {
            "slug": "puzzle",
            "blurb": (
                "AI-native accounting for startups: a general ledger built for automation, automatic "
                "transaction categorization and GAAP-ready statements the company claims automate 85–95% "
                "of bookkeeping. Plans run Starter $30/month, Core $72, Complete $120 and Scale $360, "
                "with a 14-day free trial and support services from $99/month. Web only."
            ),
            "bestFor": "startups that want their books closed in real time",
        },
        {
            "slug": "digits",
            "blurb": (
                "Agentic AI bookkeeping that watches the ledger around the clock and adds AI bill pay, "
                "invoicing and real-time reports: Essentials $65/month, Core $100 and Pro $250 — the top "
                "tier is still marked \u201ccoming soon\u201d on the site. There are no per-user fees, the trial "
                "runs 30 days, and native apps cover iPhone and iPad with no Android version."
            ),
            "bestFor": "small businesses automating bookkeeping without seat pricing",
        },
        {
            "slug": "onbalance",
            "blurb": (
                "A free mobile companion for tracking money between accounting jobs: transactions are "
                "entered by hand, the app works offline, and data is protected with end-to-end "
                "encryption. Multi-currency support includes crypto, a cash-flow projection is built in, "
                "and the store listings show no ads and no in-app purchases on iOS, iPadOS and Android."
            ),
            "bestFor": "solopreneurs who want free, offline expense tracking on their phone",
        },
        {
            "slug": "oracle-netsuite",
            "blurb": (
                "The endpoint when a business outgrows every tool above: financials, invoicing, billing, "
                "multi-currency, orders and inventory in one cloud ERP — the original cloud business "
                "suite, founded as NetLedger in 1998 and part of Oracle since 2016. NetSuite publishes "
                "no prices; the catalog's figures (about $99–199 per full user monthly, a "
                "$1,000–2,500/month license, implementation from ~$25,000) are integrator estimates."
            ),
            "bestFor": "companies that need an ERP, not a single-user app",
        },
    ],
    "faq": [
        {
            "q": "Are there free alternatives to QuickBooks Solopreneur?",
            "a": (
                "Yes — four of the eleven cost nothing, all re-verified in November 2026: Wave Starter "
                "(free invoicing, accounting and receipt scanning; payments cost 2.9% + $0.60 per "
                "transaction), GnuCash (free GPL desktop software), Manager Desktop (free with no time "
                "or transaction limits and no ads) and onbalance (a free mobile tracker with manual "
                "entry and offline mode). QuickBooks' own Free plan is real but tight: 2 invoices, 5 "
                "mileage trips and 1 contractor per month."
            ),
        },
        {
            "q": "Do any QuickBooks (Online/Solo) alternatives work offline?",
            "a": (
                "Three run on your own machine: GnuCash and Manager Desktop store data locally and work "
                "without an internet connection, and AccountEdge Pro runs locally on Mac and Windows "
                "with optional browser-based remote access through AccountEdge Connect. On mobile, "
                "onbalance is built to work offline with end-to-end encryption. The rest — Xero, Wave, "
                "FreshBooks, Bonsai, Puzzle, Digits and NetSuite — are cloud services that need a "
                "connection."
            ),
        },
        {
            "q": "Is anything cheaper than Solopreneur Lite at $20/month?",
            "a": (
                "Bonsai Basic is $9/month billed annually ($15 monthly), and Wave Pro undercuts Lite at "
                "$19/month or $190/year while adding automatic bank imports. Solopreneur's $10 promo "
                "applies only to the first 3 months, after which Lite renews at $20 (about 10% less on "
                "annual billing). Wave Starter, Manager Desktop, GnuCash and onbalance are free outright."
            ),
        },
        {
            "q": "Which alternative supports more than one user?",
            "a": (
                "Solopreneur is limited to a single user by design, so multi-user work means switching: "
                "Xero includes unlimited users on every plan starting at Early $27/month, Manager Cloud "
                "is a flat $59/month with unlimited users and businesses, Digits charges no user fees, "
                "FreshBooks adds members at $11/month each, and AccountEdge's Network Edition covers 2 "
                "users at $30/month."
            ),
        },
        {
            "q": "What happened to Mint, and is Solopreneur its replacement?",
            "a": (
                "Intuit shut Mint down on March 23, 2024 and now points Mint users to Credit Karma, "
                "which never reproduced Mint's budgeting tools. QuickBooks Solopreneur descends from a "
                "different product: Intuit launched it in early 2024 as the successor to QuickBooks "
                "Self-Employed, so it inherits tax estimates and mileage tracking rather than Mint-style "
                "consumer budgeting. For plain budgeting and spending plans, GnuCash and onbalance from "
                "this list are the closer free options."
            ),
        },
        {
            "q": "When is it time to move beyond QuickBooks Solopreneur?",
            "a": (
                "When the single seat and the feature list start to bite — the plan covers invoicing, "
                "income and expenses, mileage and quarterly tax estimates, with no payroll or bill-pay. "
                "Xero Established at $97/month adds multi-currency, projects and expense claims with "
                "unlimited users; Puzzle and Digits automate categorization and reporting for growing "
                "startups; Oracle NetSuite (quoted pricing; integrator estimates run $99–199 per user "
                "monthly) is the ERP bracket above them all."
            ),
        },
    ],
    "sources": [
        "https://quickbooks.intuit.com/solopreneur/",
        "https://www.xero.com/us/pricing-plans/",
        "https://www.xero.com/signup",
        "https://www.waveapps.com/pricing",
        "https://www.freshbooks.com/pricing",
        "https://www.hellobonsai.com/pricing",
        "https://www.accountedge.com/",
        "https://www.accountedge.com/accountedge-connect/",
        "https://www.manager.io/download",
        "https://github.com/Manager-io/Manager",
        "https://www.gnucash.org",
        "https://wiki.gnucash.org/wiki/GnuCash_and_Mobile_Devices",
        "https://www.puzzle.io",
        "https://digits.com",
        "https://www.netsuite.com",
        "https://apps.apple.com/us/app/id6748141364",
        "https://play.google.com/store/apps/details?id=digital.smarthead.onbalance.production",
        "https://support.creditkarma.com/s/article/Intuit-Mint-and-Credit-Karma",
    ],
}

# ---------- validation (mirror of tools/apply-alternatives.mjs, read-only) ----------
problems = []
apps = json.loads((ROOT / "database" / "apps.json").read_text(encoding="utf-8-sig"))
targets = json.loads((ROOT / "data-site" / "alternatives-targets.json").read_text(encoding="utf-8"))
by_slug = {a["slug"]: a for a in apps}

target = next(
    (t for t in targets if t["name"] == pkg["targetName"] or (pkg["targetSlug"] and t["slug"] == pkg["targetSlug"])),
    None,
)
if not target:
    problems.append("target не найден в alternatives-targets.json")
if not pkg["urlKey"] or not re.fullmatch(r"[a-z0-9-]{2,60}", pkg["urlKey"]):
    problems.append("urlKey некорректен")
alts = pkg["alternatives"]
if not isinstance(alts, list) or not (6 <= len(alts) <= 12):
    problems.append("alternatives должен быть 6..12")
slugs = [a["slug"] for a in alts]
if len(set(slugs)) != len(slugs):
    problems.append("дубликаты в alternatives")
for s in slugs:
    app = by_slug.get(s)
    if not app:
        problems.append(f"slug вне базы: {s}")
    elif app.get("status") == "discontinued":
        problems.append(f"discontinued: {s}")
    elif pkg["targetSlug"] and s == pkg["targetSlug"]:
        problems.append(f"альтернатива совпадает с целью: {s}")
for a in alts:
    if not a["blurb"] or len(a["blurb"].strip()) < 60:
        problems.append(f"blurb для {a['slug']} короче 60")
    if not a["bestFor"] or len(a["bestFor"].strip()) < 15:
        problems.append(f"bestFor для {a['slug']} короче 15")
if not (15 <= len(pkg["title"]) <= 70):
    problems.append("title должен быть 15..70")
if not (70 <= len(pkg["description"]) <= 170):
    problems.append("description должен быть 70..170")
if len(pkg["intro"].strip()) < 200:
    problems.append("intro короче 200")
faq = pkg["faq"]
if not isinstance(faq, list) or not (3 <= len(faq) <= 6):
    problems.append("faq должен быть 3..6")
else:
    for item in faq:
        if not item["q"] or len(item["q"]) < 15:
            problems.append("вопрос faq слишком короткий")
        if not item["a"] or len(item["a"]) < 40:
            problems.append("ответ faq слишком короткий")
# urlKey uniqueness against already-finalized packages
existing = {}
for f in (ROOT / "data-site" / "alternatives-content").glob("*.json"):
    if f.name != "QuickBooks.json":
        d = json.loads(f.read_text(encoding="utf-8"))
        existing[f.name] = d.get("urlKey")
if pkg["urlKey"] in existing.values():
    problems.append(f"urlKey дублируется: {existing}")

metrics = {
    "title": len(pkg["title"]),
    "description": len(pkg["description"]),
    "intro": len(pkg["intro"].strip()),
    "minBlurb": min(len(a["blurb"]) for a in alts),
    "minBestFor": min(len(a["bestFor"]) for a in alts),
    "faqCount": len(faq),
    "minQ": min(len(f["q"]) for f in faq),
    "minA": min(len(f["a"]) for f in faq),
    "sources": len(pkg["sources"]),
    "existingUrlKeys": existing,
}

out_path = ROOT / "data-site" / "alternatives-content" / "QuickBooks.json"
if problems:
    print(json.dumps({"problems": problems, "metrics": metrics, "written": None}, indent=1))
    sys.exit(1)
out_path.write_text(json.dumps(pkg, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
round_trip = json.loads(out_path.read_text(encoding="utf-8"))
print(json.dumps({"problems": [], "metrics": metrics, "written": str(out_path),
                  "roundTripOk": round_trip["title"] == pkg["title"]}, indent=1))
