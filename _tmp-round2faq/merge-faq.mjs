// Вливает FAQ-патчи (_tmp-round2faq/patch-*.json) в пакеты
// data-site/compare-texts/*.json и data-site/compare-legacy-texts-*.json.
// Ключ патча: "a|b" (сортировка не важна — ищем по keyOf). Ничего кроме faq не меняет.
import fs from "node:fs";

const root = new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const keyOf = (a, b) => [a, b].sort().join("|");

const patchFiles = fs.readdirSync(root + "_tmp-round2faq").filter((f) => /^patch-/.test(f));
let totalApplied = 0;
const problems = [];

for (const pf of patchFiles) {
  const target = pf.replace(/^patch-/, "").replace(/\.json$/, "");
  const targetPath =
    target.startsWith("top-")
      ? root + "data-site/compare-texts/" + target + ".json"
      : root + "data-site/" + target + ".json";
  if (!fs.existsSync(targetPath)) { problems.push(pf + ": нет целевого файла " + targetPath); continue; }

  const patch = JSON.parse(fs.readFileSync(root + "_tmp-round2faq/" + pf, "utf8"));
  const pkg = JSON.parse(fs.readFileSync(targetPath, "utf8"));
  let applied = 0;
  for (const [key, faq] of Object.entries(patch)) {
    const [a, b] = key.split("|");
    const t = (pkg.texts || []).find((x) => keyOf(x.a, x.b) === keyOf(a, b));
    if (!t) { problems.push(pf + ": пара " + key + " не найдена в " + target); continue; }
    if (!Array.isArray(faq) || faq.length < 3 || faq.length > 5) { problems.push(pf + ": " + key + " faq не 3–5 вопросов"); continue; }
    for (const item of faq) {
      if (!item.q || item.q.trim().length < 15) { problems.push(pf + ": " + key + " вопрос короче 15"); }
      if (!item.a || item.a.trim().length < 40) { problems.push(pf + ": " + key + " ответ короче 40"); }
    }
    t.faq = faq;
    applied++;
  }
  // сохраняем формат файла: определяем отступ по второй строке
  const raw = fs.readFileSync(targetPath, "utf8");
  const m = raw.match(/\n( +)"texts"/);
  const indent = m ? m[1].length - 1 : 1;
  fs.writeFileSync(targetPath, JSON.stringify(pkg, null, indent), "utf8");
  console.log(target, "faq applied:", applied, "indent:", indent);
  totalApplied += applied;
}
console.log("TOTAL faq sets applied:", totalApplied);
for (const p of problems) console.error("PROBLEM: " + p);
if (problems.length) process.exitCode = 1;
