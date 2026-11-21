# -*- coding: utf-8 -*-
"""Контролёр батча b027: применяет правки по результатам веб-проверки 01.11.2026."""
import json

PATH = r"D:\Projects\finance-apps-directory\data\apps\batch-b027.json"
with open(PATH, encoding="utf-8") as f:
    batch = json.load(f)
by_slug = {r["slug"]: r for r in batch}
changed = {s: [] for s in by_slug}

def setv(slug, key, newval, old_expect=None):
    rec = by_slug[slug]
    old = rec.get(key, "<absent>")
    if old_expect is not None and old != old_expect:
        raise SystemExit(f"{slug}.{key}: ожидалось {old_expect!r}, найдено {old!r}")
    rec[key] = newval
    changed[slug].append(f"{key}: {old!r} -> {newval!r}")

# ---------- 1. moneybhai: только примечания (веб: сайт 301 -> moneycontrol.com) ----------
setv("moneybhai", "verificationNotes",
     "Контролёр (01.11.2026): структурная проверка по схеме — без замечаний; веб-проверка ограниченная. "
     "moneybhai.moneycontrol.com сейчас отвечает 301-редиректом на главную moneycontrol.com — игра как отдельный сайт недоступна; "
     "объявления о закрытии не найдено (FAQ Moneybhai на moneycontrol.com сохраняется), свежих упоминаний мало (последний релиз-перезапуск освещался в 2019). "
     "status оставлен unknown. Год 2010 согласуется с публикацией о перезапуске Moneybhai Investor (adgully.com, сентябрь 2010). "
     "Открытость кода, платформа web, бесплатность — противоречий нет.")

# ---------- 2. megabull: только примечания (веб: сайт жив, © 2026) ----------
setv("megabull", "verificationNotes",
     "Контролёр (01.11.2026): структурная проверка по схеме — без замечаний. Сайт megabull.in жив (© 2026, статьи блога 2025–2026, регистрация на trade.megabull.in) — status=active правдоподобен. "
     "Заявления сайта совпадают с записью: виртуальный капитал ₹5 lakh, 7 дней полного доступа, далее торговля акциями бесплатна бессрочно, бесплатный REST API, юрлицо публично не раскрыто. "
     "Полную веб-сверку остальных полей (версия 1.5, userScale) не проводил.")

# ---------- 3. equitysim: только примечания ----------
setv("equitysim", "verificationNotes",
     "Контролёр (01.11.2026): структурная проверка по схеме — без замечаний; status=unknown согласован с описанной неопределённостью (активность ~2017–2021). "
     "Веб-перепроверка сайта equitysim.com, партнёрств и раунда $3,1 млн (2017) не проводилась — факты оставлены из исходной записи.")

# ---------- 4. tradingsim: только примечания ----------
setv("tradingsim", "verificationNotes",
     "Контролёр (01.11.2026): структурная проверка по схеме — без замечаний; цены с валютой ($), features из списка схемы, противоречий нет. "
     "Веб-сверка цен (Pro $79/Premium $89), разработчика MYSMP, LLC и актуальности тарифов не проводилась.")

# ---------- 5. forex-tester: страна разработчика + примечания ----------
setv("forex-tester", "developerCountry", "Канада", "unknown")
setv("forex-tester", "verificationNotes",
     "Контролёр (01.11.2026): перепроверено на forextester.com и в Terms of Agreement. Цены подтверждены: Starter Lifetime $239 (обычная $299), Pro Lifetime $399 (обычная $499), есть годовые планы и демо. "
     "Релизы 2025–2026 подтверждены на сайте (последний — 14.07.2026), yearLatestRelease=2026 верен. Онлайн-версия работает в браузере (заявлена поддержка Windows/macOS/Linux/Android/iOS), десктоп — Windows; platforms оставлены web+windows. "
     "Юрлицо Forex Tester Software Inc. подтверждено; Terms: 'governed under the laws of the Province of Ontario, Canada' → developerCountry обновлён с unknown на Канада. "
     "Сомнение: 'продукт существует с 2006 года' относится к продукту; по сниппету About-страницы в поисковой выдаче юрлицо основано в 2010 — yearCreated=2006 оставлен без прямой страницы-подтверждения (about-us не найдена, 404). "
     "Описанные возможности (23 года тиковых данных, 283 инструмента в Pro) совпадают с сайтом; '95 индикаторов' отдельно не перепроверено. Открытость кода не заявлена — openSource=false согласована.")

