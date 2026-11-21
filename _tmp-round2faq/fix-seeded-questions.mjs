// Засеянные раундом-1 вопросы «Is Dext free?» (13) и «Is Ramp free?» (13) короче
// валидаторных 15 — удлиняем в пакетах.
import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const keyOf = (a, b) => [a, b].sort().join("|");

const fixes = [
  { file: "data-site/compare-texts/top-expense-report-scanners.json", pair: "dext|expensify", from: "Is Dext free?", to: "Is Dext free to use?" },
  { file: "data-site/compare-texts/top-expense-report-scanners.json", pair: "ramp|shoeboxed", from: "Is Ramp free?", to: "Is Ramp free to use?" },
];
for (const f of fixes) {
  const pkg = JSON.parse(fs.readFileSync(root + f.file, "utf8"));
  const t = pkg.texts.find((x) => keyOf(x.a, x.b) === keyOf(...f.pair.split("|")));
  const item = t && t.faq && t.faq.find((x) => x.q === f.from);
  if (!item) { console.error("NOT FOUND:", f.pair, f.from); process.exitCode = 1; continue; }
  item.q = f.to;
  const raw = fs.readFileSync(root + f.file, "utf8");
  const m = raw.match(/\n( +)"texts"/);
  fs.writeFileSync(root + f.file, JSON.stringify(pkg, null, m ? m[1].length - 1 : 1), "utf8");
  console.log("fixed:", f.pair, "→", f.to);
}
