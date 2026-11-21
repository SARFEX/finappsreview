// QC fix for batch-b032.json — formatting-preserving (original style: every array inline, 2-space indent).
// Self-test: serializing the UNMODIFIED parse must reproduce the original file byte-for-byte,
// otherwise we abort without writing.
import { readFileSync, writeFileSync } from 'node:fs';

const path = 'D:/Projects/finance-apps-directory/data/apps/batch-b032.json';
const raw = readFileSync(path, 'utf8');
const batch = JSON.parse(raw);

// --- faithful serializer for this file's style ---
const scalar = (v) => JSON.stringify(v); // strings / numbers / booleans / null
const arrayInline = (a) => '[' + a.map(x => JSON.stringify(x)).join(', ') + ']';
const valueOf = (v) => (Array.isArray(v) ? arrayInline(v) : scalar(v));
function record(r) {
  const keys = Object.keys(r);
  const lines = keys.map((k, i) =>
    '    ' + JSON.stringify(k) + ': ' + valueOf(r[k]) + (i < keys.length - 1 ? ',' : '')
  );
  return '  {\n' + lines.join('\n') + '\n  }';
}
const serialize = (recs) => '[\n' + recs.map(record).join(',\n') + '\n]\n';

// --- self-test on unmodified data ---
const probe = JSON.parse(raw);
const probeOut = serialize(probe);
if (probeOut !== raw) {
  let i = 0;
  while (i < Math.min(probeOut.length, raw.length) && probeOut[i] === raw[i]) i++;
  console.error(`ABORT: serializer not byte-faithful at offset ${i}:\n--- generated: ${JSON.stringify(probeOut.slice(Math.max(0, i - 60), i + 60))}\n--- original:   ${JSON.stringify(raw.slice(Math.max(0, i - 60), i + 60))}`);
  process.exit(1);
}
console.log('self-test passed: serializer reproduces original byte-for-byte');

// --- mutation helpers ---
const bySlug = new Map(batch.map(r => [r.slug, r]));
const get = (slug) => {
  const r = bySlug.get(slug);
  if (!r) throw new Error(`record ${slug} not found`);
  return r;
};
const replaceIn = (rec, key, oldText, newText) => {
  const v = rec[key];
  if (typeof v !== 'string' || !v.includes(oldText)) {
    throw new Error(`[${rec.slug}] ${key}: old text not found: "${oldText.slice(0, 80)}..."`);
  }
  rec[key] = v.replace(oldText, newText);
};
const checked = 'Проверено по вебу в этом сеансе контролёра:';

// ---------- Odoo (web-checked + fixed) ----------
const odoo = get('odoo');
replaceIn(
  odoo,
  'descriptionLong',
  'исходный код публичен на GitHub.\nТарифы (годовая оплата, EUR): One App Free — 0 € за одно приложение с неограниченными пользователями; Standard — 11,90 €/пользователь/мес; Custom — 22,90 €/пользователь/мес (Odoo Studio, мультикомпанийность, внешний API); Light User — 4,90 €/мес.',
  'исходный код публичен на GitHub. Актуальная мажорная версия — Odoo 20 (сентябрь 2026 года, подтверждено результатами поиска и официальным URL документации /documentation/20.0/).\nТарифы (EUR): One App Free — 0 € за одно приложение с неограниченными пользователями; Standard — 14,90 €/пользователь/мес при годовой оплате (помесячно 18,60 €); Custom — 27,90 €/пользователь/мес при годовой оплате (помесячно 33,90 €; Odoo Studio, мультикомпанийность, внешний API); Light User — 4,90 €/мес.'
);
odoo.priceDetails = 'One App Free — 0 €; Standard 14,90 €/пользователь/мес при годовой оплате (помесячно 18,60 €; цены на сайте показаны со скидкой на первые 12 месяцев); Custom 27,90 €/пользователь/мес (помесячно 33,90 €); Light User 4,90 €/мес';
odoo.platforms = ['web', 'android', 'ios'];
odoo.yearLatestRelease = 2026;
odoo.latestVersion = '20.0';
odoo.verificationNotes = checked + ' odoo.com/pricing — Standard 14,90 €/польз./мес при годовой оплате (помесячно 18,60 €), Custom 27,90 € (33,90 €), Light User 4,90 € — цены в записи обновлены (были 11,90/22,90 €, устарели); главная odoo.com подтверждает «Join 28 million happy users» (28 млн — совпадает); официальные мобильные приложения подтверждены (Google Play com.odoo.mobile, App Store id1272543640, издатель Odoo S.A.) — platforms дополнены android/ios; последняя мажорная версия Odoo 20 (сентябрь 2026, Odoo Experience; по результатам поиска и URL документации /documentation/20.0/) — latestVersion=20.0, yearLatestRelease=2026. Сомнения: страница odoo.com/odoo-20-release-notes при прямой загрузке дважды отдавала таймаут (версия подтверждена косвенно); лицензия LGPL-3.0 и репозиторий github.com/odoo/odoo в этот сеанс не перепроверялись.';

