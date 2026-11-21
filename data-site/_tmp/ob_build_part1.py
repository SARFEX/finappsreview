# -*- coding: utf-8 -*-
"""Build data-site/compare-legacy-texts-1.json (part 1 of 7: onbalance pairs)."""
import json, re, sys

TEXTS = [
 {
  "a": "onbalance", "b": "wave",
  "why": "Both tools cost nothing to start, but Wave is built for billing clients from a browser while onbalance is a phone app for private, offline money tracking. The paid paths diverge sharply: Wave gates automatic bank imports and priority support behind its Pro plan at $19 a month ($190 a year), while onbalance has no paid tier, ads or in-app purchases at all. Feature sets differ just as much, since Wave covers invoicing, estimates, payroll and tax estimates with card acceptance at 2.9% plus $0.60 per transaction, whereas onbalance centers on manual transactions, multi-currency records, crypto support and cash-flow projection. Wave runs on web, iOS and Android; onbalance stays mobile-only with end-to-end encryption.",
  "verdict": "onbalance suits solopreneurs who want a free, private ledger on their phone: manual entry, offline mode, end-to-end encryption. Wave is the pick for micro-businesses that bill clients — free Starter plan in the browser, Pro at $19/month for bank imports and advisory services from $149/month.",
  "keyDifferences": [
   "Price: onbalance is fully free with no ads or in-app purchases; Wave Pro costs $19/month ($190/year)",
   "Invoicing: Wave includes client invoicing, estimates and payroll; onbalance has no invoicing module",
   "Payments: Wave accepts cards at 2.9% + $0.60 per transaction; onbalance processes no payments",
   "Data: onbalance works offline with end-to-end encryption; Wave imports bank transactions in the cloud"
  ],
  "pickAIf": "You track income and expenses manually on a phone and want offline, encrypted storage with no subscription.",
  "pickBIf": "You need to bill clients, take card payments and let automatic bank imports feed your books.",
  "description": "onbalance is a free offline mobile ledger with end-to-end encryption; Wave adds free cloud invoicing and paid bank imports at $19 a month. Compare them here."
 },
 {
  "a": "onbalance", "b": "freshbooks",
  "why": "FreshBooks prices access by client count — Lite at $23 a month for up to 5 clients, Plus at $43 for 50, Premium at $70 for unlimited — whereas onbalance costs nothing at all. As a 13-feature cloud service, FreshBooks adds time tracking, receipt scanning, multi-currency billing and payroll at $40 a month plus $6 per user; onbalance lists eight features built around manual entry, multi-currency records, crypto support and cash-flow projection. FreshBooks holds a 4.1 Google Play rating from 5,970 reviews and offers 30 days free, while onbalance is mobile-only on iOS, iPadOS and Android, working offline with end-to-end encryption.",
  "verdict": "FreshBooks fits freelancers whose work revolves around billing: time tracking, receipt scanning and payroll under one subscription from $23 to $70 a month. onbalance is for solo owners who just need private income-and-expense records on a phone — free, offline, encrypted, with no client billing.",
  "keyDifferences": [
   "Price: onbalance is free without ads; FreshBooks charges $23–$70/month depending on client count",
   "Billing: FreshBooks invoices clients with time tracking and receipt scanning; onbalance records transactions manually only",
   "Payroll: FreshBooks sells it as an add-on at $40/month + $6 per user; onbalance offers no payroll",
   "Reviews: FreshBooks shows a 4.1 rating from 5,970 Google Play reviews; onbalance lists no store rating"
  ],
  "pickAIf": "You want a free, offline, phone-based record of money with end-to-end encryption and no client billing.",
  "pickBIf": "You invoice clients regularly and want time tracking, receipt scanning and payroll in one subscription.",
  "description": "FreshBooks charges $23–$70 a month by client count with a 4.1 Google Play rating; onbalance stays free, offline and encrypted. See which invoicing fits."
 },
 {
  "a": "onbalance", "b": "gnucash",
  "why": "Choose GnuCash for structured double-entry books with budgets, investments and bank reconciliation on a desktop; choose onbalance for quick, private money tracking on a phone. GnuCash ships as free software under the GPL for Windows, macOS and Linux (plus an Android build) and has been developed since 1998, while onbalance is a closed but fully free app for iOS, iPadOS and Android without ads or in-app purchases. Feature depth differs too: GnuCash lists 11 features including invoicing, budgets and investment tracking, while onbalance lists eight centered on manual transactions, multi-currency records, crypto support and cash-flow projection.",
  "verdict": "GnuCash is the tool for owners who keep formal double-entry accounts, reconcile statements and track investments on a computer at zero cost. onbalance wins when the ledger should live in your pocket: simple manual entry, offline mode and end-to-end encryption on a phone.",
  "keyDifferences": [
   "Platforms: GnuCash targets Windows, macOS, Linux and Android; onbalance runs on iOS, iPadOS and Android",
   "Scope: GnuCash adds budgets, investment tracking and invoicing; onbalance focuses on cash-flow projection",
   "License: GnuCash is GPL open source; onbalance is closed but free with no ads or in-app purchases",
   "Privacy: onbalance encrypts data end-to-end; GnuCash keeps books in local desktop files"
  ],
  "pickAIf": "You keep structured double-entry books with budgets, investments and bank reconciliation on a desktop.",
  "pickBIf": "You want quick manual money tracking on a phone, encrypted and offline, without accounting jargon.",
  "description": "GnuCash is GPL-licensed double-entry desktop software since 1998; onbalance is a free encrypted mobile ledger. Compare their platforms and feature depth."
 },
 {
  "a": "onbalance", "b": "manager",
  "why": "If your business needs full double-entry accounting with invoices and payroll, Manager delivers it on desktop, web or your own server; if you only track money on a phone, onbalance does it for free and offline. Manager's desktop edition is free with no time, usage or ad limits, its cloud is a flat $59 a month for unlimited users and businesses, and its server source is published under FSL-1.1-Apache-2.0. onbalance has no paid tier at all. Feature sets overlap on multi-currency and reports, but Manager adds payroll and financial statements while onbalance counters with crypto support, cash-flow projection and end-to-end encryption.",
  "verdict": "Manager is built for a small company that needs invoices, payroll and financial statements on Windows, macOS, Linux or a self-hosted server — free on desktop, $59/month in the cloud. onbalance serves solo owners recording money on a phone, offline and encrypted, without plans or limits.",
  "keyDifferences": [
   "Price: Manager desktop is free and its cloud costs $59/month flat; onbalance is free with no paid tier",
   "Platforms: Manager runs on Windows, macOS, Linux and web; onbalance is limited to iOS, iPadOS and Android",
   "Features: Manager includes invoicing and payroll; onbalance offers crypto support and cash-flow projection",
   "Deployment: Manager can be self-hosted (source under FSL-1.1-Apache-2.0); onbalance keeps data on-device"
  ],
  "pickAIf": "You run a small company that needs invoices, payroll and financial statements on desktop or your own server.",
  "pickBIf": "You are a solo owner who records money on a phone and values offline access, encryption and a zero price.",
  "description": "Manager gives free desktop accounting, self-hosting and a $59/month cloud with payroll; onbalance keeps tracking free, offline and encrypted on mobile."
 },
 {
  "a": "onbalance", "b": "frappe-books",
  "why": "Do you need client invoices and inventory in an offline double-entry ledger, or a private cash-flow planner on your phone? Frappe Books answers the first: it installs on Windows, macOS and Linux, keeps books in a local database and covers invoices, quotations, payments, inventory plus P&L and balance-sheet reports. onbalance answers the second: it runs on iOS, iPadOS and Android, works offline with end-to-end encryption and lists eight features around manual transactions, multi-currency, crypto support and cash-flow projection. Both cost nothing, but Frappe Books is open source while onbalance is closed with no ads or in-app purchases.",
  "verdict": "Frappe Books is the choice for freelancers and small businesses that invoice clients and want double-entry books, inventory and standard reports fully offline on a desktop. onbalance fits solo owners who plan cash flow on a phone with manual entry, multi-currency records and encryption.",
  "keyDifferences": [
   "Invoicing: Frappe Books creates invoices, quotations and inventory records; onbalance has no billing module",
   "Platforms: Frappe Books is desktop-only (Windows, macOS, Linux); onbalance runs on iOS, iPadOS and Android",
   "License: both are free, but Frappe Books is open source while onbalance is closed and ad-free",
   "Reports: Frappe Books produces P&L and balance sheets; onbalance leans on cash-flow projection"
  ],
  "pickAIf": "You invoice clients and need double-entry reports such as P&L and balance sheet on a desktop, offline.",
  "pickBIf": "You track income, expenses and cash flow on a phone and want encryption without any setup.",
  "description": "Frappe Books is a free open-source desktop ledger with invoicing and inventory; onbalance is an encrypted mobile cash-flow tracker. See where each one fits."
 },
 {
  "a": "onbalance", "b": "xero",
  "why": "Xero's US plans start at $27 a month for 20 invoices and climb to $97 for the Established tier, while onbalance carries no price tag — free, offline, no ads. Xero includes unlimited users on every plan, an ecosystem of hundreds of third-party apps and a payroll add-on at $36 a month plus $6 per employee. Its 14 features span bank reconciliation, multi-currency, tax estimates, cash-flow projection and an AI assistant; onbalance concentrates on manual transactions, crypto support, shared access and offline cash-flow planning on iOS, iPadOS and Android.",
  "verdict": "Xero suits growing businesses that need bank feeds, multi-currency books, projects and an app ecosystem, with unlimited users from $27 to $97 per month. onbalance serves solopreneurs who enter transactions by hand on a phone and want data encrypted, offline and free of subscriptions.",
  "keyDifferences": [
   "Price: onbalance is free without ads; Xero's US tiers cost $27, $59 or $97 per month",
   "Users: Xero includes unlimited users on all plans; onbalance supports shared access on mobile",
   "Integrations: Xero connects to hundreds of third-party apps and banks; onbalance has no integrations",
   "Payroll: Xero sells it at $36/month + $6 per employee; onbalance offers no payroll"
  ],
  "pickAIf": "You need bank reconciliation, multi-currency, projects and an app ecosystem for a growing team.",
  "pickBIf": "You want manual bookkeeping on a phone that stays offline, encrypted and completely free.",
  "description": "Xero runs $27–$97 a month with unlimited users and hundreds of third-party apps; onbalance is free and offline. See which accounting model suits your business."
 },
 {
  "a": "onbalance", "b": "quickbooks-solopreneur",
  "why": "QuickBooks Solopreneur targets one-person businesses that must split personal and business spending and estimate quarterly taxes; onbalance serves the same solo owner who would rather keep records offline, encrypted and free. Intuit caps the free tier at 2 invoices, 5 mileage trips and 1 contractor a month, with Lite at $20 monthly ($10 promotional for the first three months). Feature sets barely overlap: Solopreneur adds mileage tracking and quarterly tax estimates to invoicing, while onbalance counts multi-currency, crypto support and cash-flow projection. Solopreneur runs as a single-user product on the QuickBooks Online platform; onbalance works offline on iOS, iPadOS and Android.",
  "verdict": "QuickBooks Solopreneur is aimed at self-employed users who want invoicing, mileage capture and quarterly tax estimates in one Intuit product, free or from $20 a month. onbalance remains the free route: manual income and expense tracking on a phone, no caps, no subscription, end-to-end encrypted.",
  "keyDifferences": [
   "Price: onbalance is fully free; Solopreneur's free tier caps at 2 invoices/month and Lite costs $20/month",
   "Taxes: Solopreneur estimates quarterly taxes and logs mileage; onbalance offers no tax features",
   "Data: onbalance works offline with end-to-end encryption; Solopreneur lives on QuickBooks Online",
   "Limits: Solopreneur is single-user with 2 free invoices a month; onbalance sets no usage caps"
  ],
  "pickAIf": "You want free, offline money tracking on your phone with encryption and no invoice or user caps.",
  "pickBIf": "You need quarterly tax estimates, mileage tracking and invoicing in a single-user Intuit product.",
  "description": "QuickBooks Solopreneur bundles invoicing, mileage and tax estimates from $0 to $20 a month; onbalance is free and offline. Compare their fit for solo owners."
 },
 {
  "a": "onbalance", "b": "zipbooks",
  "why": "ZipBooks is a cloud bookkeeping service whose free Starter tier still sends unlimited invoices; onbalance is a phone app whose freeness means no cloud at all. ZipBooks scales through Smarter at $15 and Sophisticated at $35 a month and takes 2.9% plus $0.30 per card payment, while onbalance never charges and shows no ads or in-app purchases. Automation is the dividing line: ZipBooks auto-categorizes transactions, reconciles banks and produces financial statements, whereas onbalance relies on manual entry and adds multi-currency, crypto support and cash-flow projection offline with end-to-end encryption.",
  "verdict": "ZipBooks suits small businesses that want unlimited free invoicing plus automatic categorization and bank connections, accepting cloud storage and tiers at $15–$35 a month. onbalance fits solopreneurs who would rather type transactions themselves, keep data on-device and encrypted, and pay nothing.",
  "keyDifferences": [
   "Price: both are free to start; ZipBooks charges $15–$35/month for higher tiers, onbalance never charges",
   "Invoicing: ZipBooks sends unlimited invoices even on the free tier; onbalance has no invoicing module",
   "Automation: ZipBooks auto-categorizes and reconciles bank transactions; onbalance is manual-entry only",
   "Privacy: onbalance encrypts data end-to-end and works offline; ZipBooks stores books in its cloud"
  ],
  "pickAIf": "You send invoices regularly and want free unlimited invoicing with automatic categorization.",
  "pickBIf": "You prefer manual, on-device tracking with encryption and zero cost over cloud automation.",
  "description": "ZipBooks offers unlimited free invoices with paid plans at $15–$35 a month; onbalance tracks money offline, encrypted and free. See which bookkeeping fits."
 },
 {
  "a": "onbalance", "b": "kashoo",
  "why": "Kashoo, marketed as the simplest accounting app, charges a flat subscription of about $30 a month; onbalance delivers its mobile ledger free with no ads or in-app purchases. Kashoo imports bank transactions automatically and categorizes them, doubling as a client invoicing tool with multi-currency support. onbalance enters every transaction by hand and stays offline, trading automation for end-to-end encryption, crypto support and cash-flow projection on iOS, iPadOS and Android. Kashoo runs on web, iOS and Android and offers a 14-day free trial before its flat fee kicks in.",
  "verdict": "Kashoo works for micro-business owners who want bank imports, invoicing and automatic categorization handled for one flat fee of roughly $30 a month. onbalance is the free alternative: manual entry in exchange for offline, end-to-end-encrypted records on your phone.",
  "keyDifferences": [
   "Price: onbalance is free with no ads; Kashoo charges a flat subscription of about $30/month (14-day trial)",
   "Automation: Kashoo imports and auto-categorizes bank transactions; onbalance is manual-entry only",
   "Invoicing: Kashoo includes client invoicing; onbalance focuses on cash-flow projection instead",
   "Data: onbalance keeps records on-device with end-to-end encryption; Kashoo stores books in its cloud"
  ],
  "pickAIf": "You accept manual entry to keep records free, offline and end-to-end encrypted on your phone.",
  "pickBIf": "You want bank transactions imported, categorized and invoiced for one flat monthly fee.",
  "description": "Kashoo simplifies cloud books for about $30 a month with bank imports; onbalance stays free, offline and encrypted. Compare their small-business approaches."
 }
]

