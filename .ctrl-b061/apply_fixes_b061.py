# -*- coding: utf-8 -*-
"""Apply controller fixes to batch-b061.json. Each replacement must occur exactly once.
All-replace-or-nothing: counts are checked first, file is written only if every pattern matches exactly once."""
import json, io, sys

PATH = r"D:\Projects\finance-apps-directory\data\apps\batch-b061.json"
raw = io.open(PATH, "rb").read().decode("utf-8")

R = []  # (old, new, label)

# ---------- Blossom ----------
R.append(('    "developer": "Blossom Social",',
          '    "developer": "Blossom Social Inc.",', "blossom.developer"))

R.append(('    "yearLatestRelease": 2025,\n    "latestVersion": null,',
          '    "yearLatestRelease": 2026,\n    "latestVersion": "2.8.12",', "blossom.yearLatestRelease+latestVersion"))

R.append(('    "appStoreRating": 4.7,',
          '    "appStoreRating": 4.77,', "blossom.appStoreRating"))

R.append(('    "integrations": ["брокерские счета Канады/США"],',
          '    "integrations": ["Wealthsimple", "Questrade", "Robinhood", "Fidelity", "Vanguard", "Charles Schwab", "Webull", "E*TRADE"],',
          "blossom.integrations"))

R.append(('    "features": ["investmentTracking", "portfolioAnalytics", "incomeTracking", "reportsAndCharts", "sharedAccess"],\n    "cashflowForecast": "no",',
          '    "features": ["investmentTracking", "portfolioAnalytics", "incomeTracking", "reportsAndCharts", "sharedAccess"],\n    "cashflowForecast": "partly",',
          "blossom.cashflowForecast"))

R.append(('    "regions": ["Канада", "США"],\n    "verificationNotes": null,',
          '    "regions": ["Канада", "США"],\n    "verificationNotes": "Контроль 2026-11-01: App Store CA (iTunes Search API) — «Blossom: Social Investing», продавец Blossom Social Inc., v2.8.12, обновлено 2026-10-29, рейтинг 4.77 (7288 оценок в CA-сторе); подтверждены 500k+ пользователей и «Top 25 App of 2025 by Apple», Android-пакет ca.blossomsocial.android. Исправлено: developer, yearLatestRelease 2025→2026, latestVersion, appStoreRating 4.7→4.77, integrations — конкретные брокеры из карточки App Store, cashflowForecast no→partly (дивидендный календарь = показ будущих запланированных операций). Не проверено: цены Pro $8.99/$59.99 и валюта (USD или CAD) — сайт отдаёт только JS-оболочку; рейтинг 4.7 и 7700 оценок Google Play (карточка недоступна из среды). name «Blossom» — по заголовку сайта, в сторах — «Blossom: Social Investing»; features.sharedAccess трактован как публичный шеринг портфелей (соцсеть), оставлен.",',
          "blossom.verificationNotes"))

# ---------- Stoxy ----------
R.append(('    "pricingUrl": "https://stoxy.app",',
          '    "pricingUrl": null,', "stoxy.pricingUrl"))

R.append(('    "languages": null,\n    "regions": ["глобально"],\n    "verificationNotes": null,',
          '    "languages": null,\n    "regions": ["глобально"],\n    "verificationNotes": "Контроль 2026-11-01: stoxy.app — только Android (Google Play + Amazon), заявлено «5M Downloads» и «2.5M Active Installs» (совпадает с описанием); страницы тарифов на сайте нет — pricingUrl сброшен в null. В iOS App Store Stoxy нет (iTunes Search API находит только одноимённые чужие приложения) — platforms [android] подтверждено. Не проверено: цена Stoxy PRO $11.99, версия 7.5.0 и рейтинг 4.7 в Google Play (карточка стора из среды недоступна); разработчик NikStudio/Nikita Dev — косвенно (пакет com.nikitadev.stocks).",',
          "stoxy.verificationNotes"))

# ---------- Snowball Income ----------
R.append(('Сервис не даёт индивидуальных инвест_recommendаций.',
          'Сервис не даёт индивидуальных инвестиционных рекомендаций.', "snowball.descriptionLong.fix-word"))

R.append(('«Стартовый» 249 ₽/мес (2 990 ₽/год) и «Инвестор» 492 ₽/мес (5 900 ₽/год); есть двухнедельный пробный период',
          '«Стартовый» 249 ₽/мес (2 990 ₽/год), «Инвестор» 492 ₽/мес (5 900 ₽/год) и «Эксперт» 8 900 ₽/год; есть двухнедельный пробный период',
          "snowball.descriptionLong.tariffs"))