# ---------- 6. soft4fx: только примечания ----------
setv("soft4fx-forex-simulator", "verificationNotes",
     "Контролёр (01.11.2026): структурная проверка по схеме — без замечаний (разовая лицензия $99 с валютой; platforms=windows согласована с плагином для MetaTrader). "
     "Живость сайта soft4fx.com, актуальность цены и версии вебом не перепроверялись; 'более 26 000 копий' — заявление разработчика из исходной записи, независимого подтверждения нет.")

# ---------- 7. amplifyme: только примечания ----------
setv("amplifyme", "verificationNotes",
     "Контролёр (01.11.2026): структурная проверка по схеме — без замечаний; pricingModel=unknown с формулировкой 'цены не публикуются' согласованы, features ограничен подтверждаемым (gamification). "
     "Веб-сверка инвестиции Northcote Equity (март 2026), клиентов (Morgan Stanley, Goldman Sachs, Citadel) и года основания 2009 не проводилась.")

# ---------- 8. rotman: только примечания ----------
setv("rotman-interactive-trader", "verificationNotes",
     "Контролёр (01.11.2026): структурная проверка по схеме — без замечаний; platforms=windows соответствует описанию (десктопное приложение; для macOS — обходные варианты), api=yes согласован с Excel VBA/REST. "
     "Веб-сверка числа университетов (60), статуса RITC и даты первого выпуска не проводилась; yearCreated=null оставлен (в записи прямо сказано, что дата не подтверждена).")

# ---------- 9. stock-trainer: только примечания ----------
setv("stock-trainer-virtual-trading", "verificationNotes",
     "Контролёр (01.11.2026): структурная проверка по схеме — без замечаний; freemium с рекламой согласован с dataMonetization=ads. "
     "Веб-сверку удаления листинга Google Play (февраль 2024), заменяющего листинга и рейтинга 4.3 (63 800 оценок) не проводил; двойной листинг повышает риск устаревания данных — status=active оставлен по данным записи (версии 5.x в 2025).")

# ---------- 10. trading-game: имя, рейтинг AS, версия, платформы, цены, монетизация ----------
setv("trading-game", "name", "Trading Game - Stock Simulator", "Trading Game")
setv("trading-game", "appStoreRating", 4.75, 4.7)
setv("trading-game", "latestVersion", "4.995", None)
setv("trading-game", "yearLatestRelease", 2026, None)
setv("trading-game", "platforms", ["android", "ios", "ipados"], ["android", "ios"])
setv("trading-game", "priceDetails",
     "Бесплатно; покупки в приложении: Pro Monthly $19.99/мес; Trading School Pro $49.99 и $99.99/год; Pro Tools Weekly $4.99; PRO Lifetime $249.99 (App Store US)")
setv("trading-game", "dataMonetization", "data-sharing", "unknown")
setv("trading-game", "verificationNotes",
     "Контролёр (01.11.2026): перепроверено по Google Play (com.tiim.tradinggame), App Store US (id1202332044) и iTunes Search API. "
     "Разработчик подтверждён: AGFIN SIA, Вентспилс, Латвия (Play 'About the developer'); в App Store Seller 'Agents 007', © AgFin Sia. "
     "Название обновлено на актуальное в карточках сторов: 'Trading Game - Stock Simulator'. Рейтинг Play 4.7 подтверждён (~25,5 тыс. оценок на дату проверки; прежнее точное 25474 оставлено). "
     "App Store US 4.75 (5413 оценок по API) → appStoreRating исправлен с 4.7; на странице витрины округлённо 4.8. Последняя версия 4.995 (API, релиз 23.10.2026), Play обновлён 13.08.2026 → yearLatestRelease=2026. "
     "iPadOS 15+ → добавлен ipados (macos не добавлял: 'Designed for iPad, Not verified for macOS'). Цены IAP подтверждены списком App Store. "
     "Монетизация: App Store 'Contains Advertising' + 'Data Used to Track You: Identifiers', Play 'may share Device or other IDs with third parties' → data-sharing (реклама + передача). "
     "Сомнение: год выпуска февраль 2017 не подтверждён напрямую (история версий в карточке обрезана до 3.06 от 06.08.2022; id приложения соответствует началу 2017) — yearCreated=2017 оставлен. "
     "Заявление '4.5M+ пользователей' — на совести разработчика; 1M+ загрузок Play подтверждены.")

