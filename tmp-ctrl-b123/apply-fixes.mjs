import fs from 'node:fs';

const PATH = 'D:/Projects/finance-apps-directory/data/apps/batch-b123.json';
const batch = JSON.parse(fs.readFileSync(PATH, 'utf8'));
const bySlug = new Map(batch.map(r => [r.slug, r]));

function replaceIn(rec, key, from, to) {
  if (typeof rec[key] !== 'string' || !rec[key].includes(from)) {
    throw new Error(`ANCHOR NOT FOUND in ${rec.slug}.${key}: ${from.slice(0, 60)}`);
  }
  rec[key] = rec[key].replace(from, to);
}

/* ---------- Flip ---------- */
{
  const r = bySlug.get('flip');
  if (r.yearCreated !== 2019) throw new Error('flip.yearCreated unexpected');
  r.yearCreated = 2016;
  if (JSON.stringify(r.regions) !== JSON.stringify(['Индонезия', 'переводы в 60+ стран'])) throw new Error('flip.regions unexpected');
  r.regions = ['Индонезия'];
  if (JSON.stringify(r.supportChannels) !== JSON.stringify(['email', 'chat', 'social-media'])) throw new Error('flip.supportChannels unexpected');
  r.supportChannels = ['email', 'chat', 'phone', 'social-media'];
  if (r.minRequirements !== null) throw new Error('flip.minRequirements unexpected');
  r.minRequirements = 'iOS 15.1+ (iPhone/iPad)';
  replaceIn(r, 'descriptionLong',
    'с февраля 2025 года международные платежи работает на инфраструктуре Wise Platform.',
    'с февраля 2025 года международные платежи работают на инфраструктуре Wise Platform. Также в приложении: оплата по QRIS, покупка и продажа золота от 5 000 IDR и реферальный сервис займов Flip Pinjam (до 100 млн IDR через лицензированных партнёров под надзором OJK) — по описанию в App Store.');
  r.verificationNotes = 'Контроль 02.11.2026: проверены сайт flip.id, карточка App Store (витрина ID) и iTunes Lookup API. Подтверждены: разработчик PT Fliptech Lentera Inspirasi Pertiwi, переводы без комиссии в 100+ банков, 13+ млн пользователей (заявление на сайте), Flip Globe от 20 000 IDR, eSIM от 20 000 IDR, кэшбэк Flip Deals до 60%, рейтинг 4.84 и ~147 тыс. оценок (App Store ID), версия 4.30.0 (21.10.2026), iOS 15.1+. Исправлено: yearCreated 2019→2016 (компания основана в 2015-м, сервис и приложение запущены ~2016-м — индонезийская Википедия, Antara News; 2019 — только выход iOS-версии), regions (убрана формулировка «переводы в 60+ стран» — направление, а не регион), supportChannels (+телефон колл-центра 021-50928829), descriptionLong (грамматика + QRIS/золото/Flip Pinjam по описанию стора). Сомнительно: ratingsCount 709 000 отнесён к Google Play, но страница GP из среды недоступна — не проверен; интеграция Wise Platform (февраль 2025) не перепроверена; закрытость кода — по отсутствию публичных репозиториев и упоминаний.';
}

/* ---------- Viettel Money ---------- */
{
  const r = bySlug.get('viettel-money');
  replaceIn(r, 'descriptionLong', 'По заявлением компании', 'По заявлениям компании');
  r.verificationNotes = 'Схема проверена 02.11.2026 (поля, типы, enum, features — в норме); веб не проверялся. Исправлена опечатка «По заявлением». Сомнительно: googlePlayRating=null при заполненном ratingsCount 557 990 — источник счётчика не ясен (по схеме счётчик берут прежде всего из Google Play, где рейтинг при этом не указан); «почти 30 млн пользователей», версия 8.8.63 и интеграция «25+ банков» не перепроверялись.';
}

