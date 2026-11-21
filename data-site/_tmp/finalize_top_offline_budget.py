# Finalize top-offline-budget-trackers-freemium:
# apply fact-checker corrections (monefy x2) + card-grounded polish.
import json

PATH = r"D:\Projects\finance-apps-directory\data-site\tops-content\top-offline-budget-trackers-freemium.json"

d = json.load(open(PATH, encoding="utf-8"))

# ---------- intro / why ----------
d["intro"] = (
    "Cashew, Vento and Bluecoins are the best freemium offline budget tracker apps of 2026 — and all three "
    "plan money with no internet connection and no bank login. Cashew takes the top spot because its free core "
    "already budgets with custom cycles, savings goals, subscriptions and debts on Android, iOS and the web; "
    "Vento because envelope budgeting runs on a local SQLite database with no ads or trackers; and Bluecoins "
    "because budgets, detailed reports and multi-currency accounts run in a free base app that imports QIF and "
    "CSV statements, with a single $15.99 one-time upgrade instead of a subscription. Twelve of the thirteen "
    "picks install as native mobile or desktop apps; the exception, TrackMyRupee, is web-only and runs as a PWA. "
    "None of the thirteen connects to a bank: transactions are typed, spoken or imported from statements, which "
    "is also what keeps these apps usable in airplane mode. Local-first here does not mean cut off — Cashew adds "
    "an optional Google Drive backup, Bluecoins backs up to Google Drive, Dropbox or OneDrive, and Vento's "
    "optional Google Drive sync is described by its developer as AES-256 end-to-end encrypted — while the "
    "budgeting itself runs without a network. Every pick passed the same three catalog filters: offline mode, a "
    "real budgeting module and multi-currency accounts. Free tiers draw different lines: Vento caps its Core "
    "tier at one budget, three accounts and 30-day analytics, 8udget stops at 100 transactions, and each Top 3 "
    "entry below spells out what payment unlocks and what stays free. If even a freemium model is more than "
    "needed, the strictly free selection lives in the "
    "[free offline finance trackers top](/top/top-free-offline-finance-trackers/)."
)

d["why"] = (
    "Freemium is the most populated pricing model in the catalogue, so this top filters by function rather than "
    "popularity: an app qualifies only when it budgets in several currencies, works with no connection and never "
    "touches a bank login. That bar removes bare expense loggers and leaves thirteen tools whose free tiers "
    "already plan money in more than one currency. The ranked order weighs how much each free tier does before "
    "payment, then platform coverage, migration options and maintenance activity; store ratings come from the "
    "catalog. Top 3 prices were confirmed in App Store listings and on developer sites in November 2026, "
    "ranked-list prices follow the catalog, and each developer's site is linked under Sources."
)