# ---------- 11. forex-game: имя, разработчик, страна, рейтинги, версия, языки, монетизация ----------
fg = by_slug["forex-game"]
setv("forex-game", "name", "Forex Game Trading 4 beginners", "Forex Game")
setv("forex-game", "developer", "Trading Platforms (Vakhtang Ketiladze)", None)
setv("forex-game", "developerCountry", "Грузия", "unknown")
setv("forex-game", "googlePlayRating", 4.8, None)
setv("forex-game", "ratingsCount", 80100, None)
setv("forex-game", "yearLatestRelease", 2025, 2026)
setv("forex-game", "latestVersion", None, "4.2.5")
setv("forex-game", "languages",
     ["deutsch", "english", "spanish", "french", "cambodia khmer", "south korea", "malay",
      "norwegian", "polish", "portuguese", "russian", "swedish", "azerbaijani", "turkish",
      "ukrainian", "vietnamese", "chinese", "mandarin chinese", "hindi", "indonesian",
      "italian", "hebrew", "japanese"])
setv("forex-game", "priceDetails", "Бесплатно, с рекламой; встроенные покупки в карточке Google Play не заявлены",
     "Бесплатно (возможны встроенные покупки; тарифы не подтверждены)")
setv("forex-game", "dataMonetization", "data-sharing", "unknown")
setv("forex-game", "dataStorage", "unknown", "cloud")
setv("forex-game", "descriptionShort",
     "Forex Game — бесплатный мобильный симулятор первых шагов в трейдинге с виртуальным депозитом: сделки совершаются двумя кнопками («вверх»/«вниз») на движении реальных котировок валют и криптовалют, без регистрации и риска реальных денег. Бесплатное Android-приложение для начинающих, свыше 1 млн установок в Google Play.")
setv("forex-game", "descriptionLong",
     "Forex Game (полное название в Google Play — «Forex Game Trading 4 beginners», пакет forex.game; сайт forexgame.net) — учебный симулятор трейдинга для новичков: пользователь получает виртуальные $1000 и делает ставки на рост или падение котировок валютных пар и криптовалют; таймфреймы от 5 секунд до 1 минуты, котировки обновляются каждые несколько секунд. Встроенные подсказки и финансовые новости объясняют базовые понятия; регистрация и верификация не требуются. По заявлению разработчика, интерфейс переведён более чем на 20 языков, включая русский. Приложение бесплатное и показывает рекламу; в Google Play свыше 1 млн установок и рейтинг около 4,8 (~80 тыс. оценок), сайт заявляет более 1,5–2 млн пользователей суммарно. Разработчик — Vakhtang Ketiladze (бренд Trading Platforms, Тбилиси, Грузия); последнее обновление в Google Play датировано декабрём 2025 года, разработчик отвечает на отзывы пользователей. Ограничения: только симуляция и обучение, без реальных сделок; упоминаемая на сайте iOS-версия (App Store id1131337444) на дату проверки недоступна (iTunes Lookup возвращает 0 результатов).")
