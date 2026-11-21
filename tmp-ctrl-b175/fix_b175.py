import json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
PATH = r"D:\Projects\finance-apps-directory\data\apps\batch-b175.json"
data = json.load(open(PATH, encoding="utf-8"))
recs = {r["slug"]: r for r in data}
assert len(recs) == 12

def replace_in(rec, field, old, new, must=1):
    v = rec[field]
    n = v.count(old)
    assert n == must, "%s/%s: found %d occurrences of %r, expected %d" % (rec["slug"], field, n, old[:50], must)
    rec[field] = v.replace(old, new)

# ---- Stash: prices per official site, Stride Bank, budgeting feature, pricingUrl ----
s = recs["stash"]
s["priceDetails"] = ("Подписка: Stash Growth $3/мес и Stash+ $9/мес (по странице тарифов stash.com на 2026); "
                     "в 2025–2026 сообщается о переводе пользователей на единый план $12/мес; в план входит пенсионный матчинг 3%")
s["descriptionLong"] = ("Stash объединяет брокерский счёт, банковские сервисы и пенсионные счета (Retire) в одной подписке. "
    "Пользователи инвестируют в дробные доли тысяч акций и ETF, используют готовые тематические подборки и автоматизацию регулярных взносов; "
    "фирменная механика — карта Stock-Back®, начисляющая часть расходов акциями соответствующих компаний "
    "(банковские услуги и выпуск карты — Stride Bank N.A. по данным официального сайта на 2026). "
    "В план входят автоматическое инвестирование Smart Portfolio, бюджетные инструменты и пенсионные счета.\n"
    "Приложение работает по подписке: страница тарифов на 2026 называет $3/мес (Stash Growth) и $9/мес (Stash+), "
    "при этом в 2025–2026 сообщается о переводе пользователей на единый план $12/мес. Доступно на iOS и Android. "
    "Ограничения: ориентация на пассивное долгосрочное инвестирование — сделки исполняются в торговых окнах, без развитых инструментов активного трейдинга; "
    "сервис привязан к рынку США и юридически доступен американским резидентам.")
assert s["features"] == ["goals", "investmentTracking", "autoCategorization"]
s["features"] = ["goals", "investmentTracking", "budgeting", "autoCategorization"]
assert s["integrations"] == ["Green Dot"]
s["integrations"] = ["Stride Bank"]
assert s["pricingUrl"] is None
s["pricingUrl"] = "https://www.stash.com/pricing/"

# ---- DEGIRO: client count per official site ----
d = recs["degiro"]
replace_in(d, "descriptionShort", "Более 3 млн клиентов по всей Европе.", "Свыше 2.5 млн клиентов по данным официального сайта.")

# ---- Freetrade: plans since Sep 2025, web platform, pricingUrl ----
f = recs["freetrade"]
f["priceDetails"] = ("Basic £0 (GIA, Stocks & Shares ISA, SIPP и JISA включены; сделки без комиссии, FX-сбор 0.99%); "
                     "Standard £4.99/мес при годовой оплате (£59.88/год, FX 0.59%); "
                     "Plus £9.99/мес при годовой оплате (£119.88/год, FX 0.39%)")
f["descriptionLong"] = ("Freetrade начинал как мобильное приложение (первые сделки — 2016–2017, основатель Adam Dodds) "
    "и вырос до 1.3+ млн пользователей и £3.7 млрд годовых торговых объёмов. Клиентам доступны обычный счёт (GIA), "
    "Stocks & Shares ISA с лимитом £20 000 в год, SIPP и JISA — все они включены даже в бесплатный тариф Basic; "
    "сделки без комиссии по всему списку инструментов, платные тарифы добавляют более низкий FX-сбор (0.59% и 0.39% против 0.99%), "
    "повышенный процент на неинвестированный кэш и доступ к облигациям (gilts) и взаимным фондам.\n"
    "Приложения для iOS и Android плюс веб-платформа; данные в облаке на счёте пользователя. Ограничения: рынок в основном Великобритания, "
    "веб-платформа проще брокерских десктопов для активных трейдеров; бизнес несколько лет балансировал на грани рентабельности, "
    "что сказывалось на темпе развития функций.")
assert f["platforms"] == ["android", "ios"]
f["platforms"] = ["android", "ios", "web"]
assert f["pricingUrl"] is None
f["pricingUrl"] = "https://freetrade.io/compare-plans"

# ---- Trading 212: typo ----
replace_in(recs["trading-212"], "descriptionLong", "проценты на нек инвестированный кэш", "проценты на неинвестированный кэш")

# ---- Freedom24: stray space ----
replace_in(recs["freedom24"], "descriptionShort", "Freedom Finance ( Freedom Holding", "Freedom Finance (Freedom Holding")

# sanity: all substantive replacements happened (old strings gone) — checked BEFORE notes,
# so that quotes inside verificationNotes don't trigger false positives
blob = json.dumps({r["slug"]: {k: v for k, v in r.items() if k != "verificationNotes"} for r in data}, ensure_ascii=False)
for gone in ['"Green Dot"', "Более 3 млн клиентов", "£14.99/мес", "нек инвестированный", "( Freedom", "запущена в 2019 с Green Dot"]:
    assert gone not in blob, "still present: %s" % gone

