// Правка батча b016 по результатам контроля (2026-11-01)
const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..');
const file = path.join(root, 'data', 'apps', 'batch-b016.json');
const batch = JSON.parse(fs.readFileSync(file, 'utf8'));

const bySlug = new Map(batch.map(r => [r.slug, r]));
const log = [];

function edit(slug, key, newVal, reason) {
  const r = bySlug.get(slug);
  if (!r) throw new Error('нет записи ' + slug);
  const old = JSON.stringify(r[key]);
  r[key] = newVal;
  log.push(`${slug}.${key}: ${old} -> ${JSON.stringify(newVal)} (${reason})`);
}

// --- 1. mashreq-neo: противоречие status=active при выведенном из эксплуатации приложении
// Веб-подтверждение: слияние с Mashreq UAE в январе 2024 (thebrandberries.com, 10.01.2024)
edit('mashreq-neo', 'status', 'discontinued',
  'приложение закрыто: объединено с Mashreq UAE (январь 2024), что зафиксировано и в собственном описании записи');
bySlug.get('mashreq-neo').verificationNotes =
  'Контролёр: проверка по схеме (scripts/qc_b016_check.js: поля, типы, allowedValues, features, форматы slug/URL — ок). ' +
  'Исправлено противоречие: status=active при собственном описании вывода приложения из эксплуатации; веб-проверка подтвердила слияние в приложение Mashreq UAE в январе 2024 (thebrandberries.com, 10.01.2024), бренд NEO сохраняется как линейка. ' +
  'yearLatestRelease/latestVersion не определены; рейтинги и тарифы NEO PLUS по вебу не перепроверялись.';

// --- 2. stc-pay: приложение в сторах теперь называется STC Bank; данные App Store (SA-стор, сняты 2026-11-01)
const stc = bySlug.get('stc-pay');
edit('stc-pay', 'name', 'STC Bank',
  'в App Store/Google Play приложение называется STC Bank (id6458546150, package sa.com.stcbank); slug оставлен stc-pay для стабильности ссылок');
edit('stc-pay', 'developer', 'STC Bank Closed Joint Stock Company (в App Store провайдер — Saudi Digital Payments Company)',
  'юридическое название по копирайту карточки App Store; прежнее stc pay — в скобках');
edit('stc-pay', 'appStoreRating', 4.8, 'App Store SA-стор: 4.8 (снято контролёром 2026-11-01); 4.7 — значение US-стора');
edit('stc-pay', 'ratingsCount', 487000, 'App Store SA-стор: 487K Ratings; 45000 — счётчик US-стора');
edit('stc-pay', 'languages', ['english', 'arabic', 'filipino', 'hindi'], 'карточка App Store: English, Arabic, Filipino, Hindi');
edit('stc-pay', 'minRequirements', 'iOS 14.0+', 'карточка App Store: Requires iOS 14.0 or later');
edit('stc-pay', 'yearLatestRelease', 2025, 'последняя датированная версия в истории App Store — 14/12/2025 (1.1.70); дата 1.1.71 на странице не датирована');
edit('stc-pay', 'latestVersion', '1.1.71', 'App Store, версия на момент снятия (страница может быть кэшем, дата «3 days ago» без числа)');
stc.descriptionLong = stc.descriptionLong.replace(
  'в App Store рейтинг 4.7 (~45 тыс. оценок)',
  'в App Store (саудовский стор) рейтинг 4.8 при ~487 тыс. оценок (на 11.2025–2026; в US-сторе ~4.7 и ~45 тыс.)');
log.push(`stc-pay.descriptionLong: уточнена фраза о рейтинге (4.7/45 тыс. US-стора -> 4.8/487 тыс. SA-стора)`);
stc.verificationNotes =
  'Контролёр: веб-проверка 2026-11-01. Карточка App Store (apps.apple.com/sa/app/stc-bank/id6458546150): имя «STC Bank», провайдер Saudi Digital Payments Company, рейтинг 4.8/487K оценок (SA-стор; ранее в записи 4.7/45K из US-стора — исправлено), языки EN/AR/Filipino/Hindi, iOS 14.0+, версия 1.1.71 (последняя датированная — 14/12/2025). ' +
  'Google Play: package sa.com.stcbank — android подтверждён. Переименование stc pay -> STC Bank и лицензия SAMA подтверждены поиском; openSource=false, модели монетизации не заявлены. ' +
  'Сомнения: страница App Store могла быть кэшем (даты релизов декабря 2025); счётчик оценок зависит от стора; сайт stcpay.com.sa напрямую не открылся (таймаут), домен не перепроверен.';

// --- 3. albert: официальный сайт albert.com/pricing (снято 2026-11-01, «rates current as of 11/1/2026»)
const albert = bySlug.get('albert');
edit('albert', 'userScale', '>10M', 'официальный сайт: «Join 10 million+ people using Albert today»');
edit('albert', 'pricingUrl', 'https://albert.com/pricing', 'на сайте есть страница тарифов');
albert.priceDetails = 'Платные тарифы $19.99–$39.99/мес (30 дней бесплатно); авансы $25–$1000 (без обязательной подписки)';
log.push(`albert.priceDetails: уточнена формулировка — диапазон $19.99–$39.99 относится к платным тарифам, а не только к Genius`);
albert.descriptionLong = albert.descriptionLong
  .replace('Подписка Albert Genius (30 дней бесплатно) стоит $19.99–$39.99/мес и включает',
           'Платные тарифы (включая Albert Genius) стоят $19.99–$39.99/мес при 30-дневном пробном периоде и включают')
  .replace('число пользователей официально не публиковалось — масштаб неизвестен',
           'на официальном сайте заявлено о более чем 10 млн пользователей');