setv("forex-game", "verificationNotes",
     "Контролёр (01.11.2026): перепроверено по Google Play (forex.game), сайту forexgame.net и iTunes API. "
     "Домен forexgame.net подтверждён (developer_url в Play указывает на него), forexgame.com не используется — website верен. "
     "Разработчик установлен по 'About the developer' в Play: бренд Trading Platforms, Vakhtang Ketiladze, Тбилиси, Грузия (было null/unknown). "
     "Рейтинг Play 4.8 и ~80 тыс. оценок, 1M+ загрузок → googlePlayRating/ratingsCount заполнены (число оценок на странице округлено до 80,1 тыс.). "
     "Обновление в Play — 03.12.2025 → yearLatestRelease исправлен с 2026 на 2025; latestVersion '4.2.5' (по данным трекеров, август 2026) снят как неподтверждённый — номер версии в карточке стора не публикуется. "
     "Языки интерфейса дополнены по описанию разработчика (23 наименования, включая русский; «south korea» и «cambodia khmer» — в написании разработчика). "
     "Монетизация: Play 'Contains ads' + 'may share Location and Device or other IDs with third parties' → data-sharing. "
     "Сомнения: 'Available on Android, Windows' в Play — доступ на Windows идёт через Google Play Games (эмуляция), в platforms windows не добавлял; "
     "данные пользователя при отсутствии регистрации скорее локальные, но это не подтверждено → dataStorage=unknown; yearCreated остался null (первый выпуск не подтверждён).")

# ---------- 12. stock-market-simulator: имя, версия, рейтинг AS, цены, платформы ----------
setv("stock-market-simulator", "name", "Stock Market Simulator Game", "Stock Market Simulator")
setv("stock-market-simulator", "latestVersion", "3.6.7", None)
setv("stock-market-simulator", "yearLatestRelease", 2026, None)
setv("stock-market-simulator", "appStoreRating", 4.76, None)
setv("stock-market-simulator", "priceDetails",
     "Бесплатно; покупки в приложении: PRO Weekly $1.99, PRO Monthly $12.99, PRO Yearly $19.99–$79.99, Lifetime $99.99 (App Store US)",
     "Бесплатно; покупки внутри приложения; подписка ~$19,99/год")
setv("stock-market-simulator", "platforms", ["android", "ios", "ipados", "web"], ["android", "ios", "web"])
setv("stock-market-simulator", "descriptionShort",
     "Stock Market Simulator Game от Three Investeers — геймифицированный симулятор биржи с виртуальными деньгами и интерактивной торговой школой для начинающих. Доступен на Android, iOS/iPadOS и в вебе. В Google Play свыше 1 млн установок.")
setv("stock-market-simulator", "verificationNotes",
     "Контролёр (01.11.2026): перепроверено по Google Play (com.threeinvesteers.app), App Store US (id1584972136), сайту stockmarketgame.net и iTunes Search API. "
     "Разработчик подтверждён: бренд Three Investeers, SIA Hedgehog Solutions (Адужи, Латвия; Play 'About the developer'), App Store Seller 'Hedgehog Solutions SIA', © 2021 Three Investeers; сайт жив (© 2026). "
     "Название обновлено на актуальное в Play и на сайте: 'Stock Market Simulator Game'. Платформа web подтверждена FAQ сайта ('as well as through our web application'); iPadOS 14+ → добавлен ipados. "
     "Play: 1M+ загрузок, обновлено 09.10.2026; App Store US 4.76 (1522 оценки по API) → appStoreRating заполнен (был null); версия 3.6.7 (18.09.2026 по API). Цены IAP подтверждены списком App Store. "
     "Сомнения: рейтинг Google Play 4.4 подтвердить на странице витрины не удалось (в похожих карточках показывается 4.7, на сайте агрегат 4.7/14 283) — оставлено прежнее значение; ratingsCount 16500 точно не перепроверен; "
     "наличие рекламы не подтверждено напрямую (Play заявляет 'No data shared with third parties') → dataMonetization оставлен unknown. yearCreated=2021 опирается на © 2021 в App Store.")

with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(batch, f, ensure_ascii=False, indent=2)
    f.write("\n")

print("OK, применено. Записи с изменёнными полями:")
for s, ch in changed.items():
    data_changes = [c for c in ch if not c.startswith("verificationNotes")]
    notes = [c for c in ch if c.startswith("verificationNotes")]
    tag = "ДАННЫЕ" if data_changes else "только notes"
    print(f"  {s}: {tag} ({len(data_changes)} полей)")
