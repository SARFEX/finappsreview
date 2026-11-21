# -*- coding: utf-8 -*-
"""Build data-site/opinions/invoicely.json from data-site/opinions-raw/invoicely.json.

Copies all raw opinions verbatim (platform, url, author, date, quote, sentiment, topic),
drops the 'note' field (not part of the final schema), adds analyst pros/cons/verdict.
Verifies 1:1 that every copied field matches the raw file.
"""
import json

RAW = r"D:\Projects\finance-apps-directory\data-site\opinions-raw\invoicely.json"
OUT = r"D:\Projects\finance-apps-directory\data-site\opinions\invoicely.json"

raw = json.load(open(RAW, encoding="utf-8"))

KEEP = ["platform", "url", "author", "date", "quote", "sentiment", "topic"]
opinions = [{k: o[k] for k in KEEP if k in o} for o in raw]

pros = [
    {
        "text": "Простой и понятный интерфейс: пользователи называют Invoicely лёгким в освоении и интуитивным даже по сравнению с другими сервисами для счетов",
        "support": 9,
    },
    {
        "text": "Доступная цена и щедрый бесплатный тариф без рекламы и водяных знаков: «за $10 в месяц его невозможно превзойти», без принуждения к апгрейду",
        "support": 4,
    },
    {
        "text": "Отслеживание оплат и работа с должниками: платёжные ссылки, статусы оплаты, напоминания неплательщикам и быстрый доступ к просроченным счетам",
        "support": 4,
    },
    {
        "text": "Достаточный для фрилансеров и малого бизнеса набор функций: рекуррентные счета, сметы, мультивалютность, мультиязычность и запас инструментов «на масштабирование»",
        "support": 5,
    },
    {
        "text": "Удобные мобильное приложение и веб-версия, работающие синхронно: счета и сметы можно выставлять «на ходу», без компьютера",
        "support": 4,
    },
]

cons = [
    {
        "text": "Служба поддержки практически не отвечает: тикеты и письма остаются без реакции днями и неделями, телефона и онлайн-чата нет",
        "support": 8,
    },
    {
        "text": "Внезапные блокировки и приостановка аккаунтов — в том числе из-за email-возвратов или опечаток в адресах клиентов — без быстрого разблокирования",
        "support": 4,
    },
    {
        "text": "Ненадёжная отправка счетов по email: письма задерживаются или не доходят, приходится отправлять вручную; нельзя отправлять от собственного адреса",
        "support": 3,
    },
    {
        "text": "Платёжные проблемы: списания продолжаются после отмены подписки, а продление происходит без напоминания — неожиданный счёт на $95",
        "support": 2,
    },
    {
        "text": "Признаки заброшенного продукта: HTTP-ошибки в работе сервиса, Android-приложение не обновлялось с 2021 года, пользователи считают сервис «полумёртвым»",
        "support": 2,
    },
    {
        "text": "Ограниченные кастомизация счетов, интеграции и способы оплаты; бесплатный тариф урезан по функциям и возможностям экспорта",
        "support": 4,
    },
]

verdict = (
    "Пользователи хвалят Invoicely за простоту и интуитивность, доступную цену и щедрый бесплатный тариф без рекламы "
    "и водяных знаков, отслеживание оплат с платёжными ссылками и напоминаниями должникам, удобные мобильное приложение "
    "и веб-версию, а также достаточный набор функций (рекуррентные счета, сметы, мультивалютность) для фрилансеров и "
    "малого бизнеса. Главные жалобы — молчаливая служба поддержки без телефона и чата, внезапные блокировки аккаунтов "
    "(в том числе из-за email-возвратов), сбои доставки счетов по email, списания после отмены подписки и неожиданные "
    "продления, а также признаки заброшенного проекта: HTTP-ошибки и Android-приложение, не обновлявшееся с 2021 года. "
    "По опыту пользователей сервис подходит соло-фрилансерам и небольшим бизнесам, которым нужен простой недорогой "
    "инвойсинг, и не подходит тем, кому критичны быстрая поддержка и бесперебойный доступ к счетам."
)

result = {
    "slug": "invoicely",
    "name": "Invoicely",
    "opinions": opinions,
    "pros": pros,
    "cons": cons,
    "verdict": verdict,
}

# --- Verification: copied opinions must match raw 1:1 ---
assert len(opinions) == len(raw), f"count mismatch: {len(opinions)} vs {len(raw)}"
for src, dst in zip(raw, opinions):
    for k in KEEP:
        if k in src:
            assert src[k] == dst[k], f"field {k} mismatch for {src['url']}: {src[k]!r} != {dst[k]!r}"
    assert "note" not in dst
assert len(pros) == 5 and len(cons) == 6
for item in pros + cons:
    assert len(item["text"]) >= 15, "pro/con text too short"
    assert isinstance(item["support"], int) and item["support"] >= 1
assert len(verdict) >= 120, "verdict too short"

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
    f.write("\n")

print("raw opinions:", len(raw))
print("written opinions:", len(opinions))
print("quotes verbatim match: OK")
print("pros:", [(p["support"], len(p["text"])) for p in pros])
print("cons:", [(c["support"], len(c["text"])) for c in cons])
print("verdict chars:", len(verdict))
sentiments = {}
for o in opinions:
    sentiments[o["sentiment"]] = sentiments.get(o["sentiment"], 0) + 1
print("sentiments:", sentiments)
print("platforms:", {p: sum(1 for o in opinions if o["platform"] == p) for p in sorted({o["platform"] for o in opinions})})