R.append(('    "priceDetails": "Бесплатный тариф; Стартовый 249 ₽/мес (2 990 ₽/год); Инвестор 492 ₽/мес (5 900 ₽/год)",',
          '    "priceDetails": "Бесплатный тариф; Стартовый 249 ₽/мес (2 990 ₽/год); Инвестор 492 ₽/мес (5 900 ₽/год); Эксперт 8 900 ₽/год",',
          "snowball.priceDetails"))

R.append(('    "regions": ["СНГ", "глобально"],\n    "verificationNotes": null,',
          '    "regions": ["СНГ", "глобально"],\n    "verificationNotes": "Контроль 2026-11-01: snowball-income.com/pricing отвечает 200; планы Бесплатный, Стартовый 2 990 ₽/год, Инвестор 5 900 ₽/год, Эксперт 8 900 ₽/год, триал 14 дней — в priceDetails и descriptionLong добавлен «Эксперт»; исправлено битое слово «инвест_recommendаций» → «инвестиционных рекомендаций». Месячные цены 249/492 ₽ на странице отрисовываются скриптом и напрямую не подтверждены — оставлены из исходной записи; рейтинги 4.9/4.9 и 3800 оценок не перепроверялись.",',
          "snowball.verificationNotes"))

# ---------- Comon ----------
R.append(('    "multiUser": "shared",',
          '    "multiUser": "no",', "comon.multiUser"))

R.append(('    "regions": ["Россия", "СНГ"],\n    "verificationNotes": null,',
          '    "regions": ["Россия", "СНГ"],\n    "verificationNotes": "Контроль 2026-11-01: страницы comon.ru подтверждают оператора АО «Банк ФИНАМ» и брокерскую лицензию № 045-02883-100000. multiUser «shared» исправлен на «no»: автоследование — не общий доступ к одним и тем же данным, у каждого пользователя собственный счёт. Мобильные приложения Comon поиском не найдены — platforms [web] оставлено. Не перепроверено: год создания 2011, число подписчиков 370 тыс. (апрель 2025), каналы поддержки.",',
          "comon.verificationNotes"))

# ---------- Navexa ----------
R.append(('    "website": "https://navexa.io",',
          '    "website": "https://www.navexa.com",', "navexa.website"))

R.append(('    "descriptionShort": "Navexa — австралийский трекер портфеля для акций, ETF, криптовалют и денег в едином аккаунте. Считает «истинную» доходность с учётом доходов и комиссий, автоматически отслеживает дивиденды и даёт налоговые отчёты (включая CGT) для австралийских инвесторов. freemium: бесплатный тариф плюс платные планы.",',
          '    "descriptionShort": "Navexa — австралийский трекер портфеля для акций, ETF, криптовалют и недвижимости в едином аккаунте. Считает реальную доходность с учётом дивидендов и комиссий, автоматически подтягивает сделки из подключённых брокеров, даёт отчёты, бенчмарки и дивидендный календарь. 14-дневный бесплатный пробный период, далее платные тарифы (USD).",',
          "navexa.descriptionShort"))

old_dl = '    "descriptionLong": "Navexa запущена в 2018 году в Австралии и позиционируется как независимая альтернатива Sharesight. Инструмент объединяет позиции у разных брокеров, показывает прирост капитала, доход (дивиденды и распределения), валютную доходность и оценки налога на прирост капитала (CGT) до продажи — с отчётами, подготовленными под требования ATO для австралийских инвесторов. Версия Navexa 3.0 вышла в октябре 2023 года; на сайте заявлено отслеживание активов более чем на $2 млрд и более 1 млн сделок.\\n\\nТарифы (USD/глобальные): Basic ~$7.50/мес, Standard $10.50/мес, Premium $16/мес при годовой оплате; есть бесплатный тариф; для австралийских инвесторов — AUD-планы с налоговой отчётностью. Есть импорт сделок (Pearler, Interactive Brokers), мобильные приложения (iOS, Android) и веб. Navexa — только софт: не брокер и не хранитель активов.",'
new_dl = '    "descriptionLong": "Navexa — веб-трекер инвестиционного портфеля от Navexa Services Pty Ltd (Австралия), развиваемый с 2018 года. Объединяет акции, ETF, криптовалюты, недвижимость и деньги в едином аккаунте, считает реальную доходность с учётом дивидендов и комиссий, поддерживает бенчмарки и сравнение с индексами, ведёт дивидендный календарь и учёт дохода по распределениям. Сделки автоматически подтягиваются из подключённых брокеров: на сайте заявлена поддержка 176+ брокеров и бирж (в т.ч. Schwab, Fidelity, Interactive Brokers, Robinhood, DEGIRO, Alpaca, Trading 212, Coinbase). В тарифы включены ИИ-агент Roi, публичный REST API и MCP-сервер.\\n\\nРаботает через веб и мобильные приложения (iOS, Android), данные в облаке. Тарифы (USD, при годовой оплате): Basic $7.5/мес ($90/год), Standard $10.5/мес ($126/год), Premium $16/мес ($192/год); есть 14-дневный бесплатный пробный период без банковской карты, отдельного постоянного бесплатного тарифа нет. Navexa — независимый инструмент: не брокер, не биржа и не хранитель активов. Налоговые отчёты для австралийских инвесторов (CGT/ATO), упоминавшиеся в прежней версии сайта, сейчас не заявлены.",'
R.append((old_dl, new_dl, "navexa.descriptionLong"))

