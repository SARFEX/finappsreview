# -*- coding: utf-8 -*-
import json

BASE = r"D:\Projects\finance-apps-directory"
PATH = BASE + r"\data\apps\batch-b157.json"

with open(PATH, encoding="utf-8") as f:
    apps = json.load(f)

by_slug = {a["slug"]: a for a in apps}

def replace_text(slug, field, old, new):
    app = by_slug[slug]
    if old not in app[field]:
        raise SystemExit("ANCHOR NOT FOUND in %s.%s: %r" % (slug, field, old[:60]))
    app[field] = app[field].replace(old, new)

changed = {s: [] for s in by_slug}

def setf(slug, field, value, why):
    app = by_slug[slug]
    old = app.get(field)
    if old != value:
        app[field] = value
        changed[slug].append("%s: %r -> %r" % (field, old, value))

# ---------- rescribe ----------
setf("rescribe", "platforms", ["ios", "ipados", "android", "web"], "universal app")
setf("rescribe", "regions", ["глобально (банковские подключения — США и Канада)"], "site")
replace_text(
    "rescribe", "descriptionLong",
    "банковская поддержка ограничена отдельными странами",
    "банковские подключения пока доступны для банков США и Канады",
)
setf("rescribe", "verificationNotes",
     "Веб-проверка (11.2026): сайт rescribe.io — ReScribe, Inc., iOS/Android/web, каталог 2300+ сервисов, банковские подключения для США и Канады, «No ads, ever»; iTunes Search API — seller Rescribe, Inc., releaseDate 2020-04-24 (подтверждает yearCreated 2020), версия 7.1.0 от 2026-10-10, рейтинг 4.11 при 9 оценках, min iOS 16.4 — всё совпало. Исправлено: regions уточнены (США и Канада), добавлен ipados (универсальное приложение iPad). Сомнительно: платные тарифы не найдены (pricingModel остаётся unknown); rsmail.ai и голосовой ввод не перепроверены; googlePlayRating не проверялся.",
     "notes")

# ---------- subsee ----------
setf("subsee", "platforms", ["ios", "ipados", "macos"], "Designed for iPad")
setf("subsee", "deviceSync", "yes", "iCloud sync confirmed")
setf("subsee", "dataStorage", "local", "iCloud of user, per record convention")
setf("subsee", "latestVersion", "3.1.16.261010", "App Store version field")
setf("subsee", "priceDetails",
     "Бесплатно; встроенные покупки: Unlimited Subscriptions $8.99 разово; Premium-пакеты $2.99–$19.99; Premium-подписка с пробным периодом $0.99",
     "App Store IAP list")
setf("subsee", "minRequirements", "iOS/iPadOS 14.0+; macOS 11.0+ (Mac с Apple Silicon)", "site + App Store")
setf("subsee", "languages",
     ["english", "arabic", "français", "deutsch", "magyar", "italiano", "日本語", "polski",
      "português", "русский", "中文", "español", "türkçe", "українська", "tiếng việt"],
     "official site list of 15 languages")
replace_text(
    "subsee", "descriptionShort",
    "для экосистемы Apple (iPhone, iPad, Mac, Apple Watch)",
    "для экосистемы Apple (iPhone, iPad, Mac)",
)
replace_text(
    "subsee", "descriptionLong",
    "Доступно бесплатно со встроенными покупками (конкретные цены не публикуются); версия для Android анонсирована. Детали хранения (локально или в облаке) и экспорта данных на сайте не раскрыты. Разработчик — Tabee Networking Limited (Гонконг).",
    "Доступно бесплатно со встроенными покупками (Unlimited Subscriptions $8.99 разово; Premium-пакеты $2.99–$19.99; Premium-подписка с пробным периодом $0.99); Android значится в планах, но не выпущен. Данные синхронизируются через iCloud пользователя — подтверждается release notes приложения («Fixed iCloud Sync for iPads»); отдельный экспорт данных не заявлен. Разработчик — Tabee Networking Limited.",
)
setf("subsee", "verificationNotes",
     "Веб-проверка (11.2026): сайт subsee.app и страница App Store US. Исправлено: добавлен ipados («Designed for iPad», iPadOS 14+); languages приведены к официальному списку сайта (15 языков, включая arabic и vietnamese вместо ελληνικά/suomi); deviceSync unknown→yes и dataStorage unknown→local (release notes: «Fixed iCloud Sync for iPads»); priceDetails дополнены реальными IAP; latestVersion уточнена по стору (3.1.16.261010); из описания убран Apple Watch (не подтверждён). Совпало: seller Tabee Networking Limited, releaseDate 2020-03-07 (yearCreated 2020), рейтинг 4.42/117, 5+ лет в сторе. Сомнительно: multiCurrency официально не заявлена (косвенно — отзыв про выбор валюты), оставлена; страна разработчика (Гонконг) не перепроверена.",
     "notes")

