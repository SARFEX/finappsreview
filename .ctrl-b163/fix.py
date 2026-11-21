# -*- coding: utf-8 -*-
import json

PATH = r"D:\Projects\finance-apps-directory\data\apps\batch-b163.json"

with open(PATH, encoding="utf-8") as f:
    records = json.load(f)

by_slug = {r["slug"]: r for r in records}

def upd(slug, **changes):
    rec = by_slug[slug]
    for k, v in changes.items():
        assert k in rec, f"{slug}: field {k} missing"
        rec[k] = v

LANG_NOTE = "Языки нормализованы к самоназваниям ('deutsch'/'english') по стандарту схемы."

# ---- 1. Taxfix: languages + pricingUrl confirmed via taxfix.de/kosten ----
upd("taxfix",
    languages=["deutsch", "english"],
    pricingUrl="https://taxfix.de/kosten",
    verificationNotes=("Проверены схема, цены и разработчик: Basic от 39,99 € и Expert от 99,99 € подтверждены "
        "страницей taxfix.de/kosten (поиск 03.11.2026); Taxfix SE подтверждён — в 2024 году Taxfix сам приобрёл "
        "TaxScouts, признаков смены владельца нет. " + LANG_NOTE + ". Сомнительно: googlePlayRating 4.7 и "
        "ratingsCount 137000 не перепроверены по стору; e2eEncryption/dataExport/dataMonetization оставлены "
        "unknown — надёжного источника не найдено."))

# ---- 2. SteuerSparErklärung: wrong developer/website fixed (AA/Wolters Kluwer, not Buhl) ----
rec = by_slug["steuersparerklrung"]
rec["slug"] = "steuersparerklaerung"
upd("steuersparerklrung",
    website="https://www.steuertipps.de",
    descriptionShort=("Немецкая классическая программа для подготовки декларации о доходах от Akademische "
        "Arbeitsgemeinschaft (группа Wolters Kluwer) с акцентом на максимизацию вычетов. Выпускается ежегодными "
        "версиями для Windows и macOS, есть приложение для смартфонов и планшетов. Отправка через ELSTER встроена."),
    descriptionLong=("Ежегодная налоговая программа Akademische Arbeitsgemeinschaft Verlagsgesellschaft mbH "
        "(Мангейм, входит в группу Wolters Kluwer): ведёт через декларацию с подсказками по вычетам, включает все "
        "формы и электронную подачу в Finanzamt через ELSTER; в версии 2026 заявлены 3 подачи и встроенный "
        "ИИ-помощник Alma, есть спецверсии (для пенсионеров, самозанятых, учителей) и пробная версия. Ориентирована "
        "на частных налогоплательщиков, которым нужен максимум вычетов, а не чат-интерфейс.\n"
        "Модель — разовая покупка годовой версии: загрузочная версия 2026 (налоговый год 2025) стоит в рознице "
        "порядка 26–40 € (рекомендованная цена выше), спецверсии — до ~104,95 €; существует и подписочный вариант "
        "Flex. Важно: продукт не путать с конкурирующей линейкой WISO Steuer фирмы Buhl Data Service — исторически "
        "она называлась WISO Steuer-Sparbuch / WISO Steuer-SparErklärung; сообщение исходной записи о «переходе на "
        "новый продукт BUHL tax» подтвердить не удалось. Платформы: Windows 8/10/11 и macOS; заявлено приложение "
        "для смартфонов/планшетов (онлайн-версия), полноценная веб-версия не подтверждена."),
    priceDetails=("Загрузочная версия SteuerSparErklärung 2026 — ориентировочно 26–40 € в рознице (рекомендованная "
        "цена выше, зависит от магазина и акций); спецверсии (например, для самозанятых) — до ~104,95 €; включает "
        "3 подачи; есть подписочный вариант Flex"),
    developer="Akademische Arbeitsgemeinschaft Verlagsgesellschaft mbH (группа Wolters Kluwer)",
    latestVersion="SteuerSparErklärung 2026",
    platforms=["windows", "macos", "android", "ios"],
    pricingUrl=None,
    languages=["deutsch"],
    verificationNotes=("Исправлена критическая ошибка разработчика: запись приписывала SteuerSparErklärung компании "
        "Buhl Data Service с сайтом buhl.de, но по данным поиска 03.11.2026 (Amazon, mysoftware.de, steuertipps.de) "
        "продукт принадлежит Akademische Arbeitsgemeinschaft (Wolters Kluwer), а Buhl — конкурент с WISO Steuer "
        "(переименован из WISO Steuer-Sparbuch ~2023). Сайт заменён на steuertipps.de, версия обновлена до 2026 "
        "(релиз 24.11.2025), platforma 'web' убрана как неподтверждённая, slug исправлен (была потеряна буква в "
        "транслитерации). Сомнительно: yearCreated не подтверждён; точные цены гуляют по магазинам; языки и "
        "поддержка кроме немецкого не проверялись."))

