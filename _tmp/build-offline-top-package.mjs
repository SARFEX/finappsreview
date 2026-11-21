import fs from "node:fs";

const pkg = {
  slug: "top-offline-budget-trackers-freemium",
  title: "Best Mobile Offline Budget Trackers: Freemium, Multi-Currency",
  description: "The best freemium budget tracker apps that work fully offline: budgeting, multi-currency accounts and manual entry — no bank login required.",
  intro: "Every app in this rating keeps your budget on the device itself. All picks are freemium personal-finance apps from the FinCatalogue database chosen for three things at once: offline mode, budgeting and multi-currency support — with the top picks re-verified against official app-store listings and developer sites in November 2026. They suit anyone who logs spending by hand, juggles several currencies or simply does not want bank credentials inside a budget tracker; free tiers differ, and each entry notes what the paid plan actually unlocks.",
  order: [
    "cashew", "vento", "bluecoins", "outlayr", "8udget", "money-flow",
    "monefy", "cashjot", "1money", "andromoney", "etrackly", "alzex-finance", "trackmyrupee",
  ],
  top3: [
    {
      slug: "cashew",
      whyHere: "Cashew takes the top spot because its free core is the most complete here: budgets with custom cycles, savings goals, subscriptions and debts are all included without payment, the code is open (GPL-3.0), and it runs on Android, iOS and the web. Pricing is verified against the official stores: Cashew Pro costs $1.49/month, $11.99/year or a $19.99 lifetime unlock.",
      strengths: [
        "Budget cycles match your cash flow — week, month, year or a custom period — while goals, subscriptions, debts (borrowed) and credit (lent) are tracked alongside everyday spending.",
        "Multi-currency support with conversion and full offline use; data is stored locally with optional Google Drive backup, and CSV or Google Sheets import helps you migrate existing records.",
        "Open-source (GPL-3.0) and actively maintained: Google Play shows 500K+ installs and 28K+ reviews, and the US App Store lists a 4.9 rating (542 ratings).",
      ],
      lacked: "There is no bank sync by design — every transaction is entered by hand or brought over via CSV, which takes some time on first setup.",
    },
    {
      slug: "vento",
      whyHere: "Vento is the most radically offline app in the top three: all data lives in an SQLite database on the device, every feature works without a network connection, and there are no ads or trackers. Envelope budgeting, savings goals, subscription tracking and burn-rate analytics come in the free Core tier; Premium is $3.99/month, $29.99/year or a $79.99 lifetime unlock.",
      strengths: [
        "Envelope budgeting with savings goals and subscription tracking, plus heatmaps, trends and burn rate in analytics; twelve currencies are supported.",
        "Local SQLite storage with no bank links; optional Google Drive sync is offered with developer-stated AES-256 end-to-end encryption, and the keys never leave your device.",
        "Native iOS, iPadOS and Android apps that are actively updated — the latest Google Play release landed in September 2026.",
      ],
      lacked: "The free Core tier is tight — one budget, three accounts, three goals and 30-day analytics — and the end-to-end encryption claim has not been independently audited.",
    },
    {
      slug: "bluecoins",
      whyHere: "Bluecoins is the ledger powerhouse of this list: budgets per category or group with cycles from daily to annual, detailed reports and multi-currency handling, all offline and without ever logging into your bank. The base app is free with ads, and the Premium upgrade is a one-time payment rather than a subscription.",
      strengths: [
        "Imports statements in QIF and CSV formats — a practical path when switching from Quicken or MS Money.",
        "Category and group budgets with cycles from daily to annual, backed by reports and charts and multi-currency support.",
        "Backups to Google Drive, Dropbox or OneDrive, with an Android app plus an iOS version available since December 2022.",
      ],
      lacked: "The free version shows ads, and there is no desktop or web companion — Android and iOS are the only platforms.",
    },
  ],
  faq: [
    {
      q: "Do these budget trackers really work without internet?",
      a: "Yes — offline mode was a selection criterion: every app stores its data on the device and lets you record transactions, check budgets and run reports with no connection. Bank-style syncing is not part of these apps at all.",
    },
    {
      q: "What does freemium mean here — are the apps free?",
      a: "Each app has a working free tier. Cashew's core is free with a $19.99 lifetime Pro option, Vento's Core tier is free with Premium from $3.99/month, and Bluecoins is free with ads plus a one-time Premium upgrade. Paid plans mainly add analytics, sync or higher limits.",
    },
    {
      q: "Can I track expenses in multiple currencies?",
      a: "Yes — multi-currency support was required for inclusion. Cashew converts between currencies, Vento supports twelve, Money Flow ships more than 170 with a built-in converter, and Bluecoins keeps accounts in different currencies.",
    },
    {
      q: "Do any of these apps connect to my bank?",
      a: "No — these trackers are built around manual entry: Bluecoins states it never logs into your bank, Vento keeps everything in a local SQLite database, and Cashew brings in history from CSV or Google Sheets instead of syncing accounts.",
    },
    {
      q: "Which platforms do the picks cover?",
      a: "Most apps ship on both Android and iOS. Cashew also runs as a web app, 8udget adds macOS and web, Money Flow covers iPhone, iPad and Mac, while 1Money is Android-only and CashJot is iOS-only.",
    },
  ],
  why: "Freemium trackers are the most populated niche in the catalogue; requiring budgeting and multi-currency on top of offline mode filters out bare expense loggers and leaves apps that can actually plan a budget in more than one currency.",
  criteriaFeatures: ["offlineMode", "multiCurrency", "budgeting"],
  pricingModel: "freemium",
  sources: [
    "https://www.bluecoinsapp.com/guide/import-export",
    "https://play.google.com/store/apps/details?id=com.budget.tracker_app",
    "https://apps.apple.com/us/app/cashew-expense-budget-tracker/id6463662930",
    "https://vento.money",
    "https://onbalance.app",
  ],
};

