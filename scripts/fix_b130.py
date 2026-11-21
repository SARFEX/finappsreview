# Контролёр батча b130: применяет исправления к data/apps/batch-b130.json.
# Каждая правка проверяет ожидаемое старое значение; при расхождении — ошибка и запись не меняется.
import json, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BATCH = r"D:\Projects\finance-apps-directory\data\apps\batch-b130.json"

with open(BATCH, encoding="utf-8") as f:
    batch = json.load(f)

by_slug = {r["slug"]: r for r in batch}

# slug -> {field: (expected_old, new)}
FIXES = {
    "tellow": {
        "developer": ("Shine (бренд Tellow)", "Shine Netherlands B.V."),
        "priceDetails": (
            "Бесплатный стартовый тариф; платные тарифы (Plus с НДС-декларацией и др.); бизнес-счёт Tellow Business от €12,99/мес",
            "Gratis — €0 (платёжный счёт с нидерландским IBAN + базовая бухгалтерия); Basis — €12,99/мес; Plus — €22,99/мес (автоподача НДС-декларации, неограниченные пользователи); Compleet — €69,99/мес (личный бухгалтер, все декларации). Цены за месяц при годовой оплате, без НДС",
        ),
        "pricingUrl": ("https://www.tellow.nl", "https://www.tellow.nl/prijs"),
        "userScale": ("unknown", "100k-1M"),
        "languages": (["нидерландский"], ["нидерландский", "english"]),
        "multiUser": ("no", "teams"),
        "features": (
            ["invoicing", "expenseTracking", "incomeTracking", "receiptScanning", "manualTransactions", "taxFiling", "autoCategorization"],
            ["invoicing", "expenseTracking", "incomeTracking", "receiptScanning", "manualTransactions", "taxFiling", "autoCategorization", "timeTracking"],
        ),
        "integrations": (["bol.com"], ["bol.com", "Belastingdienst", "KVK"]),
        "supportChannels": (["help-center", "email"], ["help-center", "email", "chat", "phone"]),
        "appStoreRating": (None, 4.37),
        "ratingsCount": (None, 1224),
        "yearLatestRelease": (None, 2026),
        "latestVersion": (None, "3.3.0"),
        "verificationNotes": (
            None,
            "Контроль 02.11.2026: схема пройдена; tellow.nl и /prijs проверены — разработчик Shine Netherlands B.V., тарифы €0/12,99/22,99/69,99 в месяц (без НДС), 150 000+ пользователей, языки NL и EN, в Plus несколько пользователей и бухгалтерский портал. iTunes API: v3.3.0 (27.05.2026), App Store 4,37 (1224 оценки). Не проверено: Google Play, интеграция bol.com, отсутствие публичного API; 2016 — старт в программе Rabobank, iOS-версия с 31.01.2017.",
        ),
    },
    "bitvavo": {
        "appStoreRating": (None, 4.66),
        "ratingsCount": (27500, 75798),
        "supportChannels": (None, ["help-center", "chat", "email"]),
        "languages": (
            ["нидерландский", "english"],
            ["нидерландский", "english", "français", "deutsch", "italiano", "português", "español"],
        ),
        "yearLatestRelease": (None, 2026),
        "latestVersion": (None, "2.132.0"),
        "verificationNotes": (
            None,
            "Контроль 02.11.2026: схема пройдена; bitvavo.com из сети контролёра недоступен (403), факты по прессе/поддержке: MiCA-лицензия AFM (июнь 2025) и 2 млн+ пользователей подтверждены, входные комиссии 0,15%/0,25% подтверждены; поддержка — help-center, чат 24/7, email. iTunes API: iOS v2.132.0 (02.11.2026), 4,66 (48 298 оценок), языки NL/EN/FR/DE/IT/PT/ES. ratingsCount = 48 298 (App Store) + 27 500 (Google Play, не перепроверено). Сомнения: число активов (350–400+ расходится по источникам), комиссии стейкинга 10–40/50–80%, «27 стран ЕС» (встречается 25) — не перепроверены.",
        ),
    },
    "aangifte-inkomstenbelasting-belastingdienst": {
        "name": ("Aangifte Inkomstenbelasting (Belastingdienst)", "Aangifte Inkomstenbelasting"),
        "latestVersion": ("7.0.0", "8.0.0"),
        "appStoreRating": (4.7, 4.69),
        "ratingsCount": (151000, 151526),
        "verificationNotes": (
            None,
            "Контроль 02.11.2026: iTunes API (App Store NL) — официальное имя «Aangifte Inkomstenbelasting» (скобка была редакторской), seller Belastingdienst, v8.0.0 (22.09.2026), рейтинг 4,69, 151 526 оценок (в записи было ~151 000), первый релиз 05.02.2020 — yearCreated 2020 подтверждён, iPad поддерживается, yearLatestRelease 2026 подтверждён. Не проверено: рейтинг Google Play (в записи null).",
        ),
    },
    "lysa": {
        "regions": (["Швеция", "Дания", "Германия"], ["Швеция", "Дания", "Финляндия", "Германия"]),
        "descriptionLong": (
            "SUBSTR:Сервис также работает в Дании (с 2021) и Германии (с 2022).",
            "Сервис также работает в Дании и Финляндии (с 2021) и в Германии (с декабря 2022).",
        ),
        "appStoreRating": (4.8, 4.76),
        "ratingsCount": (None, 14631),
        "yearLatestRelease": (None, 2026),
        "latestVersion": (None, "2.107.1"),
        "verificationNotes": (
            None,
            "Контроль 02.11.2026: lysa.se — 225 000+ клиентов, App Store 4,8, Trustpilot 4,7, приложения iOS/Android и веб; lysa.fi отвечает 200, в футере страны Danmark/Deutschland — в регионы добавлена Финляндия; запуски: Дания/Финляндия 2021, Германия 12.2022 (пресса). iTunes API: v2.107.1 (02.11.2026), 4,76 (14 631), релиз приложения 07.11.2023 подтверждён. Сомнения: минимальный взнос 1000 SEK не подтверждён, разбивка комиссии 0,24%+0,11% не перепроверена (средние ~0,35% подтверждены), языки кроме шведского не проверены.",
        ),
    },
    # Остальные записи: только notes по итогам схема-контроля (без правок данных).
    "activobank": {
        "verificationNotes": (
            None,
            "Контроль 02.11.2026: схема-валидация пройдена, activobank.pt отвечает 200. Рейтинги 4,8/4,5, счётчик 35 000 оценок, userScale и год выпуска приложения не перепроверены по вебу; e2eEncryption=no — вывод контролёра, явного заявления нет.",
        ),
    },
    "amdax": {
        "verificationNotes": (
            None,
            "Контроль 02.11.2026: схема-валидация пройдена, amdax.com отвечает 200. Vault-модель, сбор ~0,6%/год, проект AMBTS (2025) и год последнего релиза 2026 не перепроверены по вебу; api/dataExport — неизвестные (null/unknown).",
        ),
    },
    "itsme": {
        "verificationNotes": (
            None,
            "Контроль 02.11.2026: схема-валидация пройдена. features и languages оставлены пустыми — подтверждённых данных нет. Заявления 7–8 млн пользователей и состав интеграций не перепроверены по вебу.",
        ),
    },
    "bolero": {
        "verificationNotes": (
            None,
            "Контроль 02.11.2026: схема-валидация пройдена, bolero.be отвечает 200. Рейтинги 4,6/4,3 (3 800 оценок), снижение комиссий июня 2025, Trustpilot ~2/5 и год создания не перепроверены по вебу.",
        ),
    },
    "keytrade-bank": {
        "verificationNotes": (
            None,
            "Контроль 02.11.2026: схема-валидация пройдена, keytradebank.be отвечает 200. Сомнения: yearCreated 1998 — год запуска сервиса (VMS-Keytrade), а не приложения; feature p2pTransfers официальным источником не подтверждён; ratings не заполнены.",
        ),
    },
    "billit": {
        "verificationNotes": (
            None,
            "Контроль 02.11.2026: схема-валидация пройдена, billit.eu отвечает 200. Цены ~€16–49/мес — из сторонних сравнений (помечено в записи), рейтинги 3,4 (80 оценок) и годовые данные не перепроверены по вебу.",
        ),
    },
    "avanza": {
        "verificationNotes": (
            None,
            "Контроль 02.11.2026: схема-валидация пройдена; сайт из сети контролёра не открылся (таймаут), но по iTunes API приложение живое: v6.25.0 (29.10.2026), App Store 4,61 (56 498 оценок). Значения записи не обновлялись — перепроверить при актуализации; googlePlayRating/ratingsCount не заполнены.",
        ),
    },
    "nordnet": {
        "verificationNotes": (
            None,
            "Контроль 02.11.2026: схема-валидация пройдена, nordnet.se отвечает 200. Сомнение: «более 1 млн клиентов» выглядит занижением для 2026 (по данным самой записи только в Дании 527 800) — не перепроверено по вебу; рейтинги 4,5/4,0 и счётчик 31 700 не перепроверены.",
        ),
    },
}