/* ---------- YouTrip ---------- */
{
  const r = bySlug.get('youtrip');
  if (JSON.stringify(r.regions) !== JSON.stringify(['Сингапур', 'оплата в 150+ странах'])) throw new Error('youtrip.regions unexpected');
  r.regions = ['Сингапур', 'Таиланд', 'Австралия'];
  replaceIn(r, 'descriptionShort',
    'Заточен под путешественников: оплата за границей, снятие наличных и обмен валют внутри приложения.',
    'Заточен под путешественников: оплата за границей, снятие наличных и обмен валют внутри приложения. Работает для резидентов Сингапура, Таиланда и Австралии.');
  replaceIn(r, 'descriptionLong',
    'Основные платные операции: снятие наличных в банкоматах за рубежом (S$400 в месяц бесплатно, далее S$5 за снятие или 2%).',
    'Основные платные операции: снятие наличных в банкоматах за рубежом — S$400/мес бесплатно для Сингапура (THB 50 000 для Таиланда, A$1 500 для Австралии), далее комиссия 2%.');
  replaceIn(r, 'descriptionLong',
    'Ограничение: сервис только для резидентов Сингапура.',
    'Ограничение: сервис для резидентов Сингапура, Таиланда и Австралии (в Таиланде карта выпускается совместно с Kasikornbank, в Австралии действует лицензия AFSL 558059); запуск в Малайзии анонсирован, идёт лист ожидания.');
  replaceIn(r, 'priceDetails',
    'Без платы за выпуск и обслуживание карты; 0% комиссия за конвертацию (для сумм свыше S$5 000/мес — ~0,8-1%); ATM-снятия S$400/мес бесплатно, далее S$5 за снятие',
    'Без платы за выпуск и обслуживание карты; 0% комиссия за конвертацию (по официальному сайту); ATM-снятия: S$400/мес бесплатно для Сингапура, далее 2% (Таиланд: THB 50 000/мес; Австралия: A$1 500/мес)');
  if (r.ratingsCount !== 55025) throw new Error('youtrip.ratingsCount unexpected');
  r.ratingsCount = 55060;
  if (r.minRequirements !== null) throw new Error('youtrip.minRequirements unexpected');
  r.minRequirements = 'iOS 13.0+';
  r.verificationNotes = 'Контроль 02.11.2026: проверены сайт you.co/sg, вы­грузка you.co/my (waitlist) и App Store (страница витрины SG + iTunes Lookup API). Подтверждены: разработчик You Technologies Group (Singapore) Pte Ltd, запуск 2018, языки english/malay/thai (langs API: EN,MS,TH), рейтинг 4.78 и 55 060 оценок (SG, обновлено с 55 025), версия 4.70.0 (31.10.2026), iOS 13.0+, «millions of users». Исправлено: regions и описания — сервис теперь работает в Сингапуре, Таиланде и Австралии (в записи было «только для резидентов Сингапура»); ATM-тариф устарел — теперь 2% сверх бесплатного лимита вместо S$5 за снятие; убрано не подтверждаемое текущим сайтом уточнение про 0,8-1% свыше S$5 000/мес. Сомнительно: актуальные T&C по FX-комиссии свыше лимита не проверялись (на сайте маркетинговое «zero FX fees»); оценка «2-4 млн пользователей по обзорам 2026» не перепроверена; закрытость кода — по отсутствию публичных репозиториев.';
}

/* ---------- Bayad ---------- */
{
  const r = bySlug.get('bayad');
  r.verificationNotes = 'Схема проверена 02.11.2026 (поля, типы, enum, features — в норме); веб не проверялся. Сомнительно: рейтинг App Store 2.42/507 и версия 2.3.0 не перепроверены; упомянутая в описании Huawei AppGallery не отражена в platforms (в схеме нет такого значения); статус active подтверждается косвенно (yearLatestRelease 2026) без обращения к стору.';
}

