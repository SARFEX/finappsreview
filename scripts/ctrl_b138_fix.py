# -*- coding: utf-8 -*-
# Controller fixes for batch-b138. Run: python -I scripts/ctrl_b138_fix.py
import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

PATH = "D:/Projects/finance-apps-directory/data/apps/batch-b138.json"
with open(PATH, encoding="utf-8") as f:
    batch = json.load(f)

by_slug = {r["slug"]: r for r in batch}
changed = []

def setr(slug, field, value, why):
    r = by_slug[slug]
    old = r.get(field)
    r[field] = value
    changed.append(f"{slug}.{field}: {old!r} -> {value!r} ({why})")

# ---------- Cowrywise: verified vs cowrywise.com, Google Play, App Store NG ----------
setr("cowrywise", "developer", "Cowrywise Financial Technology Limited",
     "официальный сайт (СЕК-лицензии #1940/#3005, офис Лагос); в сторах продавец CowryWise Inc")
setr("cowrywise", "yearCreated", 2017, "основана в 2017 (публичные источники); было 2016")
setr("cowrywise", "yearLatestRelease", 2026, "iOS v8.24.2 от 21.10.2026; GP обновлено 07.07.2026")
setr("cowrywise", "latestVersion", "8.24.2", "iOS App Store (NG), 21.10.2026")
setr("cowrywise", "minRequirements", "iOS 15+ (по данным App Store)", "minimumOsVersion=15.0")
setr("cowrywise", "supportChannels", ["email", "chat", "phone", "social-media"],
     "GP: поддержка в приложении, по телефону, email, Facebook/Instagram/Twitter")
setr("cowrywise", "dataMonetization", "no", "GP Data safety: 'No data shared with third parties'")
setr("cowrywise", "appStoreRating", 4.52, "App Store NG: 4.52 из 40016 оценок (на 02.11.2026)")
by_slug["cowrywise"]["descriptionShort"] = (
    "Нигерийская платформа сбережений и инвестиций: автоматические накопления под цели "
    "(от ₦1 000) и доступ к паевым фондам от партнёрских управляющих компаний. "
    "Также предлагает доли акций нигерийских компаний и продукт Sprout для размещения средств бизнеса.")
by_slug["cowrywise"]["priceDetails"] = (
    "Регистрация бесплатна; комиссии за управление фондами удерживаются косвенно (размер не публикуется); "
    "автосбережения от ₦1 000")
changed.append("cowrywise.descriptionShort/priceDetails: 'от ₦100' -> 'от ₦1 000' "
               "(текущее описание в App Store; ₦100 на официальных страницах не найдено)")
by_slug["cowrywise"]["verificationNotes"] = (
    "Контролёр 02.11.2026: сверено с cowrywise.com (SEC-лицензии #1940/#3005, Embed API, Sprout, офис в Лагосе), "
    "Google Play (1M+ загрузок, обновление 07.2026, «данные не передаются третьим лицам», поддержка телефон/email/соцсети) "
    "и App Store NG (v8.24.2 от 21.10.2026, 4.52 при 40016 оценках, iOS 15+). "
    "yearCreated 2016→2017 по публичным источникам; «от ₦100» не подтверждено текущими официальными страницами, заменено на ₦1 000 (App Store). "
    "Сомнительно: GP-рейтинг 4.6 и 103000 оценок не перепроверены (JS-витрина); в сторах продавец «CowryWise Inc» (Делавэр, США).")

# ---------- Ndovu: verified vs ndovu.co/pricing, Google Play, App Store KE ----------
setr("ndovu", "developer", "Ndovu Wealth Limited",
     "юридическое лицо с сайта ndovu.co/pricing; в сторах продавец Ndovu Inc")