errors = []
applied = {}
for slug, fixes in FIXES.items():
    rec = by_slug.get(slug)
    if rec is None:
        errors.append(f"{slug}: запись не найдена")
        continue
    for field, (old, new) in fixes.items():
        cur = rec.get(field)
        if isinstance(old, str) and old.startswith("SUBSTR:"):
            frag = old[len("SUBSTR:"):]
            if not isinstance(cur, str) or frag not in cur:
                errors.append(f"{slug}.{field}: фрагмент не найден: {frag!r}")
                continue
            rec[field] = cur.replace(frag, new)
        elif cur != old:
            errors.append(f"{slug}.{field}: ожидалось {old!r}, найдено {cur!r}")
            continue
        else:
            rec[field] = new
        applied.setdefault(slug, []).append(field)

if errors:
    print("ОШИБКИ — файл НЕ изменён:")
    for e in errors:
        print(" -", e)
    sys.exit(1)

with open(BATCH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(batch, f, ensure_ascii=False, indent=2)
    f.write("\n")

total_changed = sum(len(v) for v in applied.values())
substantive = [s for s, fl in applied.items() if set(fl) - {"verificationNotes"}]
print(f"Применено правок: {total_changed} в {len(applied)} записях")
print(f"Записи с исправлениями данных (кроме notes): {len(substantive)}: {', '.join(substantive)}")
for s, fl in applied.items():
    print(f" - {s}: {', '.join(fl)}")
