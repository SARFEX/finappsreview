import fs from "node:fs";
const dir = "D:/Projects/finance-apps-directory/data-site/tops-content/";
const edits = [
  {
    file: "top-best-budgeting-apps.json",
    from: "Monarch Money has no free plan: Core runs $14.99/month or $99.99/year after a 7-day trial",
    to: "Monarch Money has no free plan; the Core tier runs $14.99/month or $99.99/year after a 7-day trial",
  },
  {
    file: "top-best-budgeting-apps.json",
    from: "YNAB sells a taught four-rule zero-based method at $14.99/month or $109/year",
    to: "YNAB sells a taught four-rule system built on zero-based budgeting at $14.99/month or $109/year",
  },
  {
    file: "top-best-multiuser-finance-apps.json",
    from: "all learning the four-rule zero-based method at $14.99/month or $109/year",
    to: "all learning its four rules of zero-based budgeting for $14.99 a month or $109 a year",
  },
  {
    file: "top-best-multiuser-finance-apps.json",
    from: "learns the four-rule zero-based method at $14.99/month or $109/year",
    to: "learns the taught four-rule approach to zero-based budgeting at $14.99/month or $109/year",
  },
];
for (const e of edits) {
  const p = dir + e.file;
  const text = fs.readFileSync(p, "utf8");
  const n = text.split(e.from).length - 1;
  if (n !== 1) { console.error(`FAIL ${e.file}: '${e.from.slice(0, 50)}…' occurs ${n} times`); process.exitCode = 1; continue; }
  fs.writeFileSync(p, text.replace(e.from, e.to), "utf8");
  console.log(`OK ${e.file}: replaced '${e.from.slice(0, 48)}…'`);
}