log.push(`albert.descriptionLong: скорректированы фразы о тарифах и числе пользователей`);
albert.verificationNotes =
  'Контролёр: веб-проверка 2026-11-01 по albert.com/pricing — тарифы $19.99–$39.99/мес, пробный период 30 дней, Instant Advance $25–$1000 без обязательной подписки (подтверждено, запись была верна), banking через Stride Bank N.A. (FDIC). ' +
  'Исправлено: userScale unknown -> >10M (заявление сайта «10 million+»), добавлен pricingUrl, уточнены формулировки о тарифах и пользователях. ' +
  'Сомнения: «10 million+» — заявление разработчика без независимого подтверждения; точное разбиение тарифов (Basic/Standard/Genius) и актуальные рейтинги в сторах не проверялись.';

// --- 4. zand: веб-проверка 2026-11-01, существенных правок не потребовалось
bySlug.get('zand').verificationNotes =
  'Контролёр: веб-проверка 2026-11-01. Разработчик подтверждён (ZAND BANK P.J.S.C. в Google Play, адрес Emaar Square, Дубай), домен zand.ae совпадает с контактами (@zand.ae), приложения есть в App Store (Zand Corporate id1641236382, Zand Wealth, Zand Business) и Google Play (ae.zand.corpapp) — android/ios подтверждены. ' +
  'Запуск банка в июле 2022 подтверждён карточкой App Store; yearCreated=2022 оставлено. openSource=false, тарифы на сайте не публикуются — unknown оставлено. ' +
  'Сомнения: главная zand.ae извне отдаёт заглушку «Zand is coming» (вероятно, гео-зависимый контент или устаревший кэш); лицензия выдана 30.06.2022 (в записи «июль 2022» — по пресс-релизам); розничный фокус сместился в сторону wealth/corporate (персональное приложение сейчас «Zand Wealth»).';

// --- 5. Остальные записи: пометки о том, что и как проверено
const notes = {
  'enpara-com': 'Контролёр: проверка по схеме (scripts/qc_b016_check.js) — поля, типы, allowedValues, features, slug/URL — ок; противоречий (openSource/platforms/валюта) нет. Веб-проверка не проводилась. Сомнения: yearLatestRelease=2026 без источника в записи; рейтинги и счётчик оценок null (исследователь отметил недоступность сторов).',
  'wio': 'Контролёр: проверка по схеме — ок, противоречий нет. Веб-проверка не проводилась. Сомнения: appStoreRating=4.8 не перепроверена; цены тарифов Grow/Boost указаны как приблизительные («~99/~249 AED»), точные цифры не подтверждены.',
  'liv': 'Контролёр: проверка по схеме — ок, противоречий нет. Веб-проверка не проводилась. Сомнения: appStoreRating оставлен null при упомянутом в описании разбросе 4.4–5.0 по сторам — решение корректно, но численность 370 тыс. клиентов (2022) могла устареть.',
  'ila-bank': 'Контролёр: проверка по схеме — ок, противоречий нет. Веб-проверка не проводилась. Сомнения: рейтинги 4.5 (App Store) и 4.6 (Google Play) взяты из описания и не перепроверены по сторам.',
  'chime': 'Контролёр: проверка по схеме — ок, противоречий нет. Веб-проверка не проводилась. Ключевые факты (запуск 2014, IPO 2025, ~8.7 млн активных членов) соответствуют общеизвестным данным; userScale=1M-10M согласован с 8.7 млн.',
  'varo-bank': 'Контролёр: проверка по схеме — ок, противоречий нет. Веб-проверка не проводилась. Сомнения: цены Varo Advance/Believe помечены исследователем как непроверенные; userScale=1M-10M опирается на ~3 млн членов (2021) — цифра могла измениться.',
  'current': 'Контролёр: проверка по схеме — ок, противоречий нет. Веб-проверка не проводилась. Сомнения: рейтинги 4.8/4.4 и счётчики оценок (197 тыс./180 тыс.) не перепроверены по сторам; цена премиум-подписки не подтверждена (помечено исследователем).',
  'dave': 'Контролёр: проверка по схеме — ок, противоречий нет. Веб-проверка не проводилась. Сомнения: googlePlayRating=4.8 не перепроверена; подписка $1/мес соответствует давним данным Dave, актуальность не проверена.',
};

for (const [slug, note] of Object.entries(notes)) {
  bySlug.get(slug).verificationNotes = note;
  log.push(`${slug}.verificationNotes: добавлена пометка контролёра (без правок данных)`);
}

fs.writeFileSync(file, JSON.stringify(batch, null, 2) + '\n', 'utf8');
console.log('Изменения:');
log.forEach(l => console.log(' - ' + l));
