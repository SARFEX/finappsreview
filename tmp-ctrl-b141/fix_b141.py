# -*- coding: utf-8 -*-
# Controller fixes for batch-b141 (run: python -I tmp-ctrl-b141/fix_b141.py)
# Every change asserts the expected old value first; aborts on any mismatch.
import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

PATH = "D:/Projects/finance-apps-directory/data/apps/batch-b141.json"
batch = json.load(open(PATH, encoding="utf-8"))
by_slug = {r["slug"]: r for r in batch}
changes = []

def setv(slug, field, old, new):
    rec = by_slug[slug]
    assert rec.get(field) == old, f"{slug}.{field}: expected {old!r}, got {rec.get(field)!r}"
    rec[field] = new
    changes.append(f"{slug}.{field}")

def repl(slug, field, old_sub, new_sub):
    rec = by_slug[slug]
    v = rec.get(field)
    assert isinstance(v, str) and old_sub in v, f"{slug}.{field}: substring not found: {old_sub[:60]!r}"
    rec[field] = v.replace(old_sub, new_sub)
    changes.append(f"{slug}.{field}(substr)")

# ---------- 1. Точка (глубокая проверка) ----------
repl("tochka", "descriptionShort",
     "Мобильное и веб-приложение банка «Точка»",
     "Мобильное (Android) и веб-приложение банка «Точка»")
repl("tochka", "descriptionLong",
     "Ограничения: сервис ориентирован на предпринимателей РФ, в App Store приложение удалялось в 2022 году на фоне санкций; физлицам без бизнеса функциональность не подходит.",
     "Ограничения: сервис ориентирован на предпринимателей РФ; мобильного приложения для iOS в App Store нет (удалено в 2022 году на фоне санкций и по состоянию на ноябрь 2026 не возвращено — сайт предлагает клиентам iPhone пользоваться веб-банком через Safari); Android-версия распространяется через RuStore, APK с сайта, AppGallery и Galaxy Store, в Google Play её нет; физлицам без бизнеса функциональность не подходит. У банка есть публичный API (developers.tochka.com).")
setv("tochka", "api", "unknown", "yes")
setv("tochka", "audience", ["предприниматели", "фрилансеры", "малый бизнес"], ["малый бизнес", "фрилансеры"])
setv("tochka", "verificationNotes", None,
     "Контроль 2026-11-02: сайт tochka.com работает; по стр. tochka.com/rko/app Android-версия распространяется через RuStore/APK/AppGallery/Galaxy Store (в Google Play её нет), для iOS приложения в App Store нет — сайт предлагает веб-банк через Safari, поэтому platforms оставлены android+web. Публичный API подтверждён (developers.tochka.com) → api=yes. Год 2015 и собственная лицензия с января 2023 подтверждены (pravo.ru). audience нормализована под словарь схемы («предприниматели» → «малый бизнес»). Google Play из среды контроля недоступен.")

# ---------- 2. Ак Барс Онлайн (только проверка по схеме) ----------
setv("ak-bars-onlayn", "verificationNotes", None,
     "Контроль 2026-11-02: валидация по схеме (scripts/ctrl_b141_validate.py) без замечаний; факты (версия 3.221.2, PWA с сентября 2025, более 1 млн установок в RuStore) по вебу не перепроверялись — Google Play из среды контроля недоступен.")

# ---------- 3. ПСБ ----------
setv("psb", "audience", ["физлица", "малый бизнес"], ["физлица"])
setv("psb", "verificationNotes", None,
     "Контроль 2026-11-02: валидация по схеме без замечаний; audience скорректирована — запись описывает розничное приложение, для малого бизнеса у банка отдельное «ПСБ Бизнес» (это следует из текста самой записи). Факты по вебу не перепроверялись (Google Play недоступен из среды контроля).")

# ---------- 4. УБРиР (только проверка по схеме) ----------
setv("ubrir", "verificationNotes", None,
     "Контроль 2026-11-02: валидация по схеме без замечаний; версия 5.60.1, год релиза 2026, рейтинг RuStore 3,6 и детали санкционных ограничений взяты у исследователя и по вебу не перепроверялись.")

# ---------- 5. Хоум Банк (только проверка по схеме) ----------
setv("houm-bank", "verificationNotes", None,
     "Контроль 2026-11-02: валидация по схеме без замечаний; версия 9.10.0 (RuStore), переименование банка 2023 года и предостережение о тёзке-приложении в Google Play не перепроверялись; год последнего релиза неизвестен (null).")

# ---------- 6. Halyk (свежие данные App Store, iTunes API KZ) ----------
setv("halyk-bank", "name", "Halyk Kazakhstan (Homebank)", "Halyk Kazakhstan")
setv("halyk-bank", "website", "https://www.halykbank.kz", "https://www.homebank.kz")
setv("halyk-bank", "appStoreRating", 4.4, 4.64)
setv("halyk-bank", "latestVersion", None, "7.21.0")
repl("halyk-bank", "descriptionLong",
     "Приложение Homebank от Halyk (в Google Play — «Halyk Kazakhstan»)",
     "Приложение Halyk Kazakhstan (до ребрендинга — Homebank)")
