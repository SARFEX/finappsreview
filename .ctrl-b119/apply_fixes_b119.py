# -*- coding: utf-8 -*-
import json

PATH = "D:/Projects/finance-apps-directory/data/apps/batch-b119.json"

with open(PATH, encoding="utf-8") as f:
    data = json.load(f)

by_slug = {r["slug"]: r for r in data}
assert len(by_slug) == len(data) == 12

def replace_in(record, key, old, new):
    s = record[key]
    assert old in s, f"NOT FOUND in {record['slug']}.{key}: {old[:60]!r}"
    record[key] = s.replace(old, new, 1)

# ---------- Oportun ----------
r = by_slug["oportun"]
replace_in(r, "descriptionLong",
    "до 10%principal",
    "до 10% principal")
r["appStoreRating"] = 4.74
r["googlePlayRating"] = 3.9
r["ratingsCount"] = 48400
r["yearLatestRelease"] = 2026
r["latestVersion"] = "4.169.0"
r["userScale"] = "1M-10M"
r["minRequirements"] = "iOS 15.6+ (по данным App Store)"
r["verificationNotes"] = ("Контроль 02.11.2026, проверено вебом: цены подтверждены официальным сайтом "
    "oportun.com/savings/ («$3.99/month ($47.88 billed annually) or $5.99/month after trial», 30-дневный триал) "
    "и карточкой Google Play (digit.android). Рейтинги заполнены по официальным данным: App Store 4.74 "
    "(289 207 оценок, iTunes Lookup API, id 1011935076), Google Play 3.9 (48.4K отзывов, обновлено 03.09.2026, "
    "1M+ загрузок → userScale 1M-10M). latestVersion 4.169.0 — текущая версия iOS от 27.10.2026; "
    "yearLatestRelease 2025→2026. Сомнительно: e2eEncryption=no — в сторе заявлено только шифрование при передаче, "
    "E2E не упоминается; dataMonetization оставлен unknown (Play заявляет обмен данными с третьими лицами, но "
    "маркетинговую передачу между аффилиатами — только с согласия пользователя).")

# ---------- Cumplo ----------
r = by_slug["cumplo"]
replace_in(r, "descriptionLong",
    "Заявлено более $3 млрд профинансированных средств для 3 500+ pymes.",
    "По данным сайта, профинансировано более $3,5 млрд для 7 400+ компаний (200 000+ операций, заявленный дефолт 0,63%).")
r["regions"] = ["Чили", "Мексика", "Перу"]
r["verificationNotes"] = ("Контроль 02.11.2026, проверено вебом: сайт cumplo.com активен, статус active подтверждён "
    "(новостей о закрытии нет; в 2026 закрылась другая чилийская финтех-компания — Kredito). Обновлены показатели с "
    "официального сайта ($3,5 млрд и 7 400+ компаний вместо заявленных $3 млрд и 3 500+ pymes) и регионы: сайт ведёт "
    "версии Chile/Perú/México/US, операция в Мексике подтверждена LatamFintech (фонд $40M); версия для США существует, "
    "статус работы в США не подтверждён — в regions не включён. Минимальный вход ~100 000 CLP соответствует сайту "
    "(«desde $100K»). Не проверялось: актуальные комиссии платформы, юридическое имя (Cumplo S.A.), год последнего "
    "релиза веб-платформы (2025 — оценка исследователя).")

# ---------- Spring Financial ----------
r = by_slug["spring-financial"]
replace_in(r, "descriptionLong",
    "Spring Financial Inc. (основана в 2014 году в Ванкувере, Канада; аффилирована с канадским кредитором Cash Money) специализируется",
    "Spring Financial Inc. (основана в 2016 году в Ванкувере, Канада; входит в Canada Drives Group) специализируется")
replace_in(r, "descriptionLong",
    "Программа критикуется (BBB, Reddit) как дорогой способ построения кредита, поскольку реальная ссуда не выдаётся.",
    "Программа критикуется (BBB, Reddit) как дорогой способ построения кредита, поскольку реальная ссуда не выдаётся; "
    "по соглашению с регулятором Consumer Protection BC около 65 000 заёмщиков получили право на возврат средств из-за "
    "вводящего в заблуждение маркетинга SSL-займов (период апрель 2016 — март 2021; публичный резонанс — февраль 2026).")