R.append(('    "pricingModel": "freemium",\n    "priceDetails": "Free; Basic ~$7.50/мес; Standard $10.50/мес; Premium $16/мес (USD, при годовой оплате; AUD-планы с налоговой отчётностью)",',
          '    "pricingModel": "free-trial",\n    "priceDetails": "14-дневный бесплатный триал; Basic $7.5/мес ($90/год); Standard $10.5/мес ($126/год); Premium $16/мес ($192/год); все цены USD",',
          "navexa.pricingModel+priceDetails"))

R.append(('    "developer": "Navexa",',
          '    "developer": "Navexa Services Pty Ltd",', "navexa.developer"))

R.append(('    "yearLatestRelease": 2023,\n    "latestVersion": "3.0",',
          '    "yearLatestRelease": 2026,\n    "latestVersion": "3.0.4",', "navexa.yearLatestRelease+latestVersion"))

R.append(('    "features": ["investmentTracking", "portfolioAnalytics", "incomeTracking", "taxEstimates", "cryptoSupport", "multiCurrency", "reportsAndCharts"],',
          '    "features": ["investmentTracking", "portfolioAnalytics", "incomeTracking", "cryptoSupport", "reportsAndCharts", "aiAssistant"],',
          "navexa.features"))

R.append(('    "bankSync": "no",\n    "integrations": ["Pearler", "Interactive Brokers"],',
          '    "bankSync": "yes",\n    "integrations": ["Interactive Brokers", "Schwab", "Fidelity", "Robinhood", "DEGIRO", "Alpaca", "Trading 212", "Coinbase"],',
          "navexa.bankSync+integrations"))

R.append(('    "integrations": ["Interactive Brokers", "Schwab", "Fidelity", "Robinhood", "DEGIRO", "Alpaca", "Trading 212", "Coinbase"],\n    "dataExport": "unknown",\n    "api": "unknown",',
          '    "integrations": ["Interactive Brokers", "Schwab", "Fidelity", "Robinhood", "DEGIRO", "Alpaca", "Trading 212", "Coinbase"],\n    "dataExport": "unknown",\n    "api": "yes",',
          "navexa.api"))

R.append(('    "regions": ["Австралия", "глобально"],\n    "verificationNotes": null,\n    "appStoreRating": null,',
          '    "regions": ["Австралия", "глобально"],\n    "verificationNotes": "Контроль 2026-11-01 (выборочная перепроверка): navexa.io теперь 301-редирект на www.navexa.com — website обновлён; navexa.com/pricing (HTTP 200): только три платных плана в USD — Basic $7.5/мес ($90/год), Standard $10.5/мес ($126/год), Premium $16/мес ($192/год), 14-дневный триал без карты; постоянного бесплатного тарифа и AUD-планов с налоговой отчётностью на текущем сайте нет → pricingModel freemium→free-trial, из features и описаний убраны taxEstimates и AUD-претензии, multiCurrency на текущем сайте не подтверждена — убрана. App Store AU (iTunes API): Navexa Services Pty Ltd, v3.0.4, обновлено 2026-08-02, рейтинг 4.13 (24 оценки) → developer, yearLatestRelease 2023→2026, latestVersion, appStoreRating. Интеграции: заявлено 176+ брокеров и бирж → bankSync no→yes, список обновлён по странице интеграций; navexa.com/developers — публичный REST API и MCP на всех планах → api yes. Сомнительно: userScale, dataExport, dataMonetization — остались unknown; Pearler в новом списке интеграций не найден; importFormats [CSV] и аудитория «бухгалтеры» не перепроверены.",\n    "appStoreRating": 4.13,',
          "navexa.verificationNotes+appStoreRating"))

# ---------- Capitally ----------
R.append(('    "pricingUrl": "https://www.mycapitally.com",',
          '    "pricingUrl": "https://www.mycapitally.com/pricing",', "capitally.pricingUrl"))

