// Переписывает тексты 5 именованных пар (замечания панели R2/R3/R4):
//  - dext-vs-expensify: разбить 88-словное предложение, цены — только в keyDifferences,
//    строка про open-source — один раз (была в лиде и буллете дословно);
//  - ramp-vs-shoeboxed: тот же класс — цены и 5% из лида убрать (дублировали keyDiffs и FAQ);
//  - sap-concur-vs-shoeboxed: enterprise-vs-freelancer — вердикт в форме «кто должен убежать»,
//    $8.3B и прайс-цифры — один раз в keyDifferences;
//  - gnucash-vs-manager, frappe-books-vs-manager: $59 в одном месте (keyDifferences),
//    у frappe-verdict — форма «что теряешь/приобретаешь при переезде».
// FAQ-ответы 3 засеянных наборов чистятся от повторных цифр (факт — один раз).
import fs from "node:fs";

const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");

const edits = {
  "top-expense-report-scanners": {
    file: "data-site/compare-texts/top-expense-report-scanners.json",
    "dext|expensify": {
      why:
        "Dext serves accounting practices digitizing client documents; Expensify serves teams that want scanning, approvals and corporate cards in one platform. The buyer defines the split: Dext meters documents, Expensify prices per member. One product sells document volume to firms turning client receipts into clean bookkeeping data; the other opens on a free individual plan and scales with headcount. Which meter matches your workload decides the choice: client documents per month, or employees per month.",
      description:
        "Dext vs Expensify: a document pipeline for accounting firms against freemium Expensify with free SmartScan, approvals and cards. Compare the two meters.",
      faqFix: {
        0: "No — every listed Dext plan is paid: business plans open near a five-user, 250-document team price, and accounting practices are quoted per client each month against a 10-client floor. Expensify does open free: its Submit plan costs individuals nothing and includes unlimited SmartScan. Exact figures are in the price split above.",
      },
    },
    "ramp|shoeboxed": {
      why:
        "Ramp is the fit for companies controlling spending at the card level; Shoeboxed for freelancers whose paper receipts should become IRS-ready reports. The split is plastic against paper: Ramp supplies unlimited virtual and physical cards, travel and bill pay on a platform that earns from interchange instead of subscriptions, while Shoeboxed takes the paper itself — receipts go out in a prepaid envelope and come back scanned, categorized and ready for filing. One side never touches your paper; the other never issues you a card.",
      description:
        "Ramp vs Shoeboxed: corporate cards, travel and bill pay on a free spend platform, or mailed paper receipts turned into IRS-ready reports on flat plans.",
      faqFix: {
        0: "The base package is: Ramp's cards and platform cost nothing because the company earns on card interchange fees. The paid piece is Ramp Plus, priced per user per month on top of a platform fee. Shoeboxed has no free tier — it sells four flat monthly plans, with annual options cheaper.",
      },
    },
    "sap-concur|shoeboxed": {
      why:
        "SAP Concur runs corporate travel, requests and invoices for large organizations; Shoeboxed turns mailed paper receipts into IRS-ready reports for freelancers. These two are built for different rooms: one is an enterprise T&E system that sits deep inside SAP ERP-class landscapes and bills per expense report, the other a flat-priced service that puts human scanners on your mailed paper. If the buying center is a travel manager with an SAP landscape, the comparison ends early — Shoeboxed cannot hold that role; if it is a solo filer with a shoebox of receipts, SAP Concur is oversized for the job.",
      verdict:
        "Walk away from SAP Concur unless corporate travel, requests and invoices must live inside SAP ERP/S/4HANA with per-report billing and an enterprise buyer behind them — a freelancer entering a Concur sales cycle pays enterprise overhead for receipt capture. Walk away from Shoeboxed if you need travel booking, spend requests or ERP depth: it scans paper and files reports, nothing more.",
      description:
        "SAP Concur vs Shoeboxed: enterprise travel and invoice management with SAP ERP integration billed per report, or human-scanned IRS-ready reports on flat plans.",
      faqFix: {
        0: "SAP Concur bills per expense report: a Base and a Plus tier priced per report, with the Premium tier quoted case by case through sales — final numbers depend on configuration and integrations. Shoeboxed is simpler: four flat monthly plans, with annual options cheaper. Exact figures are in the price split above.",
      },
    },
  },
  "top-offline-business-accounting": {
    file: "data-site/compare-texts/top-offline-business-accounting.json",
    "frappe-books|manager": {
      why:
        "For lean invoice-driven books pick Frappe Books; move to Manager once payroll, expenses or a hosted cloud edition become part of the job. Frappe Books is fully open source with no paid plans at all, while Manager is freemium: a free desktop edition, a free self-hosted server published as source-available code under FSL-1.1-Apache-2.0, and one flat-rate cloud plan covering unlimited users. Scope is the other divider — Manager builds in payroll plus expense and income tracking and a web app, whereas Frappe Books concentrates on invoicing, quotations, payments, inventory and P&L and balance-sheet reports on a local database, and stays desktop-only.",
      verdict:
        "Switching from Frappe Books to Manager buys payroll, expense tracking and hosted multi-user access — and costs the GPL open-source license, since Manager's server code is only source-available. Staying with Frappe Books keeps a genuinely open-source, offline-first invoicing ledger and gives up payroll and the web surface.",
      description:
        "Frappe Books vs Manager: both free to start, one pure invoicing, the other with payroll, expenses and a flat-rate cloud. Scope is what separates them.",
    },
  },
  "compare-legacy-texts-4": {
    file: "data-site/compare-legacy-texts-4.json",
    "gnucash|manager": {
      why:
        "Since 1998 GnuCash has shipped as free GPL software, and Manager's desktop edition is free too — with no time, usage or ad limits — so the real split is scope and deployment. GnuCash covers personal finance plus small-business accounting with investment tracking, bank reconciliation and budgets, fully offline on Windows, macOS, Linux and Android. Manager answers with payroll, multi-currency, dozens of interface languages and three shapes: a free desktop app, a free self-hosted Server edition whose source carries the FSL-1.1-Apache-2.0 license, and a flat-rate cloud plan for unlimited users and businesses.",
      verdict:
        "GnuCash suits a single user who wants investments and statement reconciliation offline at zero cost; Manager fits a small company that needs payroll, several users and an optional hosted cloud.",
      description:
        "GnuCash vs Manager: GPL offline accounting with investment tracking against a free desktop app with payroll and a flat-rate cloud. Compare scope and licenses.",
    },
  },
};

const keyOf = (a, b) => [a, b].sort().join("|");
let changed = 0;
for (const [top, spec] of Object.entries(edits)) {
  const file = spec.file;
  const pkg = JSON.parse(fs.readFileSync(root + file, "utf8"));
  const indentMatch = fs.readFileSync(root + file, "utf8").match(/\n( +)"texts"/);
  const indent = indentMatch ? indentMatch[1].length - 1 : 1;
  let touched = 0;
  for (const t of pkg.texts) {
    const k = keyOf(t.a, t.b);
    const e = spec[k];
    if (!e) continue;
    if (e.why !== undefined) t.why = e.why;
    if (e.verdict !== undefined) t.verdict = e.verdict;
    if (e.description !== undefined) t.description = e.description;
    if (e.faqFix && Array.isArray(t.faq)) {
      for (const [idx, val] of Object.entries(e.faqFix)) t.faq[Number(idx)].a = val;
    }
    touched++;
  }
  fs.writeFileSync(root + file, JSON.stringify(pkg, null, indent), "utf8");
  console.log(file, "indent:", indent, "texts touched:", touched);
  changed += touched;
}
console.log("total texts rewritten:", changed);