def sentences(s):
    return [p for p in re.split(r'(?<=[.!?])\s+', s.strip()) if p]

errors = []
if len(TEXTS) != 9:
    errors.append(f"expected 9 texts, got {len(TEXTS)}")

plan = [("onbalance","wave"),("onbalance","freshbooks"),("onbalance","gnucash"),
        ("onbalance","manager"),("onbalance","frappe-books"),("onbalance","xero"),
        ("onbalance","quickbooks-solopreneur"),("onbalance","zipbooks"),("onbalance","kashoo")]
for i,(t,pp) in enumerate(zip(TEXTS, plan)):
    if (t["a"], t["b"]) != pp:
        errors.append(f"text {i}: pair {t['a']}/{t['b']} != plan {pp}")

openers = set()
descs = set()
for i, t in enumerate(TEXTS):
    tag = f"{t['a']}-vs-{t['b']}"
    why = t["why"]
    if len(why) < 140: errors.append(f"{tag}: why too short ({len(why)})")
    ns = len(sentences(why))
    if not (2 <= ns <= 4): errors.append(f"{tag}: why has {ns} sentences")
    if len(t["verdict"]) < 80: errors.append(f"{tag}: verdict too short ({len(t['verdict'])})")
    kd = t["keyDifferences"]
    if not (2 <= len(kd) <= 4): errors.append(f"{tag}: {len(kd)} keyDifferences")
    for j, k in enumerate(kd):
        if len(k) < 25: errors.append(f"{tag}: keyDifference {j} too short ({len(k)})")
    if len(t["pickAIf"]) < 30: errors.append(f"{tag}: pickAIf too short ({len(t['pickAIf'])})")
    if len(t["pickBIf"]) < 30: errors.append(f"{tag}: pickBIf too short ({len(t['pickBIf'])})")
    d = len(t["description"])
    if not (150 <= d <= 160): errors.append(f"{tag}: description length {d} (need 150-160)")
    if "…" in t["description"]: errors.append(f"{tag}: description contains ellipsis")
    first4 = " ".join(why.split()[:4]).lower()
    if first4 in openers: errors.append(f"{tag}: opener '{first4}' repeats")
    openers.add(first4)
    if t["description"] in descs: errors.append(f"{tag}: description repeats")
    descs.add(t["description"])
    print(f"{tag}: why={len(why)}c/{ns}s verdict={len(t['verdict'])}c desc={d}c opener='{first4}'")

if errors:
    print("\nFAILURES:")
    for e in errors: print(" -", e)
    sys.exit(1)

out_path = "compare-legacy-texts-1.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump({"texts": TEXTS}, f, ensure_ascii=False, indent=1)
    f.write("\n")

# re-read to confirm valid JSON
back = json.load(open(out_path, encoding="utf-8"))
assert len(back["texts"]) == 9
print("\nOK: wrote", out_path, "with", len(back["texts"]), "texts")