R.append(('    "regions": ["ЕС", "глобально"],\n    "verificationNotes": null,',
          '    "regions": ["ЕС", "глобально"],\n    "verificationNotes": "Контроль 2026-11-01: mycapitally.com — SPA; маршрут /pricing существует (HTTP 200, тогда как произвольный путь даёт 404) → pricingUrl уточнён на /pricing. Сами цены в статике не отдаются (JS-рендер), план Founders $5/мес (сторонние данные из исходной записи) не перепроверен; в шапке сайта «Start for Free» — согласуется с 14-дневным триалом. Разработчик и год создания не подтверждены (null корректно), статус active не перепроверен.",',
          "capitally.verificationNotes"))

# ---------- Stock Unlock ----------
R.append(('    "developer": "Stock Unlock",',
          '    "developer": "Stock Unlock Inc.",', "stockunlock.developer"))

R.append(('    "yearCreated": 2021,\n    "yearLatestRelease": null,\n    "latestVersion": null,',
          '    "yearCreated": 2021,\n    "yearLatestRelease": 2026,\n    "latestVersion": "1.2.22",', "stockunlock.yearLatestRelease+latestVersion"))

R.append(('    "pricingUrl": "https://www.stockunlock.com",',
          '    "pricingUrl": null,', "stockunlock.pricingUrl"))

R.append(('    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["email"],\n    "importFormats": [],\n    "pricingUrl": null,\n    "minRequirements": null',
          '    "verificationNotes": "Контроль 2026-11-01: App Store US (iTunes API) — продавец Stock Unlock Inc., v1.2.22, обновлено 2026-10-28, рейтинг 5.0 (12 оценок; выборка мала) → developer уточнён, yearLatestRelease 2026, latestVersion, appStoreRating 5.0 (US-стор; в других регионах может отличаться). Отдельная страница тарифов не подтверждена: сайт отвечает 200 на любой путь (SPA), поэтому pricingUrl сброшен в null; тарифы Free/Pro/Unlimited ($9/$24 в месяц) из исходной записи без перепроверки. googlePlayRating/ratingsCount не проверялись.",\n    "appStoreRating": 5.0,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["email"],\n    "importFormats": [],\n    "pricingUrl": null,\n    "minRequirements": null',
          "stockunlock.verificationNotes+appStoreRating"))

# ---------- Portfolio Performance ----------
R.append(('    "importFormats": ["HTML", "JSON"],',
          '    "importFormats": ["CSV", "PDF"],', "pp.importFormats"))

R.append(('    "regions": ["глобально"],\n    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "no",',
          '    "regions": ["глобально"],\n    "verificationNotes": "Контроль 2026-11-01 (выборочная перепроверка): GitHub API — portfolio-performance/portfolio: лицензия EPL-1.0 (spdx), последний релиз 0.89.0 (2026-10-11), push 2026-11-01, не архивирован → license/sourceUrl/latestVersion/yearLatestRelease/status подтверждены. Сайт: open source под Eclipse Public License v1.0, сборки Windows/macOS/Linux 0.89.0, официальные мобильные приложения (App Store; Google Play, software.msm.portfolio_performance) → platforms подтверждены; данные в XML, экспорт CSV/JSON. importFormats исправлены [HTML, JSON]→[CSV, PDF]: PDF- и CSV-импортёры подтверждены релиз-нотами 0.88.0/0.89.0 (Charles Schwab, E*TRADE, Robinhood, DKB и др.). deviceSync «no» оставлено: серверной синхронизации нет, мобильные приложения работают с файлом (в т.ч. через облако пользователя). userScale — надёжных данных нет.",\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "no",',
          "pp.verificationNotes"))

# ---------- JStock ----------
R.append(('    "license": "GPL",',
          '    "license": "GPL-2.0",', "jstock.license"))

R.append(('    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "both",',
          '    "verificationNotes": "Контроль 2026-11-01: GitHub API yccheok/jstock — не архивирован, последний push 2023-07-28 (согласуется с релизом 2023 и «низким темпом развития»); файла LICENSE в корне нет (GitHub показывает license: null), в docs/ лежит gpl-2.0.txt → license уточнена «GPL»→«GPL-2.0». Описание (десктоп открыт / Android закрыт freemium, синхронизация через облако, 28 рынков) по сайтам не перепроверялось. Сомнительно: десктоп без обновлений с 2023 года — при следующей актуализации может квалифицироваться как discontinued, статус «unknown» оставлен; страна разработчика не подтверждена.",\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "both",',
          "jstock.verificationNotes"))

# --- apply sequentially, each pattern must match exactly once at its turn; write only at the end ---
text = raw
applied = []
for old, new, label in R:
    c = text.count(old)
    if c != 1:
        print(f"ABORT, nothing written. Pattern {label}: count={c}")
        sys.exit(1)
    text = text.replace(old, new, 1)
    applied.append(label)

# validity check
data = json.loads(text)
print("JSON OK, records:", len(data))

io.open(PATH, "wb").write(text.encode("utf-8"))
print("Applied", len(applied), "replacements:")
for a in applied:
    print("  -", a)
