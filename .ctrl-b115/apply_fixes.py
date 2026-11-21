import json, io

PATH = r"D:\Projects\finance-apps-directory\data\apps\batch-b115.json"
with io.open(PATH, encoding="utf-8") as f:
    batch = json.load(f)
by_slug = {r["slug"]: r for r in batch}
changes = {}

def setv(slug, key, new, why):
    r = by_slug[slug]
    old = r.get(key)
    if old != new:
        r[key] = new
        changes.setdefault(slug, []).append(f"{key}: {old!r} -> {new!r} ({why})")

def repl(slug, key, oldsub, newsub, why):
    r = by_slug[slug]
    old = r.get(key)
    if oldsub not in old:
        print(f"!! repl MISS {slug}.{key}: {oldsub[:60]!r}")
        return
    r[key] = old.replace(oldsub, newsub)
    changes.setdefault(slug, []).append(f"{key}: text edited ({why})")

D = "контролёр 2026-11-02"

# ---- Green Dot ----
setv("green-dot", "appStoreRating", 3.42, f"iTunes API US: averageUserRating 3.42032, 11986 оценок, {D}")
setv("green-dot", "yearLatestRelease", 2026, f"iOS-версия 4.68.1 обновлена 2026-10-26; Play-версия обновлена 2025-05-21; {D}")
setv("green-dot", "latestVersion", "4.68.1", "iOS App Store, версия от 2026-10-26")
setv("green-dot", "ratingsCount", 89500, "Play live: '89.5K reviews' (округление Play); было 90300")
setv("green-dot", "dataMonetization", "ads", "Play live: бейдж 'Contains ads'; Data safety: 'No data shared with third parties' — реклама есть, передачи данных не заявлено")
repl("green-dot", "priceDetails", "пополнение наличными $5.95 (сервисный сбор розницы $4.95)", "пополнение наличными — сервисный сбор розницы $4.95", "официальный текст Play: 'Retail service fee of $4.95'; $5.95 не подтверждён")
repl("green-dot", "descriptionLong", "комиссия за пополнение наличными в рознице ($5.95 или сервисный сбор $4.95)", "комиссия за пополнение наличными в рознице (сервисный сбор $4.95)", "то же подтверждение $4.95")

# ---- Bold: typos ----
repl("bold", "descriptionLong", "датaфоны", "датaфоны", "латинская 'a' внутри кириллического слова")
repl("bold", "descriptionLong", "« bolsillos»", "«bolsillos»", "лишний пробел внутри кавычек")

# ---- Wompi: typo ----
repl("wompi", "descriptionShort", "датaфон", "датaфон", "латинская 'a' внутри кириллического слова")

# ---- Yappy: typo ----
repl("yappy", "descriptionShort", "Банка General", "Banco General", "смешение падежа и латиницы в названии банка")

# ---- Addi ----
setv("addi", "platforms", ["android", "ios"], "App Store CO: 'Addi Shop - Compra a cuotas' (id1580430202) существует, iTunes API")
setv("addi", "appStoreRating", 4.81, "iTunes API CO: 4.80524, 41072 оценок")
setv("addi", "googlePlayRating", 4.6, "Play live 2026-11-02: 4.6★ (было 4.4)")
setv("addi", "ratingsCount", 32800, "Play live: '32.8K reviews' (было 32300)")
setv("addi", "yearLatestRelease", 2026, "Play 'Updated on Oct 28, 2026'; iOS currentVersionReleaseDate 2026-10-28")
setv("addi", "latestVersion", "2.108", "iOS App Store, версия от 2026-10-28")

# ---- Izipay ----
setv("izipay", "website", "https://www.izipay.pe", "izipay.com.pe не резолвится в DNS; официальный домен izipay.pe (страница Play appstore:developer_url, сайт)")
setv("izipay", "developer", "Izipay S.A.C. (Grupo Interbank)", "юрлицо по RUC 20603235780 и странице 'Somos izipay': izipay S.A.C.; аккаунт разработчика в Play — Procesos de Medios de Pago S.A.")
setv("izipay", "yearCreated", 2017, "запуск бренда/сервиса Izipay (агрегатор Grupo Interbank) ~2017 по обзорам рынка; в записи было null")
setv("izipay", "yearLatestRelease", 2026, "Play live: 'Updated on Jan 29, 2026'; iOS обновлена 2026-09-24")
setv("izipay", "latestVersion", "2.5.9", "iOS App Store (PE), версия от 2026-09-24")
setv("izipay", "languages", ["español", "english"], "карточка Play (снимок 2023): 'Spanish (Latin America)', 'English (United States)'")
setv("izipay", "userScale", "100k-1M", "Play live: 500K+ загрузок (в 2023 было 100K+)")
setv("izipay", "appStoreRating", 3.57, "iTunes API PE: 3.56808, 639 оценок")
repl("izipay", "descriptionLong", " Код закрыт. Примечание: в задании источником группы разработчика указана Niubiz, однако собранные источники относят Izipay к группе Interbank — проверка контролёром желательна.", " Код закрыт.", "примечание исследователя перенесено в verificationNotes")