/* ---------- PayMongo ---------- */
{
  const r = bySlug.get('paymongo');
  r.verificationNotes = 'Схема проверена 02.11.2026 (поля, типы, enum, features — в норме); веб не проверялся. Сомнительно: платный тариф ~349 PHP/мес и смешение валют в priceDetails («$0/мес» у филиппинского продукта) не перепроверены по paymongo.com/pricing; классификация freemium при чисто транзакционной модели спорна; feature invoicing не подтверждена источником в этой сессии; закрытость кода — по отсутствию публичных репозиториев и упоминаний.';
}

/* ---------- Xendit ---------- */
{
  const r = bySlug.get('xendit');
  r.verificationNotes = 'Схема проверена 02.11.2026 (поля, типы, enum, features — в норме); веб не проверялся. Сомнительно: комиссии «~3,2% + 10 PHP» и выплаты $1/$5 не перепроверены; классификация freemium (нет фиксированных тарифов, только per-transaction) спорна; pricingUrl не заполнен, хотя у Xendit есть публичная страница цен; закрытость кода — по отсутствию публичных репозиториев и упоминаний.';
}

/* ---------- Midtrans ---------- */
{
  const r = bySlug.get('midtrans');
  r.verificationNotes = 'Схема проверена 02.11.2026 (поля, типы, enum, features — в норме); веб не проверялся. Сомнительно: невнятная скобка в priceDetails «(кроме QRIS/GoPay — без учёта НДС)» и комиссия GoPay/ShopeePay 0,7% не перепроверены по midtrans.com/pricing; классификация freemia спорна; «свыше 1 млн онлайн-бизнесов» — заявление компании без независимой проверки; закрытость кода — по отсутствию публичных репозиториев и упоминаний.';
}

/* ---------- StashAway ---------- */
{
  const r = bySlug.get('stashaway');
  replaceIn(r, 'descriptionShort',
    'Поддерживает инвестирование пенсионных денег CPF и SRS, а также сберегательные цели.',
    'Поддерживает инвестирование пенсионных денег SRS, а также сберегательные цели; есть DIY-портфели из отобранных платформой ETF (ETF Explorer).');
  replaceIn(r, 'descriptionLong',
    'Доступно инвестирование пенсионных счетов CPF и SRS, есть инструменты для экспатов и работает в Малайзии (где, по данным компании, свыше 100 000 клиентов) и на других рынках. AUM оценивается наблюдателями в десятки миллиардов сингапурских долларов (S$20+ млрд в 2025 году); компания прибыльна лишь частично (сингапурский бизнес прибыльный с 2026 года).',
    'Доступно инвестирование пенсионных денег SRS (инвестирование CPF-накоплений платформа не предлагала); есть DIY-режим ETF Explorer (70+ отобранных ETF, $1 за ордер, без ежемесячной комиссии) и денежные портфели Simple/Simple Plus (0,15%/0,2% годовых). Работает в Сингапуре, Малайзии, Таиланде, Гонконге и ОАЭ — лицензии MAS, SC Malaysia, DFSA (Дубай), SEC Таиланда и SFC Hong Kong.');
  replaceIn(r, 'descriptionLong',
    'в отличие от брокеров, выбор инструментов здесь за робо-эдвайзером.',
    'в отличие от брокеров, отдельными акциями торговать нельзя — доступ только к ETF и готовым портфелям.');
  if (JSON.stringify(r.regions) !== JSON.stringify(['Сингапур', 'Малайзия'])) throw new Error('stashaway.regions unexpected');
  r.regions = ['Сингапур', 'Малайзия', 'Таиланд', 'Гонконг', 'ОАЭ'];
  replaceIn(r, 'priceDetails',
    '0,8%-0,2% годовых от активов под управлением (ниже ставка для больших сумм); минимум для старта отсутствует',
    'Инвест-портфели 0,8%→0,2% годовых от AUM (уровнями по сумме); Simple 0,15% / Simple Plus 0,2% годовых; ETF Explorer $1 за ордер (+0,09% для SGX-ETF), без ежемесячной платы; минимум для старта отсутствует');
  if (JSON.stringify(r.supportChannels) !== JSON.stringify(['email'])) throw new Error('stashaway.supportChannels unexpected');
  r.supportChannels = ['email', 'chat', 'phone'];
  if (r.minRequirements !== null) throw new Error('stashaway.minRequirements unexpected');
  r.minRequirements = 'iOS 15.5+';
  r.verificationNotes = 'Контроль 02.11.2026: проверены сайт stashaway.sg со страницей /pricing и App Store (страница витрины SG + iTunes Lookup API). Подтверждены: Asia Wealth Platform Pte Ltd, лицензия MAS CMS100604, комиссия 0,8%→0,2% годовых уровнями, Simple 0,15%/Simple Plus 0,2%, ETF Explorer $1/ордер +0,09% SGX без ежемесячной платы, минимум отсутствует, рынки Сингапур/Малайзия/Таиланд/Гонконг/ОАЭ, SRS без CPF, iOS 15.5+, рейтинг 4.3 и 997 оценок (совпало с записью), версия 22.1148.0 (28.10.2026, совпало). Исправлено: убран CPF (платформа его не предлагала — сайт CPF не упоминает, обзор GrowBeanSprout 01.2025), убраны непроверяемые заявления об AUM S$20+ млрд и «прибыльности с 2026», добавлен DIY ETF Explorer (прежняя формулировка «выбор за робо-эдвайзером» устарела), regions расширены, supportChannels (+телефон, +чат WhatsApp/Messenger), minRequirements. Сомнительно: pricingModel «subscription» — фактически плата в % от AUM годовых, точного значения в схеме нет; заявленный в старой записи «100% возврат trailer-комиссий» удалён как не подтверждённый в этой сессии; userScale 100k-1M не перепроверен; закрытость кода — по отсутствию публичных репозиториев и упоминаний.';
}