# ---- verificationNotes for all 12 ----
notes = {
"stash": "Контролёр 2026-11-03: перепроверено по официальной stash.com/pricing — статус active подтверждён, банковский партнёр Stride Bank N.A. (в integrations заменил устаревший Green Dot), userScale подтверждён («Join 5+ million people»), в features добавлен budgeting, заполнен pricingUrl. Сомнительно: на сайте в FAQ всё ещё $3/$9, а переход на единый $12/мес подтверждается только сообщениями пользователей (Reddit, сторонние обзоры); «пенсионный матчинг 3%», рейтинг Google Play 3.7 и yearCreated 2015 не перепроверены.",
"m1-finance": "Контролёр 2026-11-03: соответствие схеме проверено программно (все поля, типы, enum'ы, features) и вручную; внешняя перепроверка не проводилась. Под вопросом: цены (сбор $3/мес для счетов <$10k, M1 Plus ~$125/год), yearCreated 2015 (год основания — публичный запуск мог быть позже), рейтинги и userScale.",
"axos-invest": "Контролёр 2026-11-03: соответствие схеме проверено; по вебу не перепроверялось. Под вопросом: доступность сайта axos.com/invest, год выпуска неизвестен (null), тарифы (0.24%/год, минимум $100) заявлены исследователем без проверки в этой сессии.",
"composer": "Контролёр 2026-11-03: соответствие схеме проверено; по вебу не перепроверялось (страница composer.trade/pricing не открывалась). Под вопросом: актуальность тарифов Starter/Advanced/Pro, уместность autoCategorization в features для этой платформы, пограничность категории с «trading», статус приобретения SoFi.",
"wealthnavi": "Контролёр 2026-11-03: соответствие схеме проверено; по вебу не перепроверялось. Под вопросом: «500 000+ пользователей и свыше ¥2 трлн к 2026», ставка 1.1% и год создания 2013 не подтверждены официальным источником в этой сессии; userScale 100k-1M согласован с описанием.",
"degiro": "Контролёр 2026-11-03: перепроверено по официальному degiro.co.uk — сайт активен, принадлежность flatexDEGIRO Bank AG подтверждена; «более 3 млн клиентов» исправлено на «свыше 2.5 млн» (цифра официального сайта). Великобритания оставлена в regions: UK-сайт активно предлагает регистрацию, но сторонний источник (Investing in the Web) сообщает, что онбординг новых UK-клиентов временно недоступен — данные противоречивы. Тарифы (€1–3 за сделку, connectivity fee) не перепроверялись.",
"trading-212": "Контролёр 2026-11-03: соответствие схеме проверено; исправлена опечатка в descriptionLong («нек инвестированный» → «неинвестированный»). По вебу не перепроверялось: выручка £277.6 млн, число установок, рейтинги 4.7/4.8, ставки на кэш.",
"freetrade": "Контролёр 2026-11-03: перепроверено по freetrade.io/compare-plans (актуальная страница, сравнение от 24.03.2026): цены исправлены — Standard £4.99/мес и Plus £9.99/мес при годовой оплате вместо £5.99/£14.99; модель «сделки £3.99 на Core-рынках» устарела — сделки без комиссии на всех тарифах; подтверждено, что Basic включает ISA/SIPP/JISA; в platforms добавлен web (официально заявлена веб-платформа); pricingUrl обновлён. Сомнительно: при помесячной оплате цены могут быть выше (£5.99/£11.99 по справке); число пользователей 1.3–1.6 млн и £3.7 млрд оборота не перепроверены; страница freetrade.io/pricing содержит устаревший контент 2021 г.",
"trade-republic": "Контролёр 2026-11-03: соответствие схеме проверено; по вебу не перепроверялось. Под вопросом: «8 млн пользователей в 17 странах», проценты на кэш и наличие p2pTransfers в features не подтверждены официальным источником в этой сессии.",
"scalable-capital": "Контролёр 2026-11-03: соответствие схеме проверено; по вебу не перепроверялось. Под вопросом: тарифы PRIME €2.99 / PRIME+ €4.99, число клиентов (600k+ / €30 млрд) и рейтинги не подтверждены официальным источником в этой сессии.",
"xtb": "Контролёр 2026-11-03: соответствие схеме проверено; по вебу не перепроверялось. platforms [windows, web, android, ios] согласуется с десктопной xStation 5. Под вопросом: рейтинг GP 4.6 и 177 тыс. отзывов (в описании назван «региональным листингом»), 2.16 млн клиентов к концу 2025.",
"freedom24": "Контролёр 2026-11-03: соответствие схеме проверено; убран лишний пробел в descriptionShort. По вебу не перепроверялось: тарифы Smart/Invest, рейтинги 3.9/4.8, ~530 тыс. счетов группы, год выпуска неизвестен (null).",
}
assert set(notes) == {r["slug"] for r in data}
for r in data:
    r["verificationNotes"] = notes[r["slug"]]

with open(PATH, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(data, fh, ensure_ascii=False, indent=2)
    fh.write("\n")
print("OK: fixes applied, file rewritten")