setr("ndovu", "platforms", ["web", "android", "ios"], "сайт заявляет веб-версию app.ndovu.co")
setr("ndovu", "yearLatestRelease", 2026, "iOS v4.1.0 от 26.10.2026; GP обновлено 22.06.2026")
setr("ndovu", "latestVersion", "4.1.0", "iOS App Store (KE), 26.10.2026")
setr("ndovu", "appStoreRating", 3.49, "App Store KE: 3.49 из 61 оценки (на 02.11.2026)")
setr("ndovu", "minRequirements", "iOS 16+ (по данным App Store)", "minimumOsVersion=16.0")
setr("ndovu", "supportChannels", ["email", "phone", "social-media"],
     "GP: WhatsApp, Telegram, телефон, support@ndovu.co")
setr("ndovu", "dataMonetization", "no", "GP Data safety: 'No data shared with third parties'")
by_slug["ndovu"]["descriptionShort"] = (
    "Кенийское приложение микроинвестиций: доступ к глобальным ETF, дробным акциям США, денежным фондам и облигациям "
    "от небольших сумм (депозит от $5; минимальная сумма инвестиций по таблице тарифов — KES 5 000). "
    "Регулируется Управлением по рынкам капитала Кении (CMA).")
by_slug["ndovu"]["priceDetails"] = (
    "Basic — бесплатно (комиссия 4,5% на глобальные фонды); Standard — 3 000 KES/год (4,0%); "
    "Ultimate — 30 000 KES/год (2,0%); минимальный депозит $5 (Google Play), минимум инвестиций KES 5 000 (таблица тарифов)")
changed.append("ndovu.descriptionShort/priceDetails: добавлен минимальный депозит $5 из Google Play; "
               "KES 5 000 оставлен по таблице тарифов (противоречие источников помечено)")
by_slug["ndovu"]["verificationNotes"] = (
    "Контролёр 02.11.2026: тарифы сверены с ndovu.co/pricing (Basic 4,5% / Standard 3 000 KES+4,0% / Ultimate 30 000 KES+2,0%), "
    "Google Play (100K+ загрузок, минимальный депозит $5, поддержка WhatsApp/Telegram/телефон/email) "
    "и App Store KE (v4.1.0 от 26.10.2026, 3.49 при 61 оценке, iOS 16+). "
    "Добавлена платформа web (app.ndovu.co заявлена на сайте; JS-приложение, работоспособность подтверждается сайтом, не тестировалась). "
    "Сомнительно: расхождение минимумов ($5 депозит vs KES 5 000 в таблице тарифов) оставлено с двумя источниками; "
    "в сторах продавец «Ndovu Inc» (Делавэр, США) при операционной компании в Кении.")

# ---------- Rain: verified vs rain.com (llms.txt, fee pages), Google Play, App Store ----------
setr("rain", "developer", "Rain Management W.L.L.",
     "продавец в сторах и юрлицо по сайту; материнская компания Rain Financial, Inc.")
setr("rain", "yearLatestRelease", 2026, "iOS v3.19.1 от 27.10.2026")
setr("rain", "latestVersion", "3.19.1", "iOS App Store, 27.10.2026")
setr("rain", "languages", ["english", "arabic", "turkish"], "сайт и справочный центр: en/ar/tr")
setr("rain", "regions", ["Ближний Восток", "Персидский залив", "Турция"],
     "Google Play: 'Middle East and Turkey'; локали bh/ae/sa/kw/om/qa/tr")
setr("rain", "dataExport", "yes", "справочный центр: выгрузка отчёта по истории транзакций")
setr("rain", "supportChannels", ["chat", "email", "phone", "help-center"],
     "GP: 24/7 по телефону, в живом чате и по email; справочный центр rain.com/support")
setr("rain", "minRequirements", "iOS 17.5+ (по данным App Store)", "minimumOsVersion=17.5")
by_slug["rain"]["priceDetails"] = (
    "Приложение бесплатно; ордерная книга Rain Pro — 0% maker / 0,05% taker; покупка/продажа/обмен — цена источника + 0,5%; "
    "локальные фиатные выводы (Бахрейн, ОАЭ) — без сборов Rain, международные — фикс. сборы (USD 15, SAR 50, AED 50, KWD 5, OMR 5)")