const assert = (c, m) => { if (!c) throw new Error("FAIL: " + m); };
assert(pkg.title.length >= 10 && pkg.title.length <= 70, "title len " + pkg.title.length);
assert(pkg.description.length >= 70 && pkg.description.length <= 170, "desc len " + pkg.description.length);
assert(pkg.intro.trim().length >= 120, "intro len");
assert(new Set(pkg.order).size === pkg.order.length, "order dupes");
assert(pkg.order.length >= 5 && pkg.order.length <= 25, "order size");
assert(pkg.top3.length === 3 && pkg.top3.every((t, i) => t.slug === pkg.order[i]), "top3==order[0..2]");
for (const t3 of pkg.top3) {
  assert(t3.whyHere.trim().length >= 40, "whyHere " + t3.slug);
  assert(t3.strengths.length >= 2, "strengths " + t3.slug);
  assert(t3.lacked.trim().length >= 15, "lacked " + t3.slug);
}
assert(pkg.faq.length >= 3 && pkg.faq.length <= 6, "faq size");
for (const f of pkg.faq) { assert(f.q.length >= 15, "faq q"); assert(f.a.length >= 40, "faq a"); }
assert(!pkg.order.includes("onbalance"), "onbalance excluded");

const apps = JSON.parse(fs.readFileSync("D:/Projects/finance-apps-directory/database/apps.json", "utf8").replace(/^\uFEFF/, ""));
const list = Array.isArray(apps) ? apps : (apps.apps || Object.values(apps)[0]);
const bySlug = new Map(list.map((a) => [a.slug, a]));
for (const s of pkg.order) {
  const a = bySlug.get(s);
  assert(a, "in DB: " + s);
  assert(a.status !== "discontinued", "not discontinued: " + s);
  const feats = ["offlineMode", "multiCurrency", "budgeting"];
  assert(feats.every((f) => (a.features || []).includes(f)), "criteria feats: " + s);
  assert(a.pricingModel === "freemium", "freemium: " + s);
  assert(a.category === "personal-finance", "personal-finance: " + s);
}
const ob = bySlug.get("onbalance");
assert(ob.category === "business-accounting" && ob.pricingModel === "free" && !(ob.features || []).includes("budgeting"), "onbalance exclusion basis");
const bc = bySlug.get("bluecoins");
assert(JSON.stringify(bc.importFormats) === JSON.stringify(["QIF", "CSV"]), "bluecoins importFormats corrected");
assert(!bc.descriptionShort.includes("OFX"), "bluecoins descriptionShort has no OFX");

const out = "D:/Projects/finance-apps-directory/data-site/tops-content/top-offline-budget-trackers-freemium.json";
fs.mkdirSync("D:/Projects/finance-apps-directory/data-site/tops-content", { recursive: true });
fs.writeFileSync(out, JSON.stringify(pkg, null, 2) + "\n", "utf8");
console.log("WROTE", out);
console.log("order:", pkg.order.join(", "));
console.log("title/desc/intro lens:", pkg.title.length, pkg.description.length, pkg.intro.length);
