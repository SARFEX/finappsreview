// Правит короткие вопросы в самих патч-файлах (merge перекрывает точечные правки пакетов).
import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const keyOf = (a, b) => [a, b].sort().join("|");

const fixes = [
  { patch: "patch-compare-legacy-texts-3.json", pair: "hledger|gnucash", from: "Are both free?", to: "Are both apps free to use?" },
  { patch: "patch-compare-legacy-texts-6.json", pair: "coinstats|coinmarketcap", from: "Which is free?", to: "Which one is free to use?" },
  { patch: "patch-top-corporate-spend-management.json", pair: "bakuraku|onbalance", from: "Which is free?", to: "Which one is completely free?" },
  { patch: "patch-top-free-budgeting-with-goals.json", pair: "banzai|futuresmart", from: "Are both free?", to: "Are both platforms free to use?" },
];
for (const f of fixes) {
  const p = JSON.parse(fs.readFileSync(root + "_tmp-round2faq/" + f.patch, "utf8"));
  const faq = p[f.pair];
  if (!faq) { console.error("PATCH KEY MISSING:", f.patch, f.pair); process.exitCode = 1; continue; }
  const item = faq.find((x) => x.q === f.from);
  if (item) { item.q = f.to; console.log("patch fixed:", f.pair, "→", f.to); }
  else {
    const already = faq.find((x) => x.q === f.to);
    console.log(already ? "patch already fixed:" + f.pair : "PATCH QUESTION NOT FOUND:" + f.pair + " " + f.from);
  }
  fs.writeFileSync(root + "_tmp-round2faq/" + f.patch, JSON.stringify(p, null, 1), "utf8");
}
