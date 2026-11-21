// R9: top-free-offline-finance-trackers — onbalance уходит с подиума (№2 top3)
// в блок «Editorial picks» без номера: onbalance остаётся в order (вне топа-3),
// подиум = [bluecoins, monefy, fingrom], fingrom получает карточку top3.
// Переписаны description/intro/why и FAQ (было 3 из 5 ответов про onbalance).
import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const file = root + "data-site/tops-content/top-free-offline-finance-trackers.json";
const pkg = JSON.parse(fs.readFileSync(file, "utf8"));

pkg.description =
  "Bluecoins, Monefy and Fingrom lead this ranking of free offline finance trackers: manual entry, multi-currency accounts and no bank login — on phones and desktop.";

pkg.intro =
  "Bluecoins, Monefy and Fingrom are the best free offline finance trackers: all three record every transaction by hand, all three work with no internet connection, and none of them ever asks for a bank login. The ranked list below collects nine catalog apps that pass the formal filter — free personal-finance apps that work offline, take manual entries, handle several currencies and track spending. Open-source desktop suites such as HomeBank, Money Manager Ex and KMyMoney have kept ledgers on local files for decades; Flow brings the same approach to Android, iOS and beyond; FlowGraph, Tally, Skrooge and hledger round out the list for iPhone, minimalist Android, Linux desktops and plain-text users respectively. Each podium card below states exactly how its pick stays free — where ads, one-time upgrades or subscriptions appear, they are named with prices. A free mobile ledger catalogued under business accounting joins the page as an editorial pick without a rank. If a free tier plus a one-time upgrade sounds more realistic than strictly free, the [offline budget trackers top](/top/top-offline-budget-trackers-freemium/) compares the freemium field in the same offline, manual-entry vein.";

pkg.order = [
  "bluecoins", "monefy", "fingrom", "money-manager-ex", "homebank-2", "flow",
  "kmymoney", "flowgraph", "tally", "skrooge", "hledger", "onbalance",
];

// top3: [bluecoins (без изменений), monefy (без изменений), fingrom (новая карточка)]
const bluecoins = pkg.top3.find((t) => t.slug === "bluecoins");
const monefy = pkg.top3.find((t) => t.slug === "monefy");
pkg.top3 = [
  bluecoins,
  monefy,
  {
    slug: "fingrom",
    whyHere:
      "Fingrom takes the third spot as the broadest free option: budgets, goals, bill reminders, reports and cash-flow projection sit on top of everyday expense and income tracking, with no ads and no paid tier at all. CSV, QIF and OFX import covers migration from Quicken-style desktop programs, and a web build runs next to the installed clients.",
    strengths: [
      "Free and open source with no ads and no upgrade tier — the whole feature set ships free",
      "Six surfaces from one codebase: Windows, macOS, Linux, web, Android and iOS",
      "CSV, QIF and OFX import eases the move from Quicken-style desktop programs",
    ],
    lacked:
      "The CC BY-NC-ND 4.0 license restricts commercial reuse and forks, and there is no public store rating in the catalog yet.",
  },
];

// apps: убрать fingrom (переведён в top3), добавить карточку onbalance (editorial pick)
pkg.apps = pkg.apps.filter((a) => a.slug !== "fingrom");
pkg.apps.push({
  slug: "onbalance",
  whyHere:
    "onbalance joins the page as an editorial pick: the catalog files it under business accounting, so it stays off the ranked list, yet as a personal money tracker it satisfies every requirement of this top — manual entry, offline mode, multi-currency records and expense tracking, completely free.",
  strengths: [
    "Free outright on both stores: no price, no ad label, no in-app purchases — the store listings themselves are the proof",
    "Offline-first with on-device encryption; even device-to-device sync is end-to-end encrypted, so the developer cannot read the data",
    "Cash-flow projection flags future gaps; several ventures, partner sharing via invite links and currencies from fiat to crypto are in the free app",
  ],
  lacked:
    "Aimed at solopreneurs and micro-businesses more than at pure personal finance, with no web version and no full desktop build (the iOS app does install on Apple-silicon Macs); public ratings have not accumulated yet.",
});

pkg.why = pkg.why.replace(
  "onbalance is filed under business accounting in the catalog, which keeps it off the ranked list, but it earns the podium on merit — its whole design is manual, offline, multi-currency tracking.",
  "onbalance is filed under business accounting in the catalog, so it stays off the ranked list and appears only as an editorial pick without a rank — its whole design is manual, offline, multi-currency tracking.",
);

pkg.faq = [
  {
    q: "Which Top 3 app is completely free rather than freemium?",
    a: "Fingrom: free, open source and ad-free, with no upgrade tier at all. Bluecoins is free with ads and sells Bluecoins+ as a single one-time upgrade (details in its card). Monefy's core is free, but Monefy Premium is an auto-renewing subscription rather than a one-time unlock. The only app on the page free with no upgrades whatsoever, onbalance, sits outside the Top 3 as an editorial pick.",
  },
  {
    q: "Can I record spending with no internet connection at all?",
    a: "Yes. Offline mode is a selection criterion here, not a bonus. Bluecoins keeps its ledger in a local database and works without a network; Monefy stores data on the phone and syncs only when asked; Fingrom runs offline from local storage. HomeBank, Money Manager Ex, KMyMoney, Skrooge and hledger are desktop programs on local files, and Tally is an offline-only Android tracker. Cloud backups, where they exist, are optional and use your own accounts.",
  },
  {
    q: "Will I have to connect a bank account?",
    a: "No. Bluecoins' official FAQ says the app never signs into a bank account, Monefy needs no banking APIs, and the desktop suites keep everything on local files. Most ranked apps have no bank integration either; KMyMoney is the lone exception that can download statements directly, and manual entry works with that feature untouched. Whatever a bank-synced service fetches automatically, you enter here by hand or import from a QIF, OFX or CSV file.",
  },
  {
    q: "Why don't all Top 3 picks match the formal criteria of the ranked list?",
    a: "The numbered list follows the catalog's formal filter: free personal-finance apps with offline mode, manual transactions, multi-currency and expense tracking. The Top 3 is the editorial podium above it: Bluecoins and Monefy are freemium, so they sit outside the strict free-only filter — their free tiers already do what this top tests, manual expense tracking offline in several currencies. The free mobile ledger onbalance is catalogued under business accounting, so it appears as an editorial pick without a rank rather than in the podium.",
  },
  {
    q: "How do I move years of history from Quicken or MS Money?",
    a: "Through statement files rather than a live connection. Bluecoins imports QIF and CSV, exactly the two formats its current official guide and Google Play listing document. In the ranked list, HomeBank reads OFX, QIF and CSV, Money Manager Ex QIF and CSV, KMyMoney QIF, OFX and CSV, Fingrom CSV, QIF and OFX, and hledger CSV. Export from your old program in a format the new app accepts, import, then reconcile the opening balances before trusting the reports.",
  },
];

fs.writeFileSync(file, JSON.stringify(pkg, null, 1), "utf8");
console.log("top-free-offline-finance-trackers updated: order", pkg.order.length,
  "top3:", pkg.top3.map((t) => t.slug).join(","),
  "apps:", pkg.apps.map((a) => a.slug).join(","));
console.log("description len:", pkg.description.length, "intro len:", pkg.intro.length);