# ---- 3. smartsteuer: languages only ----
upd("smartsteuer",
    languages=["deutsch"],
    verificationNotes=("Схема и внутренняя логика записи проверены; модель «подготовка бесплатно, платёж при "
        "подаче» соответствует free-trial. Сомнительно: сертификация TÜV Saarland, упоминание 321 отзывов на "
        "ProvenExpert и принадлежность группе Haufe не перепроверялись по первоисточникам; deviceSync=yes без "
        "источника. " + LANG_NOTE + "."))

# ---- 4. Steuerbot: languages only ----
upd("steuerbot",
    languages=["deutsch"],
    verificationNotes=("Схема и внутренняя логика проверены; free-trial согласован с описанием. Сомнительно: "
        "вхождение в smartsteuer GmbH (группа Haufe) с 2018 года и цифры (400k+ пользователей, 4,8 на 120k+ "
        "отзывов) взяты из заявлений сервиса и не перепроверялись; условие «бесплатно при возврате менее 100 €» "
        "не проверено. " + LANG_NOTE + "."))

# ---- 5. Steuergo: languages only ----
upd("steuergo",
    languages=["deutsch"],
    verificationNotes=("Схема и внутренняя логика проверены; модель free-trial и цены согласованы. Сомнительно: "
        "разработчик остаётся null — связь с Forium GmbH в записи сама помечена как косвенная; Trustpilot 3,5/318 "
        "и обзор netzwelt (2024) не перепроверялись. " + LANG_NOTE + "."))

# ---- 6. TaxCalc: verified on official site 2026-11-03 ----
rec = by_slug["taxcalc"]
rec["yearCreated"] = 1983
rec["pricingModel"] = "free-trial"
rec["priceDetails"] = ("Individual — от £42 за налоговый год (до 6 деклараций SA100); пробный период 14 дней; "
    "тарифы для практик — годовые лицензии по модулям (например, Individual 12 — £187/год, Engager от £9/мес), "
    "крупные объёмы — по запросу")
rec["platforms"] = ["windows", "macos", "linux"]
rec["dataStorage"] = "both"
rec["dataExport"] = "partly"
rec["certifications"] = ["ISO 27001"]
rec["supportChannels"] = ["phone", "help-center", "community"]
rec["integrations"] = ["HMRC", "Companies House", "Xero", "QuickBooks", "FreeAgent"]
rec["languages"] = ["english"]
rec["descriptionShort"] = ("Британское налоговое ПО, признанное HMRC: расчёт и прямая электронная подача деклараций "
    "Self Assessment. Продукт для физлиц и семей, а также полноценная линейка для бухгалтерских практик (налоги, "
    "отчётность, practice management). Настольная программа для Windows, macOS и Linux.")
rec["descriptionLong"] = ("TaxCalc (разработчик — Acorah Software Products Limited, Великобритания) позволяет "
    "физлицам готовить и подавать декларации SA100 прямо в HMRC; экран «Check and Finish» подсвечивает ошибки и "
    "пропуски перед отправкой. Для частных лиц — платный Individual (от £42, до шести деклараций SA100 на семью за "
    "налоговый год) с 14-дневной пробной версией; бесплатный тариф на текущем сайте не представлен. Для практик "
    "доступны модули: налоговые декларации физлиц и компаний (CT600), accounts production с iXBRL-разметкой, "
    "practice management; заявлено более 12 000 фирм-пользователей.\n"
    "Программа устанавливается локально на Windows, macOS и Linux (FAQ официального сайта); для практик есть "
    "опция CloudConnect — доступ к данным через хостинг разработчика. Цены для бизнес-тарифов публикуются "
    "модульно на сайте. История продукта ведётся с 1983 года (первая версия для BBC Model B выпущена Which?); "
    "бренд принадлежит Acorah с 2005 года. Ограничение — только британская налоговая система (Self Assessment, "
    "corporation tax, MTD).")