// ---------- Erply (web-checked + fixed) ----------
const erply = get('erply');
replaceIn(
  erply,
  'descriptionLong',
  'Тарифы зависят от формата и числа магазинов: по независимым обзорам — от $49/магазин/мес (Giftshop, Grocery Chain) и $59/мес (Brick & Mortar) до $179/магазин/мес (Multichannel Chains) и $1200+/мес для франчайзинговых сетей; на сайте есть вариант «Start free». API и документация доступны через wiki.erply.com.',
  'Тарифы (USD, за магазин в месяц): Giftshop & Grocery Chain — $59 ($49 при годовой оплате), Multichannel Chains — $199 ($179 при годовой оплате), POS для NetSuite — от $1800, Franchise & Chain — от $3500; для старта предлагается бесплатный аккаунт без привязки карты. Документация API — learn-api.erply.com, руководства пользователя — wiki.erply.com.'
);
erply.priceDetails = 'Giftshop & Grocery Chain $59/магазин/мес ($49 при годовой оплате); Multichannel Chains $199/магазин/мес ($179 при годовой); POS для NetSuite от $1800; Franchise & Chain от $3500; бесплатный аккаунт для старта (USD)';
erply.verificationNotes = checked + ' erply.com/pricing — актуальные тарифы USD за магазин/мес: Giftshop & Grocery Chain $59 ($49 годовая), Multichannel Chains $199 ($179 годовая), POS для NetSuite от $1800, Franchise & Chain от $3500; бессрочного бесплатного плана на странице нет, только «создайте бесплатный аккаунт» — priceDetails обновлены (прошлые «Brick & Mortar $59» и «франшизы $1200+» устарели). erply.com: контактный адрес — Bonita Springs, Florida (совпадает с developerCountry=США); на сайте API-ресурсы — learn-api.erply.com, руководства — wiki.erply.com (описание уточнено). Сомнения: pricingModel=freemium спорен — бесплатный аккаунт может оказаться пробным доступом, а не постоянным бесплатным тарифом; юридическое имя разработчика (Erply International) на сайте не показано, оставлено «Erply»; сами страницы API-документации не открывались.';

// ---------- Tryton (web-checked + fixed) ----------
const tryton = get('tryton');
replaceIn(
  tryton,
  'descriptionLong',
  'Релизы выходят каждые полгода (актуальные серии 7.x; в ноябре 2025 года выходили security-обновления для серий 7.4, 7.6 и 7.8).',
  'Релизы выходят каждые полгода (актуальные серии 8.2 и 8.0; по данным PyPI, в октябре 2026 года выходили обновления, включая trytond 8.2.1, 8.0.12 и 7.8.18).'
);
tryton.sourceUrl = 'https://github.com/tryton/tryton';
tryton.latestVersion = '8.2.1';
tryton.yearLatestRelease = 2026;
tryton.verificationNotes = checked + ' PyPI (pypi.org/project/trytond) — последняя версия trytond 8.2.1 от 15.10.2026, лицензия GPL-3.0-or-later (совпадает с записью); tryton.org/download — актуальные серии 8.2, 8.0, 7.8, 7.6, 7.4, 7.0; репозиторий github.com/tryton/tryton существует (зеркало, канонический код — code.tryton.org/tryton). Исправлено: latestVersion 7.8 → 8.2.1, yearLatestRelease 2025 → 2026 (запись была устаревшей), sourceUrl — с организационной страницы GitHub на репозиторий проекта. Сомнения: developerCountry оставлен unknown (юрисдикция Tryton Foundation в этом сеансе не установлена); «первый релиз — ноябрь 2008» не перепроверен.';

