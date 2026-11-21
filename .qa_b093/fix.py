# -*- coding: utf-8 -*-
import json

PATH = 'data/apps/batch-b093.json'
data = json.load(open(PATH, encoding='utf-8'))
by_slug = {r['slug']: r for r in data}

changes = []

def setv(rec, key, val, why):
    old = rec.get(key)
    if old != val:
        rec[key] = val
        changes.append("%s.%s: %r -> %r (%s)" % (rec['slug'], key, old, val, why))

# 1) Категория: 'payroll' нет в allowedValues criteria.json; ближайшее допустимое значение
for r in data:
    setv(r, 'category', 'business-accounting', 'payroll отсутствует в allowedValues criteria.json')

# 2) dataMonetization: 'no'/'data-sharing' требуют явного заявления — не найдено
setv(by_slug['bento'], 'dataMonetization', 'unknown', 'нет явного заявления')
setv(by_slug['paidhr'], 'dataMonetization', 'unknown', 'нет явного заявления')
setv(by_slug['zenhr'], 'dataMonetization', 'unknown', 'политика недоступна, утверждение не подтверждено')

# 3) ZenHR: SOC 2 официально заявлен (ноя 2023)
setv(by_slug['zenhr'], 'certifications', ['SOC 2'], 'официальное заявление ZenHR')

# 4) SmartHCM: год релиза подтверждён Google Play (обновлено 30.06.2026)
setv(by_slug['smarthcm'], 'yearLatestRelease', 2026, 'Google Play: SmartHCM Mobile обновлено 30.06.2026')

# 5) Yomly: опечатки
dl = by_slug['yomly']['descriptionLong']
if 'в ОАЭ иGCC' in dl:
    by_slug['yomly']['descriptionLong'] = dl.replace('в ОАЭ иGCC', 'в ОАЭ и GCC').replace('up to AED 30 млн', 'до AED 30 млн')
    changes.append('yomly.descriptionLong: опечатки исправлены')

# 6) Employment Hero: по официальной странице тарифов (проверена 01.11.2026)
eh = by_slug['employment-hero']
setv(eh, 'pricingModel', 'subscription', 'на странице тарифов нет бесплатного плана, минимум 10 пользователей')
setv(eh, 'priceDetails',
     'HR Essentials A$10; HR Engage A$14 за сотрудника/мес (минимум 10 пользователей); HR Elite и Employment Unlimited — по запросу; '
     'Payroll A$10 за сотрудника/мес; Managed Payroll A$20 за сотрудника/мес (минимум A$400/мес); '
     'надстройки: Rostering & Time and Attendance A$4, Chat A$2, HR Advisory A$14, LMS Plus A$17 и др.',
     'официальная страница pricing, ноя 2026')
setv(eh, 'pricingUrl', 'https://employmenthero.com/pricing/', 'канонический URL, /au/pricing редиректит сюда')
old = 'Модель — подписка per active employee per month с бесплатным базовым HR-планом и платными надстройками.'
new = 'Модель — подписка per employee per month с минимумом 10 пользователей; бесплатного базового HR-плана на текущей странице тарифов нет.'
assert old in eh['descriptionLong'], 'EH sentence 1 not found'
eh['descriptionLong'] = eh['descriptionLong'].replace(old, new)
old2 = 'движок KeyPay, купленный в 2022 году за раунд $181M AUD'
new2 = 'движок KeyPay, купленный в 2022 году (сделка ~A$181 млн)'
assert old2 in eh['descriptionLong'], 'EH sentence 2 not found'
eh['descriptionLong'] = eh['descriptionLong'].replace(old2, new2)
changes.append('employment-hero.descriptionLong: бесплатный план и KeyPay исправлены')