# ---------- top3 ----------
top3 = {
    "cashew": {
        "whyHere": (
            "Cashew takes the top spot on free-tier completeness: budgets with custom cycles, savings goals, "
            "subscriptions, debts and credit tracking all run without payment, the source is public under "
            "GPL-3.0, and a single install covers Android, iOS and the web. Cashew Pro is listed at $11.99 a "
            "year, $1.49 month-to-month, or a one-time $19.99 lifetime unlock."
        ),
        "strengths": [
            "Budget periods match real cash flow — weekly, monthly, yearly or a custom span — while goals, "
            "subscriptions, borrowed and lent money are tracked beside everyday spending.",
            "Several currencies with conversion and full offline use; records stay on the device with optional "
            "Google Drive backup, and CSV or Google Sheets import migrates existing history.",
            "GPL-3.0 open source with a release in 2026: Google Play shows a 4.89 rating across 28K+ reviews, "
            "and the US App Store 4.9 across 540+ ratings.",
        ],
        "lacked": (
            "Bank sync is absent by design — every transaction is typed in or imported via CSV or Google "
            "Sheets, so building a spending history takes longer than in connected apps."
        ),
    },
    "vento": {
        "whyHere": (
            "Vento is the local-first pick of the top three: every record lives in an on-device SQLite database, "
            "and the app ships without ads, trackers or bank links. Envelope budgeting, savings goals, "
            "subscription tracking and burn-rate analytics are already in the free Core tier; Premium lifts the "
            "limits for $29.99 a year — also $3.99 month-to-month or a $79.99 lifetime unlock."
        ),
        "strengths": [
            "Envelope budgeting comes with savings goals, subscription tracking and analytics that include "
            "heatmaps, trends and burn rate; twelve currencies are covered.",
            "Data sits in a local SQLite database with no bank links; optional Google Drive sync is described by "
            "the developer as AES-256 end-to-end encrypted, with keys never leaving the device.",
            "Native builds ship for iOS, iPadOS and Android; the newest Google Play release is dated September "
            "2026.",
        ],
        "lacked": (
            "The free Core tier enforces hard caps — one budget, three accounts, three goals and analytics "
            "limited to 30 days — and the AES-256 encryption claim comes from the developer and has not been "
            "independently audited."
        ),
    },
    "bluecoins": {
        "whyHere": (
            "Bluecoins runs budgets per category or group on cycles from daily to annual, with detailed reports "
            "and charts and accounts held in different currencies — all maintained offline with no bank logins. "
            "The base app is free with ads, and the upgrade is a one-time payment rather than a subscription: "
            "Bluecoins+ lists at $15.99 on the App Store."
        ),
        "strengths": [
            "QIF and CSV statement import covers the formats exported by legacy desktop managers such as "
            "Quicken, so migration needs no manual retyping.",
            "Category and group budgets run on cycles from daily through annual, backed by reports and charts "
            "and accounts held in different currencies.",
            "Backups go to Google Drive, Dropbox or OneDrive; Android is the native home and an iOS version has "
            "been available since December 2022.",
        ],
        "lacked": (
            "Ads appear in the free version, and the app stays mobile-only: there is no desktop or web build "
            "alongside the Android and iOS apps."
        ),
    },
}

