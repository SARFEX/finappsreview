// Правит 4 вопроса короче 15 символов (валидатор faq) в самих пакетах.
import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const keyOf = (a, b) => [a, b].sort().join("|");

const fixes = [
  { file: "data-site/compare-legacy-texts-3.json", pair: "hledger|gnucash", q: "Are both free?", to: "Are both apps free to use?" },
  { file: "data-site/compare-legacy-texts-6.json", pair: "coinstats|coinmarketcap", q: "Which is free?", to: "Which one is free to use?" },
  { file: "data-site/compare-texts/top-corporate-spend-management.json", pair: "bakuraku|onbalance", q: "Which is free?", to: "Which one is completely free?" },
  { file: "data-site/compare-texts/top-free-budgeting-with-goals.json", pair: "banzai|futuresmart", q: "Are both free?", to: "Are both platforms free to use?" },
];
for (const f of fixes) {
  const pkg = JSON.parse(fs.readFileSync(root + f.file, "utf8"));
  const t = pkg.texts.find((x) => keyOf(x.a, x.b) === keyOf(...f.pair.split("|")));
  if (!t) { console.error("NOT FOUND:", f.file, f.pair); process.exitCode = 1; continue; }
  const item = t.faq.find((x) => x.q === f.q);
  if (!item) { console.error("QUESTION NOT FOUND:", f.file, f.pair, f.q); process.exitCode = 1; continue; }
  item.q = f.to;
  const raw = fs.readFileSync(root + f.file, "utf8");
  const m = raw.match(/\n( +)"texts"/);
  fs.writeFileSync(root + f.file, JSON.stringify(pkg, null, m ? m[1].length - 1 : 1), "utf8");
  console.log("fixed:", f.pair, "→", f.to);
}

// Патч expense-report-scanners: ключ expensify|ramp не существует (это legacy-пара,
// покрыта в legacy-7); реальная пара группы — ramp|sap-concur. Правим патч-файл.
const pf = root + "_tmp-round2faq/patch-top-expense-report-scanners.json";
const patch = JSON.parse(fs.readFileSync(pf, "utf8"));
if (patch["expensify|ramp"]) {
  patch["ramp|sap-concur"] = patch["expensify|ramp"];
  delete patch["expensify|ramp"];
  fs.writeFileSync(pf, JSON.stringify(patch, null, 1), "utf8");
  console.log("patch key moved: expensify|ramp → ramp|sap-concur");
}
