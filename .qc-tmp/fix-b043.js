// Fix batch-b043.json based on web verification (2026-09-28). Per-fix assertions.
const fs = require('fs');
const p = 'D:/Projects/finance-apps-directory/data/apps/batch-b043.json';
const batch = JSON.parse(fs.readFileSync(p, 'utf8'));
if (batch.length !== 12) throw new Error('ожидалось 12 записей, найдено ' + batch.length);

const by = slug => {
  const r = batch.find(x => x.slug === slug);
  if (!r) throw new Error('нет записи ' + slug);
  return r;
};
function set(rec, key, was, now) {
  if (JSON.stringify(rec[key]) !== JSON.stringify(was))
    throw new Error(`${rec.slug}.${key}: ожидалось ${JSON.stringify(was)}, найдено ${JSON.stringify(rec[key])}`);
  rec[key] = now;
  console.log(`${rec.slug}.${key}: ${JSON.stringify(was)} -> ${JSON.stringify(now)}`);
}
function replaceIn(rec, key, substr, now) {
  const v = rec[key];
  if (typeof v !== 'string' || !v.includes(substr))
    throw new Error(`${rec.slug}.${key}: не найдено "${substr}"`);
  rec[key] = v.replace(substr, now);
  console.log(`${rec.slug}.${key}: текст заменён`);
}

// ---------- mydoh (веб-проверка mydoh.ca, 2026-09) ----------
const mydoh = by('mydoh');
replaceIn(mydoh, 'descriptionShort', 'подростков 6–18 лет', 'подростков 6–17 лет');
replaceIn(mydoh, 'descriptionLong', 'с дебетовой Smart Cash Card', 'с предоплаченной Smart Cash Card (Visa)');
replaceIn(mydoh, 'descriptionLong',
  'Ограничения: доступно только в Канаде; публичные данные о числе пользователей и точные рейтинги в сторах подтвердить не удалось.',
  'Ограничения: доступно только в Канаде; точные рейтинги в сторах подтвердить не удалось. По данным сайта — свыше 300 000 семей-пользователей.');
set(mydoh, 'userScale', 'unknown', '100k-1M');

// ---------- nimbl (BusinessCloud, tech.eu: запуск 2015, Caxton 04.2023) ----------
const nimbl = by('nimbl');
set(nimbl, 'yearCreated', 2016, 2015);

// ---------- osper (App Store GB id881886636: v4.4.4, 28.08.2025, 4.3) ----------
const osper = by('osper');
set(osper, 'yearLatestRelease', 2026, 2025);
set(osper, 'latestVersion', null, '4.4.4');
set(osper, 'appStoreRating', 4.5, 4.3);

// ---------- beanstalk (beanstalkapp.co.uk, 2026-09) ----------
const bean = by('beanstalk');
set(bean, 'website', 'https://www.getbeanstalk.com', 'https://beanstalkapp.co.uk');
set(bean, 'developer', 'Beanstalk', 'KidStart Limited (бренд Beanstalk)');
set(bean, 'yearCreated', 2019, 2020);
set(bean, 'bankSync', 'yes', 'unknown');
replaceIn(bean, 'descriptionLong', 'приложение запущено в 2019 году', 'приложение запущено в 2020 году');
replaceIn(bean, 'descriptionLong',
  'Приложение трижды подряд получало награду Best Stocks & Shares Junior ISA по версии Good Money Guide.',
  'Приложение пять лет подряд (последний раз — Good Money Guide Awards 2026) получало награду Best Junior ISA по версии Good Money Guide.');