# ---------- outlayr ----------
setf("outlayr", "dataMonetization", "no", "site: no ads, data never sold")
setf("outlayr", "appStoreRating", 5.0, "iTunes lookup")
setf("outlayr", "ratingsCount", 1, "iTunes lookup")
replace_text(
    "outlayr", "descriptionLong",
    "Продукт вышел в конце октября 2026 года и пока не имеет пользовательских оценок",
    "Продукт вышел 29 октября 2026 года и имеет единичные оценки (1 оценка в сторе США на 03.11.2026)",
)
setf("outlayr", "verificationNotes",
     "Веб-проверка (11.2026): tryoutlayr.com — «made by danestves LLC», iPhone (iOS 18+) и Android, Free $0 (20 захватов/30 дней), Pro $7.99/мес, $49.99/год, lifetime $129.99, 165 валют, импорт банковских CSV — всё совпало с записью; GitHub danestves/outlayr существует, лицензия GPL-3.0 (backend — AGPL-3.0), «Local-first, built with Expo and Convex»; iTunes Search API — releaseDate 2026-10-29 (подтверждает год выпуска), версия 1.8.0 от 2026-11-01, min iOS 18.0. Исправлено: dataMonetization unknown→no («без рекламы», «Your data is never sold»), appStoreRating 5.0 и ratingsCount 1 (появилась первая оценка). Сомнительно: в поле license указана только GPL-3.0, серверный код — AGPL-3.0.",
     "notes")

# ---------- winnowed ----------
setf("winnowed", "dataExport", "partly", "only PDF report confirmed")
setf("winnowed", "verificationNotes",
     "Исправлено: dataExport yes→partly — по описанию подтверждён только экспорт PDF-отчёта из истории решений, полного экспорта данных не заявлено (по критерию схемы экспорт только отчётов = partly). Схемная проверка пройдена; веб-проверка не проводилась. Сомнительно: minRequirements iOS 27.0+ при выпуске в мае 2026 — вероятно, требование текущей версии 2.2, не перепроверено.",
     "notes")

# ---------- schema-only-checked records: notes ----------
setf("subless", "verificationNotes",
     "Схемная проверка пройдена (поля, типы, enum'ы, features, platforms валидны). Веб-проверка не проводилась (выбраны другие записи). Сомнительно: рейтинг 5.0 при 2 оценках — нерепрезентативен; детали AI-импорта и 12 языков не перепроверены.",
     "notes")
setf("subwatch", "verificationNotes",
     "Схемная проверка пройдена. Веб-проверка не проводилась. Сомнительно: рейтинг 5.0 при 2 оценках; заявление об отсутствии рекламных SDK и аналитики не перепверено по политике конфиденциальности.",
     "notes")
setf("submanager", "verificationNotes",
     "Схемная проверка пройдена. status=discontinued согласован: последний релиз 07.2023, более двух лет без обновлений на 11.2026. deviceSync оставлен unknown — iCloud-синхронизация упоминается только в сторонних обзорах, официального подтверждения нет; монетизация ads согласована с AdMob в integrations.",
     "notes")
setf("managesubs", "verificationNotes",
     "Схемная проверка пройдена. Веб-проверка не проводилась. Сомнительно: minRequirements iOS 26.0+ (правдоподобно для 2026, но не перепроверено); цена ManageSubs Pro не публикуется — проверяемо только в сторе.",
     "notes")
setf("subtrack", "verificationNotes",
     "Схемная проверка пройдена. Веб-проверка не проводилась. Сомнительно: userScale 10k-100k при 192 оценках в сторе США — верхняя граница не подтверждена источником.",
     "notes")
setf("subsmind", "verificationNotes",
     "Схемная проверка пройдена. Веб-проверка не проводилась. Сомнительно: minRequirements iOS 26.0+ при выпуске в июле 2025 — вероятно, требование поднято обновлением 2.3; не перепроверено.",
     "notes")
setf("subwise", "verificationNotes",
     "Схемная проверка пройдена. Веб-проверка не проводилась. Сомнительно: рейтинг 5.0 при 5 оценках; детали бесплатного тарифа и хранения разработчик не раскрывает — deviceSync/dataStorage корректно unknown.",
     "notes")
setf("postpone", "verificationNotes",
     "Схемная проверка пройдена. Веб-проверка не проводилась. Сомнительно: имя в App Store — Postpone, сайт — postpwn.com (расхождение отражено в описании); developerCountry не определён; model free+ads согласована с dataMonetization=ads.",
     "notes")

with open(PATH, "w", encoding="utf-8", newline="") as f:
    json.dump(apps, f, ensure_ascii=False, indent=2)
    f.write("\n")

for slug, ch in changed.items():
    if ch:
        print(slug)
        for c in ch:
            print("   ", c)
print("done")
