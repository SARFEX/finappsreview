// Финальная зачистка оставшихся 2-страничных 12-грамм (перифраз одной из сторон).
import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const keyOf = (a, b) => [a, b].sort().join("|");

const edits = [
  {
    file: "data-site/compare-legacy-texts-7.json",
    pair: "ynab|coinkeeper-2",
    from: "while Platinum Plus is ₽599 monthly or ₽14,990 outright (Russian site prices; store options differ).",
    to: "while Platinum Plus is ₽599 monthly or ₽14,990 outright. Those figures are the Russian site's; store options differ.",
  },
  {
    file: "data-site/compare-texts/top-open-core-business-accounting.json",
    pair: "akaunting|turbocash",
    from: "Akaunting — it is web software self-hosted or used as a cloud service from $12/month.",
    to: "Akaunting — web software you either self-host or take as a cloud service starting at $12 monthly.",
  },
  {
    file: "data-site/compare-legacy-texts-6.json",
    pair: "coinmarketcap|coinstats",
    from: "CoinStats Premium runs about $260/year — with promotions down to about $30/year or $1.66/month billed annually.",
    to: "CoinStats Premium lists around $260 yearly, though promotions drop it to about $30 a year — roughly $1.66 monthly on annual billing.",
  },
  {
    file: "data-site/compare-legacy-texts-6.json",
    pair: "plus500|saxo",
    from: "Saxo's apps are free with tariff-based commissions and a custody fee of 0.15%, 0.12% or 0.09% per year by tier.",
    to: "Saxo's apps are free; commissions follow the tariff, and a custody fee applies — 0.15%, 0.12% or 0.09% per year depending on tier.",
  },
];

let ok = 0;
const problems = [];
for (const e of edits) {
  const pkg = JSON.parse(fs.readFileSync(root + e.file, "utf8"));
  const t = (pkg.texts || []).find((x) => keyOf(x.a, x.b) === keyOf(...e.pair.split("|")));
  if (!t) { problems.push(e.file + " " + e.pair + ": pair not found"); continue; }
  const item = (t.faq || []).find((x) => x.a.includes(e.to));
  if (item) { ok++; continue; }
  const src = (t.faq || []).find((x) => x.a.includes(e.from));
  if (!src) { problems.push(e.file + " " + e.pair + ": fragment not found: " + e.from.slice(0, 60)); continue; }
  src.a = src.a.replace(e.from, e.to);
  ok++;
  const raw = fs.readFileSync(root + e.file, "utf8");
  const m = raw.match(/\n( +)"texts"/);
  fs.writeFileSync(root + e.file, JSON.stringify(pkg, null, m ? m[1].length - 1 : 1), "utf8");
}
console.log("rephrased:", ok, "of", edits.length);
for (const p of problems) console.error("PROBLEM: " + p);
if (problems.length) process.exitCode = 1;