# ---------- apps ----------
apps = {
    "outlayr": {
        "whyHere": (
            "Outlayr is open source (GPL-3.0): a purchase is logged with one sentence, by voice or by scanning a "
            "receipt, while subscriptions and paychecks are entered automatically on their scheduled day — all "
            "offline, with sync and an account optional."
        ),
        "strengths": [
            "Free plan runs without ads; Pro costs $7.99/month, $49.99/year or a one-time $129.99 lifetime unlock",
            "Receipt scanning plus budgets, goals, subscription and bill tracking with reports",
            "CSV import and multi-currency support; open source under GPL-3.0",
        ],
        "lacked": (
            "The catalog shows a single App Store rating so far, and there is no web or desktop version — "
            "Android and iOS only."
        ),
    },
    "8udget": {
        "whyHere": (
            "8udget runs on iOS, Android, macOS and the web as an offline-first tracker with no required account "
            "and no bank sign-in; the free tier covers up to 100 transactions."
        ),
        "strengths": [
            "Free tier covers 100 transactions without synchronization or AI; subscription is $5.99/month or "
            "$59.99/year",
            "The subscription unlocks AI receipt scanning, bank statement imports, cloud sync and 50 AI "
            "requests/month",
            "Investment tracking via Yahoo Finance and net worth alongside budgets and goals",
        ],
        "lacked": (
            "The free tier stops at 100 transactions with no synchronization and no statement imports — both "
            "arrive with the subscription — and the catalog declares no other import formats."
        ),
    },
    "money-flow": {
        "whyHere": (
            "Money Flow covers the Apple ecosystem across iPhone, iPad and Mac: a minimalist tracker with fast "
            "transaction entry, flexible budgets and 170+ currencies with a built-in converter."
        ),
        "strengths": [
            "Free core with scheduled payments, bill reminders and reports; 4.7 stars across 7,700 App Store "
            "ratings",
            "170+ currencies with a built-in converter; syncs across iPhone, iPad and Mac",
            "PRO features are sold as one-time or subscription purchases priced from $1.99 to $49.99 in the US "
            "App Store",
        ],
        "lacked": "Runs on Apple devices only — no Android or web version.",
    },
    # --- fact-checker corrections applied here (monefy) ---
    "monefy": {
        "whyHere": (
            "Monefy is built for fast entry: a purchase is logged in seconds, data stays on the device, and "
            "syncing runs only through the user's own Google Drive or Dropbox accounts — there is no local "
            "Wi-Fi sync and no bank connection."
        ),
        "strengths": [
            "Free core with no mandatory sign-up and no bank connections; works offline",
            "Multi-currency support with budgeting; Android and iOS apps",
            "Sync goes through the user's own Google Drive or Dropbox account; Monefy has no local Wi-Fi "
            "transfer",
        ],
        "lacked": (
            "The paid tier is an auto-renewing subscription rather than a one-time purchase — Monefy Premium is "
            "listed at $59.99 on the US App Store with the billing period not stated — and the catalog lists no "
            "reports or charts feature."
        ),
    },
    "cashjot": {
        "whyHere": (
            "CashJot is an iPhone-only quick-entry tracker: a purchase is logged in two seconds with "
            "autocomplete, and home-screen widgets show today's spending."
        ),
        "strengths": [
            "Basic entry is free forever with no accounts or bank logins; everything works offline",
            "CashJot Plus costs $2.99/month, $14.99/year or a $29.99 lifetime unlock",
            "A Shortcuts automation captures Apple Pay taps; subscription and bill tracking included",
        ],
        "lacked": (
            "Runs on iOS only, and storage is local-only — the catalog declares no sync or backup options."
        ),
    },
    "1money": {
        "whyHere": (
            "1Money is an Android-only expense tracker with multiple accounts, budgets and savings goals in a "
            "simple interface; trackers count more than 5 million installs."
        ),
        "strengths": [
            "Multi-currency accounts with budgets, goals and reports",
            "Works offline with no bank sync",
            "The free version covers everyday expense tracking",
        ],
        "lacked": (
            "The free version shows ads, Premium prices are not publicly published (sold via in-app purchases), "
            "and there is no iOS version."
        ),
    },
    "andromoney": {
        "whyHere": (
            "AndroMoney is an Android tracker with an iOS version and a web app: accounts, budgets, custom "
            "fields, currency rates and detailed reports."
        ),
        "strengths": [
            "Free with ads; the one-time Pro purchase (~$3.99 on Android, $1.99 on iOS) removes ads and adds "
            "synchronization",
            "Cloud sync via Dropbox/Google Drive in the paid version, plus a web app",
            "Budgets, custom fields and detailed reports with multi-currency support",
        ],
        "lacked": "The free version shows ads, and the catalog lists a small rating base (130 ratings).",
    },
    "etrackly": {
        "whyHere": (
            "eTrackly is a private wallet-style tracker for iOS and Android: all data is stored locally on the "
            "device, with no account or bank linking required."
        ),
        "strengths": [
            "Fully offline with local storage and no account or bank linking",
            "Wallets, budgets with limits, savings goals and multi-currency support",
            "Pro from $1.99/month or $19.99/year; Premium $3.99/month or $39.99/year",
        ],
        "lacked": "The catalog declares no import formats and lists no store ratings yet.",
    },
    "alzex-finance": {
        "whyHere": (
            "Alzex Finance is the only pick here with a Windows version: accounts, categories with unlimited "
            "nesting, budgets, debts and loans across Windows, macOS, iOS and Android with cloud sync."
        ),
        "strengths": [
            "Free Home edition with budgeting, debt tracking and multi-currency support including crypto",
            "Cloud subscription from $4/month (Home $6/month, Pro $9–12/month) or a $29.95 one-time desktop Pro "
            "license",
            "Runs on Windows, macOS, iOS and Android with sync between them",
        ],
        "lacked": (
            "The catalog declares no import formats, and pricing is split across three editions: free Home, a "
            "cloud subscription and a one-time desktop Pro license."
        ),
    },
    "trackmyrupee": {
        "whyHere": (
            "TrackMyRupee is the only web-only entry here: net worth across 30+ account types entered entirely "
            "by hand, built for Indian salaried employees, and it installs as a PWA rather than a native app."
        ),
        "strengths": [
            "Free tier (90 expenses/month) with open code (AGPL-3.0); Plus ₹499/year or Pro ₹999/year",
            "Net worth across 30+ account types: mutual funds, stocks, FDs, PPF, NPS, gold, real estate",
            "No SMS reading and no bank logins; budgets, multi-currency support and CSV export",
        ],
        "lacked": (
            "Web-only — it installs as a PWA with no native mobile apps — and all 30+ account types are filled "
            "in by hand, with the free tier capped at 90 expenses a month."
        ),
    },
}

