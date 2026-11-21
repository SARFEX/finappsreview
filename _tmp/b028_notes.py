import json

PATH = r"D:\Projects\finance-apps-directory\data\apps\batch-b028.json"
with open(PATH, encoding="utf-8") as f:
    batch = json.load(f)

# sanity: order of records in the array = order of occurrences of the vN key in the file
names = [r["name"] for r in batch]
assert len(names) == 12, names

notes = {
 "Investmate": "Проверено по вебу 2026-11-01: карточки App Store US и GB — разработчик Capital Com Online Investments Ltd, рейтинг 4.8 (2.2K оценок US / 2.5K GB), версия 4.1.17 от 27.08.2025, бесплатно, iOS 13.0+; запуск Investmate в апреле 2018 подтверждён страницей истории Capital.com. Исправлено: языки — в карточках сторов указан только english, франц./малайский/немецкий по истории версий не подтвердились. Сомнения: Google Play из сети проверки недоступен, googlePlayRating оставлен null; dataStorage=cloud напрямую не подтверждён.",
 "Clever Girl Finance": "Структурная проверка по схеме пройдена (поля, типы, enum-значения). По вебу не перепроверялось: отсутствие мобильного приложения, масштаб 100k-1M (в основе — заявка сайта о сообществе >120k), статус active. dataMonetization=unknown — политика конфиденциальности не анализировалась.",
 "Financial Peace University": "Структурная проверка по схеме пройдена. По вебу не перепроверялось: цена Ramsey+ $129.99/год — по данным на 2025 год, могла измениться; yearCreated не установлен (null); deviceSync/multiUser=shared прямым источником не подтверждены.",
 "Savology": "Структурная проверка по схеме пройдена. По вебу не перепроверялось: freemium-модель (бесплатный план для физлиц), deviceSync=yes и multiUser=shared — прямых источников в записи нет; год 2019 (основание Спенсером Баркли) не сверялся.",
 "LearnLux": "Структурная проверка по схеме пройдена. По вебу не перепроверялось: dataMonetization=no не подтверждено политикой конфиденциальности; год основания null; B2B-цены закрыты (по запросу).",
 "iGrad": "Структурная проверка по схеме пройдена. По вебу не перепроверялось: userScale 1M-10M — по заявлению компании (>1 млн студентов); юрлицо 'iGrad Enrichment Corporation' с реестром не сверялось.",
 "Enrich": "Структурная проверка по схеме пройдена. По вебу не перепроверялось: связь с iGrad и цифра ~1,2 млн студентов — по данным компании; languages/deviceSync — косвенные признаки, прямых источников нет.",
 "FinFit": "Структурная проверка по схеме пройдена. Сомнение: developer 'FinFit Life / FinFit LLC' — FinFit Life выглядит как связанный страховой бренд, юрлицо по оферте finfit.com не сверялось. Остальные ключевые факты по вебу не перепроверялись.",
 "Financial Finesse": "Структурная проверка по схеме пройдена. По вебу не перепроверялось: наличие и рейтинги мобильных приложений iOS/Android, dataMonetization=no (нет ссылки на политику конфиденциальности).",
 "Your Money Line": "Структурная проверка по схеме пройдена. По вебу не перепроверялось: цена $25–49 за пользователя/мес — оценка сторонних каталогов (в записи оговорено); год основания null.",
 "Blackbullion": "Проверено по вебу 2026-11-01: сайт blackbullion.com (open banking-партнёр Bud, FCA FRN 793327), карточка App Store GB — Blackbullion Ltd, 4.8, 567 оценок, версия 73.0.0, обновлена ~неделю назад (yearLatestRelease 2026 сходится), приложение 'No ads. No subscriptions. 100% free'; основание в 2014 Виви Фридгут подтверждено профилями компании. Исправлено: ratingsCount 563 → 567. Сомнения: Google Play из сети проверки недоступен (googlePlayRating null); 2014 — по вторичным источникам.",
 "Bullish Bears": "Проверено по вебу 2026-11-01: страница join — цены совпадают точно ($47/мес trade room; $297/год; $497 и $647 разово, акционные); страница about — основан в 2016, CEO Lucien Bechard, Сарасота (Флорида); оферта — юрлицо Bullish Bears LLC. Сомнения: в оферте применимое право — Нидерланды при адресе во Флориде; заявка сайта '132 000+ обученных трейдеров' и отсутствие мобильного приложения напрямую не перепроверены.",
}

with open(PATH, encoding="utf-8") as f:
    text = f.read()

TOKEN = '"verificationNotes": null,'
count = text.count(TOKEN)
assert count == 12, f"expected 12 occurrences, found {count}"

lines = text.split("\n")
idx = 0  # record index = occurrence index
out = []
for line in lines:
    if line.strip() == TOKEN:
        name = names[idx]
        note = json.dumps(notes[name], ensure_ascii=False)
        indent = line[: len(line) - len(line.lstrip())]
        out.append(f"{indent}\"verificationNotes\": {note},")
        idx += 1
    else:
        out.append(line)

assert idx == 12, idx
with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out))
print("notes written for", idx, "records")