repl("halyk-bank", "descriptionLong",
     "Оценки: 4,2 в Google Play (~468 тыс. оценок), 4,4 в App Store.",
     "Оценки: 4,2 в Google Play (~468 тыс. оценок), 4,6 в App Store (ноябрь 2026).")
setv("halyk-bank", "verificationNotes", None,
     "Контроль 2026-11-02 (iTunes API, KZ): «Halyk Kazakhstan» v7.21.0 от 2026-10-30, App Store 4,64 (113 778 оценок) → обновлены name (как в сторах, без пояснения в скобках), appStoreRating, latestVersion; сайт заменён на homebank.kz — домен из карточки App Store (sellerUrl). Google Play 4,2/~468 тыс. оценок — из данных исследователя, из среды контроля недоступен; 8,6 млн MAU (H1 2026) не перепроверено.")

# ---------- 7. Jusan → Alatau City Bank (глубокая проверка) ----------
setv("jusan", "name", "Jusan", "Alatau City Bank")
setv("jusan", "yearCreated", 2019, None)
setv("jusan", "yearLatestRelease", 2025, 2026)
setv("jusan", "latestVersion", None, "4.37.0")
setv("jusan", "appStoreRating", None, 4.77)
setv("jusan", "ratingsCount", None, 29869)
setv("jusan", "languages", ["русский", "қазақша"], ["русский", "қазақша", "english"])
setv("jusan", "descriptionShort",
     "Мобильный банк Jusan (АО «Alatau City Bank», до 2025 года — First Heartland Jusan Bank). Карты, переводы по QR, платежи и накопительные продукты. С середины 2025 года банк и приложение ребрендированы в Alatau City Bank.",
     "Alatau City Bank (до 2025 года — Jusan) — мобильный банк АО «Alatau City Bank» в Казахстане. Карты, переводы по QR, платежи и накопительные продукты, общие счета для нескольких человек. Приложение в магазинах называется «Alatau City Bank».")
setv("jusan", "descriptionLong",
     "Банк возник в 2019 году на базе Цеснабанка под брендом Jusan Bank (АО «First Heartland Jusan Bank»); в 2020 году в экосистему вошёл АТФБанк. В октябре 2024 года банк представил полностью обновлённое приложение с общими счетами для нескольких человек (например, семьи) и улучшенными платежами. Летом 2025 года банк переименован в АО «Alatau City Bank», приложение в Google Play называется «Alatau City Bank: online bank» (пакет kz.tsb.app24).\nПриложение бесплатное; банковские услуги — по тарифам банка. Оценка в Google Play — 3,9. Ориентирован на частных клиентов Казахстана.",
     "Банк — правопреемник Цеснабанка (основан в 1992 году): в 2020 году Цеснабанк переименован в АО «First Heartland Jusan Bank» (бренд Jusan Bank), в том же 2020 году в экосистему вошёл АТФБанк. В октябре 2024 года банк выпустил полностью обновлённое приложение с общими счетами для нескольких человек (например, семьи) и улучшенными платежами. В мае–июне 2025 года банк переименован в АО «Alatau City Bank»; приложение в магазинах называется «Alatau City Bank: Онлайн-Банк» (Google Play — «Alatau City Bank: online bank», пакет kz.tsb.app24).\nПриложение бесплатное; банковские услуги — по тарифам банка. Оценки: 4,8 в App Store (около 30 тыс. оценок, ноябрь 2026), в Google Play — 3,9. Ориентирован на частных клиентов Казахстана.")
setv("jusan", "verificationNotes", None,
     "Контроль 2026-11-02: переименование Jusan Bank → Alatau City Bank подтверждено (май–июнь 2025; kapital.kz, informburo.kz); Цеснабанк переименован в Jusan Bank в 2020, а не в 2019 (основан в 1992) → yearCreated=null. App Store (KZ, iTunes API): «Alatau City Bank: Онлайн-Банк» v4.37.0 от 2026-11-01, 4,77 (29 869 оценок), языки EN/KK/RU → обновлены name, версии, рейтинг, добавлен english. Сайт оставлен jusan.kz (sellerUrl карточки App Store; редиректит на alataucitybank.kz — проверено curl). Google Play 3,9 и функция общих счетов (sharedAccess) не перепроверены (Play из среды недоступен).")

# ---------- 8. ForteApp (свежие данные App Store, iTunes API KZ) ----------
setv("fortebank", "website", "https://fortebank.kz", "https://forte.kz")
setv("fortebank", "appStoreRating", 4.7, 4.84)
setv("fortebank", "ratingsCount", None, 30780)
setv("fortebank", "latestVersion", None, "1.33.0")
setv("fortebank", "yearLatestRelease", 2025, 2026)
repl("fortebank", "descriptionLong",
     "Оценки: 4,7 в App Store (167 оценок), около 4,9 в Google Play по данным СМИ. Рассчитан на клиентов из Казахстана.",
     "Оценка в App Store — 4,8 (около 31 тыс. оценок, ноябрь 2026); «около 4,9 в Google Play по данным СМИ» из среды контроля не подтверждается. Рассчитан на клиентов из Казахстана.")