# ---- verificationNotes for all 12 ----
notes = {
 "green-dot": f"Проверено {D}: App Store US через iTunes API (3.42★, 11 986 оценок, v4.68.1 от 2026-10-26, первый релиз 2011-05-17) и Google Play live (3.6★, 89.5K, 5M+ загрузок, обновлено 2025-05-21, developer Green Dot Corporation, Austin TX; Data safety 'No data shared with third parties', бейдж 'Contains ads'). Комиссии подтверждены по greendot.com и описанию Play ($7.95/мес waived при депозитах $500+; сервисный сбор $4.95; 4 бесплатных снятия/мес, далее $3; 2% кэшбэк; APY 2.00% до $10k; Ingo Money; Google Pay). Исправлено: appStoreRating, yearLatestRelease (iOS обновляется, Play-версия с 05.2025), dataMonetization 'no'→'ads' (показ рекламы есть, хотя передачи данных заявлено не было), priceDetails ($5.95 за пополнение не подтверждён). Сомнения: yearCreated 1999 = год основания компании (Wikipedia), само мобильное приложение — с 2011; в октябре 2026 запущено отдельное новое приложение 'Green Dot' v5.0.4 — статус legacy-версии неясен; категория 'payments' условна (предоплаченные карты/банк).",
 "recargapay": f"Проверено {D}: схема criteria.json (все 42 поля, типы, allowedValues, slug) — без нарушений; сайт recargapay.com.br отвечает 200. Ключевые факты записи (13 млн пользователей, тарифы, PCI-DSS 4.0 / ISO 22301, лицензия ЦБ Бразилии, yearCreated 2011) по вебу в этой сессии не перепроверялись. Сомнения: ratingsCount и googlePlayRating не заполнены (карточка Play не получена); yearLatestRelease=null при status=active.",
 "ame-digital": f"Проверено {D}: schema-валидация без нарушений; статус discontinued подтверждён независимым поиском — 02.09.2024 Americanas объявила о закрытии Ame Digital (Valor, Canaltech), счета закрывались в течение 30 дней. Сомнения: дата 'лицензия прекращена 30.10.2025' не нашла подтверждения в доступных источниках (проверял два запроса; известно только, что возврат авторизации ЦБ Бразилии шёл в рамках закрытия с 2024) — оставить под вопросом; сайт amedigital.com отдаёт 403 (бот-фильтр), живость не подтверждена; platforms=[] оставлено намеренно — приложение отозвано из магазинов; программа 'Mundo Ame завершилась в марте 2024' не перепроверялась.",
 "personal-pay": f"Проверено {D}: schema-валидация без нарушений; сайт personalpay.com.ar отвечает 200. Факты по вебу не перепроверялись (не входил в выборку глубокой проверки). Сомнения: yearCreated 2022 (по распространённым данным сервис запущен в 2021 — требует проверки), покупка 50% Banco Macro (2024), yearLatestRelease 2026 и userScale 1M-10M не имеют источника в записи.",
 "cuenta-dni": f"Проверено {D}: schema-валидация без нарушений. Сайт bancoprovincia.com.ar недоступен из текущей сети (DNS/connect timeout — похоже на гео-блок или блокировку датацентров), работоспособность не подтверждена; через прокси-загрузчик тоже таймаут. Сомнения: рейтинг 4.5/1 370 000 и цифры (>10 млн пользователей, 168 тыс. точек, 1,2 млн получателей IFE) не перепроверялись.",
 "movii": f"Проверено {D}: schema-валидация без нарушений. Сайт movii.com.co не отвечает из текущей сети (connect timeout; DNS резолвится на 129.213.211.152) — вероятно гео-блок. Сомнения: рейтинг 4.54/205 703, интеграция Bre-B, статус 'первая SEDPE (2017)' не перепроверялись.",
 "bold": f"Проверено {D}: schema-валидация без нарушений; исправлены две опечатки в descriptionLong (латинская 'a' в слове 'датaфоны' и пробел в « bolsillos»). Сайт bold.co отдаёт 403 (бот-фильтр), сервер живой. Сомнения: multiUser='shared' ничем не подтверждён (в записи нет ни источника, ни описания общего доступа); userScale 100k-1M согласуется с '600 тыс. пользователей' из описания, но число не перепроверено; googlePlayRating/ratingsCount пусты.",
 "wompi": f"Проверено {D}: schema-валидация без нарушений; исправлена опечатка 'датaфон' в descriptionShort. Сайт wompi.co отвечает 200. Сомнения: pricingUrl (wompi.com/es/co/planes-tarifas) отдаёт 403 из текущей сети — страница не открыта, домен живой, принадлежность Wompi не подтверждена документом; minRequirements 'Android 5.1+' и multiUser='teams' не перепроверены; api='yes' взято из описания записи (docs.wompi.co), косвенно согласуется.",
 "addi": f"Проверено {D}: Google Play live ('Addi Shop', 4.6★, 32.8K отзывов, 5M+ загрузок, обновлено 2026-10-28, разработчик addimobile, юрлицо Adelante Soluciones Financieras S.A.S., Богота) и App Store CO через iTunes API ('Addi Shop - Compra a cuotas', 4.81★, 41 072 оценок, v2.108, первый релиз 2021-08-31). Исправлено: platforms +ios (iOS-приложение существует — было только android), рейтинги (Play 4.4→4.6, счётчик 32 300→32.8K), заполнены appStoreRating/yearLatestRelease/latestVersion. addi.com официальен (301 на co.addi.com). Сомнения: '2,7 млн клиентов' и '$420 млн финансирования' не перепроверены; Data safety Play заявляет возможную передачу данных (Location, Personal info и др.) — dataMonetization оставлен unknown.",
 "ligo": f"Проверено {D}: schema-валидация без нарушений; сайт ligo.pe отвечает 200. Сомнения: latestVersion '5.6.3' при yearLatestRelease=null — источник версии в записи не указан, согласовать не удалось; рейтинг 3.2/5 831 и '1,2 млн установок' не перепроверялись; год 2022 (ребрендинг) не проверен.",
 "izipay": f"Проверено {D}: официальный сайт — izipay.pe (в записи был неразрешающийся izipay.com.pe — исправлено; домен подтверждён ссылкой 'Website' из карточки Google Play). Принадлежность Grupo Interbank/Intercorp подтверждена страницей 'Somos izipay' (история ProcesosMC Perú → Procesos de Medios de Pago S.A. → izipay S.A.C., логотип Interbank); вопрос исследователя про Niubiz снят: Niubiz — бренд той же процессинговой компании Procesos de Medios de Pago S.A. (именно она — аккаунт разработчика в Google Play), а юрлицо бренда — izipay S.A.C. (RUC 20603235780) — developer исправлен с 'Izipay S.A.'. Google Play live: 500K+ загрузок (userScale обновлён), обновлено 2026-01-29, Data safety 'No data shared with third parties', языки Play (снимок 2023) — Spanish + English (добавлен english). App Store PE через iTunes API: 3.57★, 639 оценок, v2.5.9 от 2026-09-24. Сомнения: yearCreated 2017 — год запуска бренда по вторичным источникам (первоисточник не найден); googlePlayRating 3.1 из записи не перепроверен (в рендере live-страницы оценка не показана); multiUser='shared' ничем не подтверждён.",
 "yappy": f"Проверено {D}: schema-валидация без нарушений; исправлено написание 'Банка General' → 'Banco General' в descriptionShort. Сайт yappy.com.pa отдаёт 403 (бот-фильтр), сервер живой. Сомнения: запуск 2017 внутри приложения Banco General, отдельное приложение с 09.2023, ~1,8 млн пользователей и 34 тыс. точек не перепроверялись; ratingsCount/googlePlayRating пусты.",
}
for slug, note in notes.items():
    setv(slug, "verificationNotes", note, "примечания контролёра")

with io.open(PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(batch, f, ensure_ascii=False, indent=2)
    f.write("\n")

print("=== CHANGES ===")
for slug in [r["slug"] for r in batch]:
    if slug in changes:
        print(f"[{slug}]")
        for c in changes[slug]:
            print("   ", c)
n_fixed = sum(1 for s in changes if any(not c.startswith("verificationNotes") for c in changes[s]))
n_touched = len(changes)
print(f"records substantively fixed: {n_fixed}; records touched (incl. notes-only): {n_touched}")
