import fs from "node:fs";

const RAW = "D:/Projects/finance-apps-directory/data-site/opinions-raw/workday-financial-management.json";
const OUT = "D:/Projects/finance-apps-directory/data-site/opinions/workday-financial-management.json";

const raw = JSON.parse(fs.readFileSync(RAW, "utf8"));

// opinions: verbatim copy of every raw entry
const opinions = raw.map((o) => ({
  platform: o.platform,
  url: o.url,
  author: o.author,
  date: o.date,
  quote: o.quote,
  sentiment: o.sentiment,
  topic: o.topic,
}));

const pros = [
  {
    text: "Мощная и глубокая функциональность: транзакции, настройка бизнес-процессов, отчётность и интеграции — по опыту пользователей на уровень выше, чем у NetSuite и Great Plains",
    support: 4,
  },
  {
    text: "Автоматизация ключевых учётных процессов: ускоряет закрытие месяца, сокращает ручные проводки, отчётность и аналитика обновляются в реальном времени",
    support: 1,
  },
  {
    text: "Тесная интеграция с Workday HCM: связка HR и Financials заметно сильнее, чем у NetSuite",
    support: 1,
  },
  {
    text: "Освоив систему, пользователи находят её удобнее старых учётных программ и называют интерфейс дружелюбным",
    support: 2,
  },
];

const cons = [
  {
    text: "Крутая кривая обучения для новых пользователей: без обучения и документации освоить систему очень сложно, а обилие функций перегружает",
    support: 3,
  },
  {
    text: "Непривычная навигация: нет привычного дашборда, всё делается через поиск, который капризен к вводу",
    support: 3,
  },
  {
    text: "Сложные и долгие внедрения: год-полтора перестройки, качество результата зависит от выбора интегратора, у крупных организаций бывают провальные проекты",
    support: 4,
  },
  {
    text: "Самое дорогое внедрение среди сравниваемых ERP",
    support: 1,
  },
  {
    text: "Трудоёмкое построение отчётов: готовых шаблонов отчёта о прибылях и убытках и баланса нет, всё приходится настраивать",
    support: 2,
  },
  {
    text: "Не подходит компаниям с потребностями в учёте запасов и дискретном производстве",
    support: 1,
  },
];

const verdict =
  "Пользователи хвалят Workday Financial Management за мощную функциональность (по опыту — сильнее NetSuite и Great Plains), автоматизацию закрытия месяца и тесную связку с Workday HCM. Главные жалобы — крутая кривая обучения, навигация без привычного дашборда через требовательный поиск, трудоёмкая настройка отчётности, а также долгие, дорогие и зависящие от интегратора внедрения, которые у крупных организаций иногда проваливаются. По опыту пользователей система подходит крупным компаниям, уже использующим Workday HCM и не нуждающимся в учёте запасов или дискретном производстве, и не подходит тем, кто ждёт быстрого запуска и готовых дашбордов «из коробки».";

const out = {
  slug: "workday-financial-management",
  name: "Workday Financial Management",
  opinions,
  pros,
  cons,
  verdict,
};

fs.mkdirSync("D:/Projects/finance-apps-directory/data-site/opinions", { recursive: true });
fs.writeFileSync(OUT, JSON.stringify(out, null, 2) + "\n", "utf8");

// ---- validation ----
const fin = JSON.parse(fs.readFileSync(OUT, "utf8"));
const checks = [];
checks.push(["opinions count == raw count", fin.opinions.length === raw.length, `${fin.opinions.length} vs ${raw.length}`]);
let verbatim = true;
for (let i = 0; i < raw.length; i++) {
  for (const k of ["platform", "url", "author", "date", "quote", "sentiment", "topic"]) {
    if (fin.opinions[i][k] !== raw[i][k]) { verbatim = false; console.log(`MISMATCH i=${i} key=${k}`); }
  }
}
checks.push(["all opinion fields verbatim", verbatim, ""]);
checks.push(["pros count 3-6", fin.pros.length >= 3 && fin.pros.length <= 6, `${fin.pros.length}`]);
checks.push(["cons count 3-6", fin.cons.length >= 3 && fin.cons.length <= 6, `${fin.cons.length}`]);
checks.push(["all pro texts >=15 chars", fin.pros.every((p) => p.text.length >= 15), `min=${Math.min(...fin.pros.map((p) => p.text.length))}`]);
checks.push(["all con texts >=15 chars", fin.cons.every((c) => c.text.length >= 15), `min=${Math.min(...fin.cons.map((c) => c.text.length))}`]);
checks.push(["all supports >=1", [...fin.pros, ...fin.cons].every((x) => Number.isInteger(x.support) && x.support >= 1), ""]);
checks.push(["total pros support <= quotes", fin.pros.reduce((a, p) => a + p.support, 0) <= raw.length, `${fin.pros.reduce((a, p) => a + p.support, 0)}`]);
checks.push(["total cons support <= quotes", fin.cons.reduce((a, c) => a + c.support, 0) <= raw.length, `${fin.cons.reduce((a, c) => a + c.support, 0)}`]);
checks.push(["verdict >=120 chars", fin.verdict.length >= 120, `${fin.verdict.length}`]);

let ok = true;
for (const [name, passed, info] of checks) {
  console.log(`${passed ? "PASS" : "FAIL"} | ${name}${info ? " | " + info : ""}`);
  if (!passed) ok = false;
}
console.log(ok ? "ALL CHECKS PASSED" : "CHECKS FAILED");
console.log("---QUOTES---");
fin.opinions.forEach((o, i) => console.log(`#${i}: ${JSON.stringify(o.quote)}`));