setv("fortebank", "verificationNotes", None,
     "Контроль 2026-11-02 (iTunes API, KZ): «ForteApp: Кошелёк в смартфоне» v1.33.0 от 2026-10-15, App Store 4,84 (30 780 оценок) → обновлены рейтинг, версия, год релиза, ratingsCount; «167 оценок» в описании устарели. Сайт заменён на forte.kz — домен из карточки App Store (sellerUrl; отвечает 200 без редиректа), fortebank.kz — корпоративный сайт банка. Google Play недоступен из среды контроля.")

# ---------- 9. Privat24 (глубокая проверка) ----------
setv("privat24", "website", "https://www.privatbank.ua", "https://privatbank.ua")
setv("privat24", "languages", ["українська", "русский", "english"], ["українська", "english"])
setv("privat24", "appStoreRating", None, 4.88)
setv("privat24", "ratingsCount", None, 497628)
setv("privat24", "yearLatestRelease", None, 2026)
setv("privat24", "latestVersion", None, "110")
setv("privat24", "audience", ["физлица", "фрилансеры", "предприниматели"], ["физлица", "фрилансеры", "малый бизнес"])
repl("privat24", "descriptionLong",
     "Приложение бесплатное; банковские услуги — по тарифам ПриватБанка.",
     "Приложение бесплатное; банковские услуги — по тарифам ПриватБанка. Русский язык удалён из интерфейса в октябре 2022 года; сейчас интерфейс — украинский и английский.")
setv("privat24", "verificationNotes", None,
     "Контроль 2026-11-02 (iTunes API, UA): «Privat24 – mobile bank» v110 от 2026-10-16, App Store 4,88 (497 628 оценок), языки EN+UK → обновлены languages (русского нет; удаление русского языка в октябре 2022 подтверждено itc.ua), рейтинг, версия, год релиза, ratingsCount. Сайт исправлен на privatbank.ua без www (sellerUrl; напрямую из среды контроля сайт не открылся — SSL-ошибка). Google Play недоступен; yearCreated=2010 и «более 20 млн клиентов» не перепроверены.")

# ---------- 10. TBC (свежие данные App Store, iTunes API GE; crypto подтверждён) ----------
setv("tbc-bank", "appStoreRating", 4.9, 4.89)
setv("tbc-bank", "ratingsCount", None, 110685)
setv("tbc-bank", "latestVersion", None, "8.67.0")
setv("tbc-bank", "yearLatestRelease", None, 2026)
repl("tbc-bank", "descriptionLong",
     "Оценки: 4,8 в Google Play и 4,9 в App Store (336 оценок).",
     "Оценки: 4,8 в Google Play и 4,9 в App Store (около 111 тыс. оценок, ноябрь 2026).")
setv("tbc-bank", "verificationNotes", None,
     "Контроль 2026-11-02 (iTunes API, GE): «TBC Bank» v8.67.0 от 2026-11-02, App Store 4,89 (110 685 оценок) → обновлены рейтинг, ratingsCount, версия, год релиза; «336 оценок» в описании устарели. cryptoSupport подтверждён: покупка/продажа криптовалют в приложении с Bybit (The Paypers, май 2026; страница tbcbank.ge/en/crypto — до 60 активов, от $1; прямой fetch страницы даёт JS-заглушку). Google Play 4,8 не перепроверен (Play недоступен).")

# ---------- 11. BOG (свежие данные App Store, iTunes API GE) ----------
setv("bank-of-georgia", "appStoreRating", 4.8, 4.64)
setv("bank-of-georgia", "latestVersion", None, "8.39.0")
setv("bank-of-georgia", "yearLatestRelease", None, 2026)
repl("bank-of-georgia", "descriptionLong",
     "в App Store — 4,8 (8,4 тыс. оценок)",
     "в App Store — 4,6 (около 4,1 тыс. оценок, ноябрь 2026)")
setv("bank-of-georgia", "verificationNotes", None,
     "Контроль 2026-11-02 (iTunes API, GE): «Bank of Georgia» v8.39.0 от 2026-10-29, App Store 4,64 (4 139 оценок) → обновлены appStoreRating (было 4,8), версия, год релиза; «8,4 тыс. оценок» в описании устарели. ratingsCount=39000 — счётчик Google Play из данных исследователя; Play из среды контроля недоступен. Пакет ge.bog.mobilebank (в описании) не перепроверен; в App Store bundle — ge.bog.mobilebank2.")

# ---------- 12. Prior Online (только проверка по схеме) ----------
setv("priorbank", "verificationNotes", None,
     "Контроль 2026-11-02: валидация по схеме без замечаний; версия 3.48.9, требования Android 8+/iOS 12+ и эпизод с исчезновением из Google Play не перепроверялись (Play из среды контроля недоступен).")

# ---------- write ----------
with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(batch, f, ensure_ascii=False, indent=2)
    f.write("\n")

print(f"changed fields: {len(changes)}")
for c in changes:
    print(" -", c)