// ---------- Dolibarr (fixed without web check) ----------
const dolibarr = get('dolibarr');
dolibarr.languages = ['english', 'french', 'spanish', 'german', 'russian', 'italian'];
dolibarr.verificationNotes = 'Исправлено контролёром: в languages был псевдоэлемент «ещё ~34 языка (всего около 40)» — заменён списком основных языков (english, french, spanish, german, russian, italian); общее число (~40) сохранено в descriptionLong. Схема-валидация (типы, enum\'ы, openSource/license/sourceUrl, features, платформы) нарушений не нашла. Веб-перепроверка фактов не проводилась; полный перечень языков не верифицировался.';

// ---------- brief notes for schema-checked records without web check ----------
const briefNotes = {
  'aptos': 'Проверено контролёром: схема-валидация (типы, enum\'ы, openSource/license/sourceUrl, платформы, features) — нарушений нет. Веб-перепроверка не проводилась: год основания 2011 (отделение ритейл-бизнеса Epicor), штаб-квартира Атланта и пункт интеграций «Aptos Payment Partners» остаются неподтверждёнными внешними источниками; mobile POS Aptos ONE (iOS/Android) в platforms не отражён.',
  'storis': 'Проверено контролёром: схема-валидация — нарушений нет. Веб-перепроверка не проводилась; цены не публикуются (совместимо с priceDetails), год основания 1989 и статус active не перепроверялись.',
  'cegid-xrp': 'Проверено контролёром: схема-валидация — нарушений нет. Веб-перепроверка не проводилась; yearCreated=null (год первого релиза именно линейки XRP не установлен — осторожная пометка корректна), утверждение об обороте типовых клиентов «~$200 млн» не подтверждено источником.',
  'brightpearl': 'Проверено контролёром: схема-валидация — нарушений нет. Веб-перепроверка не проводилась; год покупки Sage (2021) и модель «custom quote» не перепроверялись.',
  'cin7': 'Проверено контролёром: схема-валидация — нарушений нет. Веб-перепроверка не проводилась; цены Core ($349/$599/$1199) в этот сеанс не перепроверялись по cin7.com/pricing.',
  'erpnext': 'Проверено контролёром: схема-валидация — нарушений нет. Веб-перепроверка не проводилась; сомнительно: bankSync=no требует уточнения (импорт банковских выписок существует, о наличии прямой автосинхронизации данных нет), цены хостинга Frappe Cloud (~$10–50/польз./мес) не перепроверены.',
  'apache-ofbiz': 'Проверено контролёром: схема-валидация — нарушений нет. Веб-перепроверка не проводилась; версия «24.09.03» (ноябрь 2025) не перепроверена по репозиторию — подтвердить при актуализации.',
  'idempiere': 'Проверено контролёром: схема-валидация — нарушений нет. Веб-перепроверка не проводилась; сомнения: лицензия записана как GPL-2.0, у проекта встречается формулировка «GPLv2 + Classpath Exception» — сверить с LICENSE; версия «12 „Kudos“» (декабрь 2024) не перепроверена.'
};
for (const [slug, note] of Object.entries(briefNotes)) {
  get(slug).verificationNotes = note;
}

// ---------- write back ----------
writeFileSync(path, serialize(batch), 'utf8');
console.log('OK: written; fixed — odoo, erply, tryton, dolibarr; verificationNotes set for all 12');
