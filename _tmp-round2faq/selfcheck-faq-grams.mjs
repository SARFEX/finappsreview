// Самопроверка: 12-словные повторы в faq ответах между разными парами
// (check-uniqueness.mjs faq не грамм-проверяет — тут страхуемся для следующего аудита).
import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const pairs = JSON.parse(fs.readFileSync(root + "data-site/compare-pairs.json", "utf8"));
const words = (s) => String(s || "").toLowerCase().match(/[a-z0-9']+/g) || [];
const grams = new Map();
for (const p of pairs) {
  const key = [p.aSlug, p.bSlug].sort().join("-vs-");
  for (const item of p.faq || []) {
    const w = words(item.a);
    for (let i = 0; i + 12 <= w.length; i++) {
      const g = w.slice(i, i + 12).join(" ");
      if (!grams.has(g)) grams.set(g, new Set());
      grams.get(g).add(key);
    }
  }
}
const dups = [...grams.entries()].filter(([, s]) => s.size > 1);
console.log("faq 12-grams shared across pages:", dups.length);
for (const [g, s] of dups.slice(0, 20)) console.log(" -", s.size, "pages:", g.slice(0, 90) + "…", "→", [...s].slice(0, 3).join(", "));