for item in d["top3"]:
    item.update(top3[item["slug"]])
for item in d["apps"]:
    item.update(apps[item["slug"]])

# ---------- faq ----------
d["faq"] = [
    {
        "q": "Can I track expenses without connecting my bank?",
        "a": (
            "Yes — none of the three podium apps touches a bank. Bluecoins is maintained entirely offline with "
            "no bank logins, Cashew drops bank sync by design, and Vento keeps every record in an on-device "
            "SQLite database with no bank links. Statements still get in without any connection: Bluecoins "
            "imports QIF and CSV files, and Cashew pulls existing history from CSV or Google Sheets, so nothing "
            "has to be retyped from scratch."
        ),
    },
    {
        "q": "Which of these budgeting apps can I use without paying?",
        "a": (
            "All three podium apps run on a real free tier, not a demo. Cashew's free core already covers "
            "budgets with custom cycles, savings goals, subscriptions and debts. Vento's free Core tier includes "
            "envelope budgeting, savings goals, subscription tracking and burn-rate analytics, capped at one "
            "budget, three accounts, three goals and 30-day analytics. Bluecoins is free with ads and keeps "
            "budgets, reports and multi-currency accounts open; its upgrade is one $15.99 payment rather than a "
            "subscription."
        ),
    },
    {
        "q": "Is a local-first app the same as an offline app?",
        "a": (
            "For this list the core is the same: Vento keeps every record in an on-device SQLite database and no "
            "feature requires a network. Local-first does not lock out online services, though — they stay "
            "optional. Cashew offers an optional Google Drive backup, Bluecoins backs up to Google Drive, "
            "Dropbox or OneDrive, and Vento's optional Google Drive sync is described by its developer as "
            "AES-256 end-to-end encrypted. The budgeting itself still runs with no connection."
        ),
    },
    {
        "q": "What is the easiest way to track expenses?",
        "a": (
            "The easiest way is to log each purchase the moment it happens in a tracker built for fast entry: "
            "Monefy logs a purchase in seconds, Outlayr takes a single sentence — typed, spoken or scanned from "
            "a receipt — and CashJot logs one in about two seconds with autocomplete. All three save the entry "
            "offline on the spot, so no connection ever stands between a purchase and the ledger."
        ),
    },
    {
        "q": "What's the best offline budget app right now?",
        "a": (
            "Cashew — it takes the top spot on free-tier completeness. Budgets with custom cycles, savings "
            "goals, subscriptions, debts and credit tracking all run without payment, the source is public under "
            "GPL-3.0, and one install covers Android, iOS and the web. Vento follows as the local-first pick, "
            "with envelope budgeting on a local SQLite database and no ads or trackers, and Bluecoins ranks "
            "third with budgets, detailed reports and a one-time $15.99 upgrade instead of a subscription."
        ),
    },
]

# ---------- metadata: bump lastUpdated, keep datePublished (convention of sibling tops) ----------
d["lastUpdated"] = "2026-11-13"

with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
    f.write("\n")

print("written", PATH)
