"""Build data-site/opinions/cashew.json from data-site/opinions-raw/cashew.json.

Quotes are copied verbatim from the raw file (no retyping); pros/cons/verdict
are analyst wording grounded only in the quotes.
"""
import json
import sys

RAW = r"D:\Projects\finance-apps-directory\data-site\opinions-raw\cashew.json"
OUT = r"D:\Projects\finance-apps-directory\data-site\opinions\cashew.json"

with open(RAW, encoding="utf-8") as f:
    raw = json.load(f)

package = {
    "slug": "cashew",
    "name": "Cashew",
    "opinions": raw,  # verbatim copy of every quote with url/platform/author/date/sentiment/topic
    "pros": [
        {
            "text": "Быстрый ручной ввод транзакций: запись покупки занимает меньше минуты, а ведение учёта в приложении удобнее, чем Excel-таблицы",
            "support": 2,
        },
        {
            "text": "Ручное внесение расходов делает траты осознаннее и помогает обуздать импульсивные покупки",
            "support": 2,
        },
        {
            "text": "Гибкие настройки и полный набор функций для учёта расходов и бюджетирования в отличном интерфейсе",
            "support": 2,
        },
        {
            "text": "Синхронизация с Google, доступ из браузера на компьютере и импорт/экспорт транзакций в электронные таблицы",
            "support": 1,
        },
        {
            "text": "Не требует привязки банковских счетов, что пользователи отмечают как любимую особенность",
            "support": 1,
        },
        {
            "text": "Щедрая freemium-модель: премиум-функции доступны бесплатно, платить предлагается только по желанию",
            "support": 1,
        },
    ],
    "cons": [
        {
            "text": "Разбивка бюджета за прошлые месяцы доступна только в Pro-версии за разовую плату около $20, из-за чего пользователи сомневаются, стоит ли покупать",
            "support": 1,
        },
        {
            "text": "Запутанная настройка целей и бюджета: при внесении транзакций в цель баланс и сама цель считаются неинтуитивно и уходят в минус",
            "support": 1,
        },
        {
            "text": "Приложение зависает при экспорте данных: экспорт проходит успешно, но программу приходится принудительно закрывать и перезапускать",
            "support": 1,
        },
        {
            "text": "Проблемная система учёта долгов и займов: часть долга или займа не вычитается, нет отдельной страницы для долговых операций между счетами",
            "support": 1,
        },
        {
            "text": "Сомнения в открытости исходного кода: версия из Play Store опережает публичный репозиторий, что подрывает доверие и проверяемость финансового приложения",
            "support": 1,
        },
    ],
    "verdict": (
        "Пользователи хвалят Cashew за быстрый ручной ввод транзакций (запись покупки занимает меньше минуты вместо ведения "
        "Excel-таблиц), гибкие настройки и полный набор функций в приятном интерфейсе, синхронизацию с Google, доступ из браузера "
        "и импорт/экспорт транзакций в таблицы, а также за то, что приложение не требует привязки банковских счетов; по отзывам, "
        "ручной учёт делает траты осознаннее и снижает импульсивные покупки, а разработчики позволяют пользоваться "
        "премиум-функциями бесплатно. Жалуются на разбивку бюджета за прошлые месяцы, запертую за Pro-версией (~$20 lifetime), "
        "запутанную настройку целей и бюджета, зависания при экспорте данных, проблемный учёт долгов и займов, а также на то, что "
        "версия из Play Store опережает публичный исходный код, что подрывает доверие и проверяемость финансового приложения. "
        "По опыту пользователей подходит тем, кто предпочитает ручной учёт без банковской автосинхронизации; не подходит тем, "
        "кто ждёт автоматической загрузки транзакций из банков, бесплатного доступа к истории бюджета или надёжного учёта долгов."
    ),
}

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    json.dump(package, f, ensure_ascii=False, indent=2)
    f.write("\n")

# ---- validation ----
with open(OUT, encoding="utf-8") as f:
    out = json.load(f)

errors = []
if len(out["opinions"]) != len(raw):
    errors.append(f"opinions count mismatch: {len(out['opinions'])} vs raw {len(raw)}")
for i, (a, b) in enumerate(zip(out["opinions"], raw)):
    for key in ("platform", "url", "author", "date", "quote", "sentiment", "topic"):
        if a.get(key) != b.get(key):
            errors.append(f"opinions[{i}].{key} differs from raw")
for key in ("pros", "cons"):
    items = out[key]
    if not (3 <= len(items) <= 6):
        errors.append(f"{key} count out of 3..6: {len(items)}")
    for j, it in enumerate(items):
        if len(it["text"]) < 15:
            errors.append(f"{key}[{j}] text too short: {len(it['text'])}")
        if not (1 <= it["support"] <= len(raw)):
            errors.append(f"{key}[{j}] support out of range: {it['support']}")
if len(out["verdict"]) < 120:
    errors.append(f"verdict too short: {len(out['verdict'])}")

print(f"opinions copied: {len(out['opinions'])}/{len(raw)}")
print(f"pros: {len(out['pros'])}, cons: {len(out['cons'])}, verdict chars: {len(out['verdict'])}")
sent = {}
for o in out["opinions"]:
    sent[o["sentiment"]] = sent.get(o["sentiment"], 0) + 1
print(f"sentiment distribution: {sent}")
if errors:
    print("VALIDATION FAILED:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("VALIDATION OK")