r["yearCreated"] = 2016
r["appStoreRating"] = 4.11
r["yearLatestRelease"] = 2026
r["latestVersion"] = "2.0.22"
r["minRequirements"] = "iOS 15.6+ (приложение Bloom, по данным App Store)"
r["verificationNotes"] = ("Контроль 02.11.2026, проверено вебом: год выпуска исправлен 2014→2016 (соглашение с Consumer "
    "Protection BC покрывает SSL-займы, продававшиеся с 08.04.2016; блог компании — «since 2016»; 2014 — год материнской "
    "Canada Drives). Аффилиация с Cash Money не подтвердилась, заменена на Canada Drives Group (подтверждено Global News, "
    "аффидевитом сооснователя Canada Drives и приказами BCFSA). Добавлены возвраты ~65 000 заёмщиков (CPBC, CTV). "
    "Bloom запущен 08.01.2025 (Businesswire), Premium $11.99/мес подтверждена. Рейтинг App Store (Канада) 4.11 при 320 "
    "оценках — iTunes Lookup API (продавец Bloom App Inc., версия 2.0.22 от 26.10.2026 → yearLatestRelease 2026). "
    "Сомнительно: рейтинг Google Play Bloom (com.springfinancial.bloom) извлечь не удалось — оставлен null; "
    "ставки займов от 9,99% и лимиты $500–$35 000 не перепроверялись.")

# ---------- Остальные 9 записей: примечания по результатам формальной проверки ----------
by_slug["mindbody"]["verificationNotes"] = ("Контроль 02.11.2026, формальная проверка по criteria.json пройдена (состав "
    "полей, типы, allowedValues, features). Категория payments оставлена: соответствует конвенции каталога — Toast и "
    "ServiceTitan (batch-b118) тоже payments, отдельного значения для вертикального SaaS в enum нет. Веб-проверка не "
    "выполнялась: цены Starter от $79/мес, рейтинг Google Play 4.9 и год релиза 2026 не перепроверены.")
by_slug["ibotta-2"]["verificationNotes"] = ("Контроль 02.11.2026, формальная проверка по criteria.json пройдена. Slug "
    "ibotta-2 корректен: ibotta уже занят в batch-b106.json. Веб-проверка не выполнялась: рейтинги 4.8/4.5, 721 000 "
    "оценок и модель free (без премиум-тарифа) не перепроверены.")
by_slug["qoins"]["verificationNotes"] = ("Контроль 02.11.2026, формальная проверка по criteria.json пройдена. Статус "
    "discontinued согласован с описанием закрытия (объявление о прекращении работы с 04.06.2023) — противоречия "
    "«active у закрытого продукта» нет. Веб-проверка факта закрытия и неработоспособности сайта qoins.io не выполнялась.")
by_slug["xepelin"]["verificationNotes"] = ("Контроль 02.11.2026, формальная проверка по criteria.json пройдена, "
    "противоречий не найдено. Веб-проверка не выполнялась: платформы [web], заявление «аналитическая платформа "
    "бесплатна» и статус active не перепроверены.")
by_slug["jar"]["verificationNotes"] = ("Контроль 02.11.2026, формальная проверка по criteria.json пройдена (все features "
    "из списка схемы). Веб-проверка не выполнялась: рейтинг Google Play 4.1, ~2 млн оценок и модель дохода (спред "
    "при сделках с золотом) не перепроверены.")
by_slug["gullak"]["verificationNotes"] = ("Контроль 02.11.2026, формальная проверка по criteria.json пройдена. "
    "Веб-проверка не выполнялась: сайт gullak.money не открывался; заявления о Gold+ (~5% золота в год) и наценке "
    "порядка 9% при сделках взяты из обзоров и не перепроверены.")
by_slug["deciml"]["verificationNotes"] = ("Контроль 02.11.2026, формальная проверка по criteria.json пройдена. "
    "pricingModel=unknown и priceDetails=null оставлены: цены не найдены исследователем; platforms=[android] согласуется "
    "с описанием (iOS не заявлена). Веб-проверка не выполнялась; заявленные 140 000+ пользователей (окт. 2022) могли "
    "устареть.")
by_slug["wint-wealth"]["verificationNotes"] = ("Контроль 02.11.2026, формальная проверка по criteria.json пройдена. "
    "Спорное: SEBI в certifications — это регуляторная лицензия (OBPP/брокер), а не сертификация безопасности в смысле "
    "поля; оставлена как официально подтверждаемая регистрация, упомянутая в описании. Веб-проверка не выполнялась: "
    "рейтинги, раунд $20M (окт. 2025) и штраф 1% при досрочном выходе не перепроверены.")
by_slug["goldenpi"]["verificationNotes"] = ("Контроль 02.11.2026, формальная проверка по criteria.json пройдена. "
    "Спорное: SEBI в certifications — регуляторная лицензия, а не сертификация безопасности (см. примечание к wint-wealth). "
    "googlePlayRating=null при существующем Android-приложении — рейтинг не извлечён; веб-проверка не выполнялась.")

with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write("\n")

print("Edits applied. Records:", len(data))
for r in data:
    print(" -", r["slug"], "| notes:", "yes" if r.get("verificationNotes") else "NO")