# 7) verificationNotes для всех 12 записей
notes = {
'bento': "Проверено по вебу (11.2026): остановка операций фев 2025, кризис руководства, расследования LIRS/EFCC, признаков перезапуска к середине 2026 нет (TechCabal, Techpoint Africa, TechEconomy) — status=discontinued подтверждён; «выросла из Verifi» подтверждено (Verifi осн. 2016, ребрендинг в Bento). Исправлено: category payroll→business-accounting (payroll нет в enum схемы), dataMonetization no→unknown (явного заявления не найдено). Сомнительно: yearLatestRelease=2024 (обновление приложения не перепроверено), userScale 10k-100k без источника, рейтинги null при существующих приложениях в сторах; сайт bento.africa отвечает 451 (геоблокировка или отключение).",
'paidhr': "Исправлено: category payroll→business-accounting (payroll нет в enum схемы), dataMonetization no→unknown (явного заявления не найдено). Сайт paidhr.com не ответил из моей сети (curl 000) — живость не подтверждена. Глубокая веб-проверка не проводилась: рейтинги 4.7/4.3, ratingsCount 56, цена ≈$29–49 (сторонние обзоры) и status=active не перепроверены.",
'zenhr': "Проверено по вебу (11.2026): developer подтверждён — продавец в App Store «International Leaders for Software Development» (id1376637090); api=yes подтверждено каталогом APIs.io (~58 OpenAPI-спецификаций); добавлена сертификация SOC 2 (официально заявлена ZenHR с 11.2023). Исправлено: category payroll→business-accounting, dataMonetization data-sharing→unknown (текст политики недоступен — zenhr.com не отвечает из моей сети, вероятно геоблокировка). Сомнительно: тарифы Standard/Professional/Enterprise «по запросу» не перепроверены; userScale 100k-1M без источника.",
'bayzat': "Исправлено: category payroll→business-accounting (payroll нет в enum схемы). Сайт bayzat.com отвечает 200. Сертификации ISO 27001:2022 и SOC 2 Type 2 — заявление вендора из записи, независимо не перепроверены; latestVersion 17.6.1, рейтинги сторов и claims о Bayzat AI/Studio не перепроверены. Глубокая веб-проверка в этом батче не проводилась (выбраны другие записи).",
'menaitech': "Исправлено: category payroll→business-accounting. Точечная веб-проверка (11.2026): старое приложение MenaME-Plus (v3.71, обновление ~02.2024) удалено из Google Play, действует новое MenaME Plus+ (трекеры AppBrain/UpdateStar); сайт menaitech.com отвечает 200 — компания активна, status=active оставлен. Сомнительно: yearLatestRelease=2024 относится к мобильному приложению, свежие релизы веб-платформы 2025–2026 не проверены; latestVersion 3.71, minRequirements и рейтинги не перепроверены.",
'yomly': "Исправлено: category payroll→business-accounting; опечатки в описании («в ОАЭ иGCC»→«в ОАЭ и GCC», «up to»→«до»). Сайт yomly.com отвечает 200. Сомнительно: appStoreRating/googlePlayRating null при наличии приложений в сторах — значения не установлены; yearCreated 2018 (EmiratesHR) не перепроверен; claim о финансировании до AED 30 млн — заявление компании. Глубокая веб-проверка не проводилась.",
'jisr': "Исправлено: category payroll→business-accounting (payroll нет в enum схемы). Сайт jisr.net и pricingUrl /en/pricing отвечают 200 (редирект на /ar); содержимое страницы тарифов не разбирал. Сомнительно: цены «от ~10–18 SAR» — сторонние обзоры; заявленные 5000+ компаний/500 тыс. сотрудников, рейтинги 4.6/4.7 и ratingsCount 41400 не перепроверены. Глубокая веб-проверка не проводилась.",
'gulfhr': "Исправлено: category payroll→business-accounting (payroll нет в enum схемы). Сайт gulfhr.ae отвечает 200. Сомнительно: цены (~$15,000/польз./год; ~AED 40–70/сотрудник/мес) — из сторонних каталогов, вендором не подтверждены; latestVersion 2.6.9, yearCreated 2003 и languages (только english) не перепроверены. Глубокая веб-проверка не проводилась.",
'smarthcm': "Исправлено: category payroll→business-accounting; yearLatestRelease null→2026 (Google Play: SmartHCM Mobile обновлено 30.06.2026; v3.0.0 вышла 27.09.2025, далее обновления). Сомнительно: latestVersion 3.0.4 — нумерация не сверена со стором; цены (~$50/польз./мес, установка от $1,000) — сторонние каталоги; developerCountry «Пакистан» (штаб Карачи по описанию) не перепроверен. Глубокая веб-проверка не проводилась.",
'employment-hero': "Проверено по вебу (11.2026): официальная страница employmenthero.com/pricing — HR Essentials A$10, HR Engage A$14 (мин. 10 пользователей), Payroll A$10/сотрудник/мес, Managed Payroll A$20 (мин. A$400/мес), бесплатного плана нет → pricingModel freemium→subscription, priceDetails переписаны по официальным данным; покупка KeyPay подтверждена (анонс 18.02.2022, ~A$181 млн, TechNode Global) — «за раунд $181M» исправлено; pricingUrl заменён на канонический (редирект с /au/pricing). Сомнительно: рейтинги Android 2.9/iOS 4.5, claims $200M ARR и 300k+ бизнесов (02.2025) не перепроверены.",
'tanda': "Исправлено: category payroll→business-accounting (payroll нет в enum схемы). tanda.co отвечает 301 на www.tanda.com.au — домен актуален. Страница тарифов tanda.com.au/pricing не открылась из моей сети (curl 000, вероятная блокировка ботов) — цена All-in-One $12.80+GST не перепроверена. Сомнительно: рейтинги 4.7/4.11, latestVersion 3.38 и regions не перепроверены. Глубокая веб-проверка не проводилась.",
'ipayroll': "Исправлено: category payroll→business-accounting (payroll нет в enum схемы). Сайт ipayroll.co.nz отвечает 200. Сомнительно: status=active на 2026, цены «по запросу», связь с CloudPayroll (Австралия) и yearCreated 2001 не перепроверены; рейтинги null. Глубокая веб-проверка не проводилась.",
}
for slug, note in notes.items():
    setv(by_slug[slug], 'verificationNotes', note, 'контроль батча')

with open(PATH, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write('\n')

print('Changes applied: %d' % len(changes))
for c in changes:
    print(' *', c)
