# -*- coding: utf-8 -*-
"""Controller fixes for batch-b114: slug typos, Itau store metrics, CAIXA Play rating, grammar, verification notes."""
import json

PATH = r"D:\Projects\finance-apps-directory\data\apps\batch-b114.json"

with open(PATH, encoding="utf-8") as f:
    batch = json.load(f)

by_slug = {r["slug"]: r for r in batch}

# 1) Itau: slug truncation + App Store metrics from BR storefront (iTunes Lookup API, 2026-11-02)
itau = by_slug["ita"]
itau["slug"] = "banco-itau"
itau["appStoreRating"] = 4.7          # API: averageUserRating 4.69639 (BR)
itau["ratingsCount"] = 3270802        # API: userRatingCount (BR); было 48 865 — другой регион стора

# 2) CAIXA Tem: fill Google Play rating (web search: 3,9 stars, ~5.97M ratings; direct Play fetch failed)
by_slug["caixa-tem"]["googlePlayRating"] = 3.9

# 3) BBVA: slug typo + grammar in long description
bbva = by_slug["bbva-mxico"]
bbva["slug"] = "bbva-mexico"
bad = "а также операциям с картами и счетами через профиль пользователя"
good = "а также операции с картами и счетами через профиль пользователя"
assert bad in bbva["descriptionLong"], "BBVA grammar fragment not found"
bbva["descriptionLong"] = bbva["descriptionLong"].replace(bad, good)

notes = {
    "banco-itau": "Перепроверено 2026-11-02 по iTunes Lookup API (стор BR) и странице App Store: название, разработчик Itaú Unibanco S.A., сайт itau.com.br, бесплатно, версия 7.154.0 (релиз 27.10.2026), первый релиз 25.10.2011, iOS 15+, закрытый код — совпадает. Исправлено: slug «ita»→«banco-itau»; appStoreRating 4.66→4.7 и ratingsCount 48 865→3 270 802 (прежние значения, видимо, из другого региона стора; в бразильском — 3,27 млн). googlePlayRating остался null — прямой доступ к Google Play не удался (таймаут).",
    "caixa-tem": "Перепроверено 2026-11-02 по iTunes Lookup API (BR): название, разработчик Caixa Econômica Federal, appStoreRating 4.45, ~2,86 млн оценок, версия 1.91.47, первый релиз 09.04.2020, релиз 07.10.2026, iOS 15.1+, бесплатно — совпадает. Заполнен googlePlayRating 3.9 (по данным поиска: Google Play ~3,9★, ~5,97 млн оценок, 100+ млн загрузок; прямой доступ к Play не удался). По схеме замечаний нет.",
    "stori": "Проверено соответствие схеме (все 42 поля, типы, enums, features, platforms, openSource-логика) — замечаний нет. Сомнение: developer «Powerup Technology Inc. (Stori)» и yearCreated 2019 веб-перепроверкой не подтверждены; googlePlayRating не заполнен, хотя приложение в Google Play есть.",
    "spin-by-oxxo": "Перепроверено 2026-11-02 по iTunes Lookup API (MX): название, продавец CADENA SERYS DE RECOLECCION SA DE CV, рейтинг 4.79, 176 904 оценки, версия 17.7.12 (релиз 20.10.2026), первый релиз 26.02.2021, iOS 15.6+, бесплатно — всё совпадает; сайт spinbyoxxo.com отвечает (HTTP 200); код закрыт. Замечаний нет.",
    "banorte": "Проверено соответствие схеме — замечаний нет. Ключевые факты (yearCreated 2010, версия 7.17.3.53792, рейтинги) веб-перепроверкой не подтверждены; googlePlayRating не заполнен, хотя приложение в Google Play есть.",
    "bbva-mexico": "Исправлено контролёром: slug «bbva-mxico»→«bbva-mexico» (опечатка) и грамматика в descriptionLong («операциям»→«операции»). По схеме остальное ок; факты о 27 млн цифровых клиентов и версиях веб-перепроверкой не подтверждены.",
    "naranja-x": "Проверено соответствие схеме — замечаний нет. Сомнения: интеграция «Tapi» и yearCreated 2019 не перепроверены; googlePlayRating не заполнен, хотя приложение в Google Play есть.",
    "chek": "Проверено соответствие схеме — замечаний нет; статус unknown оправдан. Сайт chek.cl не отвечал на дату сбора и при моей проверке 2026-11-02 (curl: HTTP 000); год запуска 2019, платформы и изменения тарифов 2026 года веб-перепроверкой не подтверждены; рейтинги null обоснованы.",
    "lulo-bank": "Проверено соответствие схеме — замечаний нет. Сомнения: заявленные ставки (до 9,5% E.A.), год 2021 и ~650 тыс. клиентов не перепроверены; googlePlayRating не заполнен, хотя приложение в Google Play есть.",
    "bancolombia": "Проверено соответствие схеме — замечаний нет. Сомнения: дата запуска 08.01.2025, закрытие старого приложения в марте 2025 и рейтинг 3.59 не перепроверены; googlePlayRating не заполнен, хотя приложение в Google Play есть.",
    "ueno-bank": "Проверено соответствие схеме — замечаний нет. Сомнения: latestVersion 25.7.1 при yearLatestRelease 2026 — нумерация версии скорее указывает на 2025 год; интеграция «Pix» и данные по Banco Visión не перепроверены.",
    "prex": "Проверено соответствие схеме — замечаний нет. Сомнения: yearCreated 2014, регионы (Уругвай, Аргентина, Чили) и ~5 млн пользователей не перепроверены; googlePlayRating не заполнен, хотя приложение в Google Play есть.",
}

by_slug["stori"]["verificationNotes"] = notes["stori"]
by_slug["banorte"]["verificationNotes"] = notes["banorte"]
by_slug["naranja-x"]["verificationNotes"] = notes["naranja-x"]
by_slug["chek"]["verificationNotes"] = notes["chek"]
by_slug["lulo-bank"]["verificationNotes"] = notes["lulo-bank"]
by_slug["bancolombia"]["verificationNotes"] = notes["bancolombia"]
by_slug["ueno-bank"]["verificationNotes"] = notes["ueno-bank"]
by_slug["prex"]["verificationNotes"] = notes["prex"]
itau["verificationNotes"] = notes["banco-itau"]
by_slug["caixa-tem"]["verificationNotes"] = notes["caixa-tem"]
by_slug["spin-by-oxxo"]["verificationNotes"] = notes["spin-by-oxxo"]
bbva["verificationNotes"] = notes["bbva-mexico"]

changed = ["ita→banco-itau (slug, appStoreRating, ratingsCount, notes)", "caixa-tem (googlePlayRating, notes)",
           "bbva-mxico→bbva-mexico (slug, grammar, notes)"] + [s for s in ("stori", "banorte", "spin-by-oxxo",
           "naranja-x", "chek", "lulo-bank", "bancolombia", "ueno-bank", "prex")]

with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(batch, f, ensure_ascii=False, indent=2)
    f.write("\n")

print("updated records:", len(changed))
print("; ".join(changed))
