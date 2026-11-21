#!/usr/bin/env node
// Polish scan: superlatives / unproven-claim markers in the final package texts.
import fs from "node:fs";
const p = JSON.parse(fs.readFileSync("data-site/tops-content/top-free-offline-finance-trackers.json", "utf8"));
const texts = JSON.stringify(p);
const words = ["best", "most ", "fastest", "perfect", "ultimate", "guaranteed", "top-rated", "leading", "the only"];
for (const w of words) {
  const idxs = [];
  let i = texts.toLowerCase().indexOf(w.toLowerCase());
  while (i !== -1) { idxs.push(i); i = texts.toLowerCase().indexOf(w.toLowerCase(), i + 1); }
  if (idxs.length) {
    for (const j of idxs) console.log(`[${w.trim()}] ...${texts.slice(Math.max(0, j - 60), j + 70).replace(/\s+/g, " ")}...`);
  } else console.log(`[${w.trim()}] none`);
}
console.log("order:", p.order.join(", "));
console.log("top3:", p.top3.map((t) => t.slug).join(", "));