rec["verificationNotes"] = ("Проверено по официальному сайту 03.11.2026 (taxcalc.com, /about, /pricing, "
    "/individual): разработчик Acorah Software Products Limited (company no. 03948264, Wokingham); официальная "
    "история продукта с 1983 года (BBC Model B, Which?), Acorah владеет брендом с 2005 — yearCreated исправлен "
    "2005→1983. Платформы исправлены ['web']→['windows','macos','linux'] по FAQ («works with Windows, Apple Macs "
    "and Linux»); ISO 27001 заявлена на странице About; телефонная поддержка, база знаний и сообщество "
    "подтверждены; интеграции Xero/QuickBooks/FreeAgent/Companies House подтверждены; экспорт отчётов в "
    "PDF/Word/Excel → dataExport=partly. pricingModel freemium→free-trial: бесплатный тариф не найден, есть "
    "14-дневный триал, «от £42» подтверждено. Сомнительно: userScale не подтверждён; год последнего релиза не "
    "зафиксирован (активность очевидна: обновления 2026 года); deviceSync=yes держится только на CloudConnect.")

# ---- 7. GoSimpleTax: languages only ----
upd("gosimpletax",
    languages=["english"],
    verificationNotes=("Схема и внутренняя логика проверены; тарифы и модель freemium согласованы с описанием. "
        "Сомнительно: конкретные цены (£69,99 и др.), интеграции (FreeAgent/FreshBooks/SumUp/Xero) и bankSync=yes "
        "(MTD через Coconut) не перепроверялись по gosimpletax.com; userScale 10k-100k без источника. " + LANG_NOTE + "."))

# ---- 8. HMRC app: languages only ----
upd("hmrc-app",
    languages=["english"],
    verificationNotes=("Схема проверена; позиционирование и статус активного госприложения правдоподобны. "
        "Сомнительно: appStoreRating 4.8 не перепроверен по стору; dataMonetization=no основано на природе "
        "государственного сервиса, а не на прочтении политики конфиденциальности HMRC. " + LANG_NOTE + "."))

# ---- 9. Wealthsimple Tax: pricing model changed (Basic PWYW + paid Plus/Pro) ----
rec = by_slug["wealthsimple-tax"]
rec["pricingModel"] = "freemium"
rec["priceDetails"] = ("Basic — pay-what-you-want (можно $0 или любую сумму на усмотрение пользователя); Plus и "
    "Pro — платные тарифы (живая помощь, защита при аудитах); точные цены Plus/Pro при проверке не зафиксированы")
rec["yearLatestRelease"] = 2026
rec["latestVersion"] = "Wealthsimple Tax 2025"
rec["descriptionShort"] = ("Канадское NETFILE- и Revenu Québec-сертифицированное ПО подачи деклараций (бывшее "
    "SimpleTax): на базовом тарифе действует pay-what-you-want — можно заплатить $0 или произвольную сумму, "
    "есть и платные тарифы Plus/Pro. Импортирует налоговые справки напрямую из CRA и Revenu Québec и оптимизирует "
    "вычеты.")
rec["descriptionLong"] = ("Wealthsimple Tax — DIY-сервис подачи деклараций, приобретённый Wealthsimple в 2019 году "
    "и ребрендированный из SimpleTax. Сертифицирован CRA (NETFILE) и Revenu Québec; базовый план позволяет подать "
    "до 2 деклараций, поддерживается самозанятость (форма T2125). Справки подтягиваются автоматически из "
    "CRA/Revenu Québec, сервис заявляет оптимизацию вычетов и максимальный возврат.\n"
    "Работает в браузере, есть мобильное приложение как обёртка над веб-версией. Оплата на базовом тарифе — "
    "произвольная (pay-what-you-want), включая $0; появились платные тарифы Plus и Pro (дополнительная поддержка "
    "и защита при проверках), так что модель фактически freemium. Ограничения: только канадские декларации "
    "физлиц; пользователи отмечают ошибки NETFILE в пик сезона и неполную поддержку некоторых сценариев "
    "(например, медицинские расходы).")