// ---------- verificationNotes (все 12 записей проверены; 3 — веб-проверка) ----------
const notes = {
  ourfamilywizard: 'Проверка по схеме без замечаний (типы, перечисления, features). Веб-проверка не проводилась: userScale 1M-10M, ratingsCount 78900, тарифы $110–$216/год и pricingUrl не подтверждены. Категория personal-finance условна: первичное назначение — ко-парентинг, финансовая часть — Expense Log.',
  appclose: 'Проверка по схеме без замечаний. Веб-проверка не проводилась: переход на подписку с 01.2026, цены $7.99/$8.99 и yearLatestRelease=2026 не подтверждены.',
  coparently: 'Проверка по схеме без замечаний. Веб-проверка не проводилась: цены $9.99/мес и $99/год, пробный период и статус active не подтверждены; developer/developerCountry не найдены исследователем (null по конвенции).',
  talkingparents: 'Проверка по схеме без замечаний. Веб-проверка не проводилась: тарифы $5/$16/$32, комиссия 3–4% и закрытие бесплатного плана с 03.2026 не подтверждены.',
  mydoh: 'Веб-проверка mydoh.ca (2026-09): сайт активен, в футере Royal Bank of Canada, заявлено «$0 cost» и «No monthly fee» — pricingModel=free подтверждён. Возраст на сайте 6–17 (в записи было 6–18), карта — предоплаченная (Visa), не дебетовая — исправлено; «Join over 300,000+ families» → userScale=100k-1M. Не подтверждены: год отмены платной подписки (2024) и юрлицо RBC Ventures Inc. как продавец в сторах.',
  roostermoney: 'Проверка по схеме без замечаний. Веб-проверка не проводилась: цены £1.99/£19.99, покупка NatWest (2021) и googlePlayRating 4.7 не подтверждены.',
  nimbl: 'Исправлено внутреннее противоречие (descriptionShort «основана в 2015» vs yearCreated 2016): BusinessCloud — «founded in 2015 by the owners of ParentPay»; tech.eu — покупка Caxton Payments в 04.2023 (совпадает с записью). Цены £32/£27 и эмитент PSI-Pay не перепроверялись.',
  osper: 'Веб-проверка (App Store GB id881886636, osper.com, 2026-09): последний релиз v4.4.4 от 28.08.2025 → yearLatestRelease 2026→2025, latestVersion=4.4.4; рейтинг App Store 4.3 (~1.2k оценок) вместо 4.5. Сайт и онбординг активны → статус active сохранён, но прошло ~13 мес. с релиза. Цена £2.50/мес ни сайтом, ни стором не подтверждена — сомнительно.',
  beanstalk: 'Веб-проверка (beanstalkapp.co.uk, 2026-09): домен getbeanstalk.com не резолвится → website исправлен на beanstalkapp.co.uk; в футере «Beanstalk is a trading name of KidStart Limited» (FCA 473606) → developer уточнён; комиссия 0.5% в год + фонды 0.12–0.15% и существование /junior-isa подтверждены. Запуск: Techround и Fintech Global (07.2020) датируют запуск 2020 годом → yearCreated 2019→2020 (возможен софт-запуск 2019). Награда Good Money Guide: на 2026 год «пять лет подряд» (в записи было «трижды»). bankSync=yes не подтверждён (round-ups по карте — не синхронизация с банками) → unknown.',
  kidstart: 'Проверка по схеме без замечаний. Попутно подтверждено веб-проверкой Beanstalk: оператор бренда Beanstalk — KidStart Limited (FCA 473606). Данные о запуске (2008) и 2300+ ритейлерах веб-проверкой не подтверждались.',
  pixpay: 'Проверка по схеме без замечаний. Веб-проверка не проводилась: цена €2.99/мес, покупка GoHenry (07.2022) и сделка Barclays-GoHenry (2026) не подтверждены; yearCreated оставлен null — заполнить после проверки даты запуска.',
  gimi: 'Проверка по схеме без замечаний. Веб-проверка не проводилась: цены Gimi Pro (~€2.99/мес), интеграции Tink и Bank of Ireland Smart Start не подтверждены; при наличии Tink-интеграции bankSync может оказаться yes.',
};
for (const [slug, note] of Object.entries(notes)) {
  const r = by(slug);
  if (r.verificationNotes !== null) throw new Error(`${slug}: verificationNotes не null, а ${JSON.stringify(r.verificationNotes)}`);
  r.verificationNotes = note;
  console.log(`${slug}.verificationNotes: заполнено`);
}

fs.writeFileSync(p, JSON.stringify(batch, null, 2) + '\n', 'utf8');
console.log('Файл записан:', p);
