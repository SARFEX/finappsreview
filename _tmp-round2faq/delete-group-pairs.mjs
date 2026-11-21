// Удаляет из data-site/compare-pairs.json все пары, покрытые пакетами групп
// (data-site/compare-texts/*.json), — при применении они добавятся заново из
// пакетов. Legacy-пары не трогаем: apply-compare-pairs разрешает legacy только
// на замещение существующих записей.
import fs from "node:fs";
const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const keyOf = (a, b) => [a, b].sort().join("|");

const groupKeys = new Set();
for (const f of fs.readdirSync(root + "data-site/compare-texts")) {
  const pkg = JSON.parse(fs.readFileSync(root + "data-site/compare-texts/" + f, "utf8"));
  for (const t of pkg.texts || []) groupKeys.add(keyOf(t.a, t.b));
}
const pairs = JSON.parse(fs.readFileSync(root + "data-site/compare-pairs.json", "utf8"));
const before = pairs.length;
const kept = pairs.filter((p) => !groupKeys.has(keyOf(p.aSlug, p.bSlug)));
fs.writeFileSync(root + "data-site/compare-pairs.json", JSON.stringify(kept, null, 1), "utf8");
console.log("group keys:", groupKeys.size, "| pairs before:", before, "| after:", kept.length);
