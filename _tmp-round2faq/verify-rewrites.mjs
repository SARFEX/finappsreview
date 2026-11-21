import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const pkg = JSON.parse(fs.readFileSync(root + "data-site/compare-texts/top-expense-report-scanners.json", "utf8"));
const gm = JSON.parse(fs.readFileSync(root + "data-site/compare-legacy-texts-4.json", "utf8")).texts.find((t) => t.a === "gnucash" && t.b === "manager");
const fm = JSON.parse(fs.readFileSync(root + "data-site/compare-texts/top-offline-business-accounting.json", "utf8")).texts.find((t) => t.a === "frappe-books" && t.b === "manager");
const de = pkg.texts.find((t) => t.a === "dext" && t.b === "expensify");
const rs = pkg.texts.find((t) => t.a === "ramp" && t.b === "shoeboxed");
const sc = pkg.texts.find((t) => t.a === "sap-concur" && t.b === "shoeboxed");

const cnt59 = (t) => ({
  why: (t.why.match(/\$59/g) || []).length,
  verdict: (t.verdict || "").match(/\$59/g)?.length || 0,
  keyDiff: t.keyDifferences.join(" ").match(/\$59/g)?.length || 0,
  desc: (t.description || "").match(/\$59/g)?.length || 0,
});
console.log("gnucash|manager $59:", JSON.stringify(cnt59(gm)));
console.log("frappe|manager $59:", JSON.stringify(cnt59(fm)));

const dw = de.why.split(/(?<=[.!?])\s+/);
console.log("dext why sentences:", dw.length, "words each:", dw.map((s) => s.split(/\s+/).length).join(","));
console.log("dext lead total words:", de.why.split(/\s+/).length);
console.log("dext open-source phrase in why+keyDiffs:", (de.why + de.keyDifferences.join(" ")).match(/publishes its source code/g)?.length);
console.log("ramp why figures:", rs.why.match(/\$[\d.,]+|\d+%|\$ ?\d+|\d+,\s\$\d+/g)?.join(", ") || "clean");
console.log("sap why figures:", sc.why.match(/\$[\d.,]+|8\.3 billion/g)?.join(", ") || "clean");
console.log("sap verdict figures:", sc.verdict.match(/\$[\d.,]+/g)?.join(", ") || "clean");
console.log("desc lens:", gm.description.length, fm.description.length, de.description.length, rs.description.length, sc.description.length);
console.log("lens ok (150-160):", [gm, fm, de, rs, sc].every((t) => { const l = t.description.length; return l >= 150 && l <= 160; }));
console.log("faq a1 figures dext:", de.faq[0].a.match(/\$[\d.,]+/g)?.join(",") || "clean");
console.log("faq a1 figures ramp:", rs.faq[0].a.match(/\$[\d.,]+/g)?.join(",") || "clean");
console.log("faq a1 figures sap:", sc.faq[0].a.match(/\$[\d.,]+/g)?.join(",") || "clean");
console.log("sap verdict words:", sc.verdict.split(/\s+/).length, "gnucash verdict words:", gm.verdict.split(/\s+/).length, "frappe verdict words:", fm.verdict.split(/\s+/).length);
