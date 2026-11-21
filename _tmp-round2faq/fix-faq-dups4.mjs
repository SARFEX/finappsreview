// Последние два перифраза (точные формулировки из пакетов).
import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const keyOf = (a, b) => [a, b].sort().join("|");

const edits = [
  {
    file: "data-site/compare-legacy-texts-6.json",
    pair: "coinmarketcap|coinstats",
    from: "CoinStats has a free tier too, but Premium runs about $260/year with promotions down to about $30/year.",
    to: "CoinStats keeps a free tier too; its Premium lists near $260 yearly, with promotions seen at about $30 a year.",
  },
  {
    file: "data-site/compare-texts/top-corporate-spend-management.json",
    pair: "onbalance|sap-concur",
    from: "onbalance has no costs at all — its listings show a zero price with no ads and no in-app purchases.",
    to: "onbalance has no costs at all — zero price, no ad label and no in-app purchase on both store pages.",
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
  if (!src) { problems.push(e.file + " " + e.pair + ": fragment not found"); continue; }
  src.a = src.a.replace(e.from, e.to);
  ok++;
  const raw = fs.readFileSync(root + e.file, "utf8");
  const m = raw.match(/\n( +)"texts"/);
  fs.writeFileSync(root + e.file, JSON.stringify(pkg, null, m ? m[1].length - 1 : 1), "utf8");
}
console.log("rephrased:", ok, "of", edits.length);
for (const p of problems) console.error("PROBLEM: " + p);
if (problems.length) process.exitCode = 1;