/* ---------- Syfe ---------- */
{
  const r = bySlug.get('syfe');
  r.verificationNotes = 'Схема проверена 02.11.2026 (поля, типы, enum, features — в норме); веб не проверялся. Сомнительно: pricingModel «subscription» — фактически комиссия 0,35-0,65% годовых от AUM, точного значения в схеме нет; «400 000+ пользователей» и «S$20+ млрд AUM» не перепроверены; версия 17.8.0 и год последнего релиза не перепроверены.';
}

/* ---------- Endowus ---------- */
{
  const r = bySlug.get('endowus');
  r.verificationNotes = 'Схема проверена 02.11.2026 (поля, типы, enum, features — в норме); веб не проверялся. Сомнительно: yearCreated 2017 — это год основания компании; платформа могла запуститься позже (2018-2019), не перепроверено; тарифы «0,40% CPF/SRS, ~0,15-0,60% денежные» и рейтинг 4.74/2160 не перепроверены; закрытость кода — по отсутствию публичных репозиториев и упоминаний.';
}

/* ---------- Ajaib ---------- */
{
  const r = bySlug.get('ajaib');
  r.verificationNotes = 'Схема проверена 02.11.2026 (поля, типы, enum, features — в норме); веб не проверялся. Сомнительно: userScale >10M основан на 10M+ загрузок Google Play — загрузки не равны числу пользователей; рейтинг GP 4.0/164 000 и версия 2.109.1 не перепроверены; перечисленные юрлица-операторы (PT Ajaib Sekuritas Asia и др.) не перепроверены.';
}

/* ---------- Bibit ---------- */
{
  const r = bySlug.get('bibit');
  r.verificationNotes = 'Схема проверена 02.11.2026 (поля, типы, enum, features — в норме); веб не проверялся. Сомнительно: «1,17 млн+ инвесторов к концу 2024» и userScale 1M-10M не перепроверены; googlePlayRating=null при заполненном рейтинге App Store — счётчик оценок (80 146) вероятно тоже из App Store, источник не ясен; версия 4.71.2 не перепроверена.';
}

fs.writeFileSync(PATH, JSON.stringify(batch, null, 2) + '\n', 'utf8');
console.log('OK: all patches applied, file written');