changed.append("rain.priceDetails/descriptionLong: убраны неподтверждённые '~1,5% за банковский перевод, ~4% за карты', "
               "внесены проверенные сборы за международные выводы (страницы 'Our fees', 'Rain Pro fee structure')")
by_slug["rain"]["descriptionLong"] = (
    "Rain — криптобиржа со штаб-квартирой в Бахрейне, основанная в 2017 году. В 2019-м она первой на Ближнем Востоке "
    "получила лицензию Crypto-Asset Module от Центрального банка Бахрейна; также работает в ОАЭ (лицензии ADGM и VARA). "
    "Пользователям доступны ордерный трейдинг Rain Pro, мгновенная покупка/продажа, обмен и банковские переводы.\n"
    "Комиссии: 0% maker и 0,05% taker на ордерной книге Rain Pro; покупка, продажа и обмен — цена источника плюс 0,5%; "
    "локальные фиатные выводы в Бахрейне и ОАЭ — без сборов Rain, международные — фиксированные банковские сборы "
    "(USD 15, SAR 50, AED 50, KWD 5, OMR 5); депозиты бесплатны. Приложение ориентировано на частных инвесторов "
    "Ближнего Востока и Турции: в App Store (витрина ОАЭ) 4,6 при ~1,5 тыс. оценок. "
    "Доступность ограничена поддерживаемыми странами региона.")
by_slug["rain"]["verificationNotes"] = (
    "Контролёр 02.11.2026: rain.com — официальный сайт (подтверждено llms.txt и карточкой Google Play; сайт в записи верен). "
    "Лицензии CBB Cat.3 с 2019, ADGM 2023, VARA Dubai — по сайту. Комиссии сверены со страницами «Our fees» и "
    "«Rain Pro fee structure»: 0% maker/0,05% taker, +0,5% к цене источника, фиксированные сборы за международные выводы; "
    "заявленные ранее «~1,5% за банковский перевод и ~4% за карты» не подтверждены и убраны. "
    "Добавлены Турция (регионы/язык turkish), dataExport, поддержка, iOS 17.5+, v3.19.1 (27.10.2026). "
    "Сомнительно: партнёрство с Kraken, объём $12 млрд и GP 4.4/~7,9 тыс. оценок не перепроверены (JS-витрина Google Play).")

# ---------- CoinMENA: typo fix only ----------
r = by_slug["coinmena"]
old = r["descriptionLong"]
if "plateforme" in old:
    r["descriptionLong"] = old.replace("plateforme ориентирована", "платформа ориентирована")
    changed.append("coinmena.descriptionLong: опечатка 'plateforme' -> 'платформа'")
by_slug["coinmena"]["verificationNotes"] = (
    "Контролёр 02.11.2026: исправлена опечатка «plateforme»→«платформа» в описании. "
    "Сквозная веб-проверка не проводилась; сомнительно: «девять фиатных валют» и база ~250 000 пользователей не перепроверены.")

# ---------- Franc, Yellow Card: doubt markers only ----------
by_slug["franc"]["verificationNotes"] = (
    "Контролёр 02.11.2026: сквозная веб-проверка не проводилась (только проверка схемы). "
    "Сомнительно: integrations=[Paymenow] не подтверждено официальными источниками.")
by_slug["yellow-card"]["verificationNotes"] = (
    "Контролёр 02.11.2026: сквозная веб-проверка не проводилась (только проверка схемы). "
    "Сомнительно: закрытие веб-версии в августе 2025 и рейтинги не перепроверены; "
    "developerCountry США — по юрлицу Yellow Card Financial, Inc., операции в Африке.")

with open(PATH, "w", encoding="utf-8") as f:
    json.dump(batch, f, ensure_ascii=False, indent=2)
    f.write("\n")

print(f"Applied {len(changed)} changes:")
for c in changed:
    print(" -", c)