rec["verificationNotes"] = ("Проверено поиском 03.11.2026: pay-what-you-want (включая $0) действует на тарифе "
    "Basic — подтверждено статьёй справки Wealthsimple; появились платные Plus/Pro → pricingModel исправлен "
    "free→freemium. NETFILE-сертификация 2023–2025, версия 2025 выпущена к сезону 2026 → yearLatestRelease=2026. "
    "Сомнительно: точные цены Plus/Pro не зафиксированы; замечания об ошибках NETFILE в пик сезона взяты из "
    "отзывов и не проверены.")

# ---- 10. StudioTax: status confirmed, languages normalized ----
upd("studiotax",
    languages=["english", "français"],
    verificationNotes=("Статус active подтверждён поиском 03.11.2026: StudioTax 2025 присутствует в App Store/Google "
        "Play и работает, признаков закрытия не найдено (задержки NETFILE-сертификации, упомянутые в записи, "
        "подтверждаются обсуждениями пользователей). Цена десктопа ~$17.50 согласуется с записью. Сомнительно: "
        "appStoreRating 4.7 и ratingsCount 500 не перепроверены по стору. " + LANG_NOTE + "."))

# ---- 11. GenuTax: verified on official site 2026-11-03 ----
rec = by_slug["genutax"]
rec["developer"] = "GenuSource Consulting Inc."
rec["minRequirements"] = "Windows 7 SP1–11; .NET Framework"
rec["descriptionLong"] = ("GenuTax Standard — бесплатная программа без ограничений по доходу; ежегодные обновления "
    "также бесплатны (проект живёт на пожертвования). Разработчик — GenuSource Consulting Inc., Ститтсвилл, "
    "Онтарио, Канада (в старых материалах разработчиком назывался основатель Стивен Верт — на действующем сайте "
    "имя не найдено). Поддерживает подготовку деклараций за налоговые годы вплоть до 2003-го, что редкость среди "
    "конкурентов, и NETFILE с Auto-fill My Return.\n"
    "Особенность и ограничение одновременно: только Windows, настольная программа (последняя версия 1.92), без "
    "мобильных и веб-версий; интерфейс в стиле интервью подходит тем, кто хочет контроля над формами, но не тем, "
    "кто ищет красивые мобильные приложения.")
rec["verificationNotes"] = ("Проверено по официальному сайту 03.11.2026 (genutax.ca, /Home/Download, /Help/Update, "
    "/Home/Requirements): бесплатность и пожертвования, годы 2003–2025, NETFILE-сертификация 2018–2025, до 20 "
    "деклараций, Auto-fill My Return — всё подтверждено; версия 1.92 подтверждена обеими страницами; требования "
    "Windows 7 SP1–11 + .NET → заполнено minRequirements; developer уточнён до GenuSource Consulting Inc. "
    "Сомнительно: точная дата релиза 1.92 не найдена (yearLatestRelease=2026 держится на © 2026 и актуальной "
    "сертификации); имя Стивена Верта на сайте не найдено; языки интерфейса не проверены.")

# ---- 12. UFile: languages normalized ----
upd("ufile",
    languages=["english"],
    verificationNotes=("Схема и внутренняя логика проверены; модель freemium и цены согласованы с описанием. "
        "Сомнительно: цены ~$20,99/$39,99 и условие бесплатности (семейный доход < $20 000) не перепроверены по "
        "ufile.ca; multiUser=shared обоснован семейной подачей без источника; возможно, есть и французский "
        "интерфейс — не проверено. " + LANG_NOTE + "."))

out = json.dumps(records, ensure_ascii=False, indent=2)
with open(PATH, "w", encoding="utf-8", newline="") as f:
    f.write(out.replace("\n", "\r\n"))

print("OK, records:", len(records))
for r in records:
    print(" -", r["slug"])
