import json
import sys

raw_path, out_path = sys.argv[1], sys.argv[2]

with open(raw_path, encoding="utf-8") as f:
    raw = json.load(f)

final = {
    "slug": "clearscore",
    "name": "ClearScore",
    "opinions": raw,
    "pros": [
        {
            "text": "Бесплатный доступ к кредитному рейтингу и отчёту — то, за что в других сервисах обычно приходится платить",
            "support": 3,
        },
        {
            "text": "Собирает кредитные предложения в одном месте, включая pre-approved офферы, которые не отмечаются как hard search",
            "support": 3,
        },
        {
            "text": "Простой и приятный в использовании интерфейс с быстрым результатом",
            "support": 3,
        },
        {
            "text": "Практичные советы и подсказки, которые помогают улучшить рейтинг и навести порядок в финансах",
            "support": 2,
        },
        {
            "text": "Поддержка доводит решение до конца: выходит в бюро от имени пользователя и чинит технические проблемы на сайте",
            "support": 1,
        },
    ],
    "cons": [
        {
            "text": "Данные о рейтинге неактуальны или неточны: обновления застревают на дни и месяцы, информация вводит в заблуждение",
            "support": 3,
        },
        {
            "text": "Офферы вводят в заблуждение: показывает предложения, для которых пользователь не подходит, а сам сервис воспринимается как рекламная витрина кредиток и займов",
            "support": 3,
        },
        {
            "text": "Проблемы со входом и доступом к аккаунту: блокировки после регистрации, поддержка отвечает ботом и не находит аккаунт",
            "support": 2,
        },
        {
            "text": "Неудачный редизайн сайта и приложения, после которого сервисом стало сложно пользоваться",
            "support": 2,
        },
        {
            "text": "После регистрации начинают приходить спам-звонки и SMS",
            "support": 1,
        },
        {
            "text": "Приложение падает на последнем шаге оформления заявки, а жёсткая проверка кредитной истории (hard search) после этого остаётся",
            "support": 1,
        },
    ],
    "verdict": (
        "Пользователи хвалят ClearScore за бесплатный доступ к кредитному рейтингу и отчёту, сбор офферов "
        "в одном месте, pre-approved предложения без отметки hard search, простоту и советы, помогающие "
        "улучшить рейтинг и порядок в финансах. Жалуются на неактуальные и неточные данные с зависшими "
        "обновлениями, вводящие в заблуждение офферы и ощущение рекламной витрины кредитных продуктов, "
        "проблемы со входом в аккаунт и поддержку ботом, неудачный редизайн, спам-звонки после регистрации "
        "и сбои при оформлении заявок, после которых остаётся hard search; часть пользователей считает сам "
        "рейтинг бесполезной «выдуманной» цифрой, которую кредиторы не видят, а другие отмечают, что "
        "решение вопросов через поддержку занимает до недели. По опыту пользователей сервис подходит тем, кто "
        "хочет бесплатно и регулярно отслеживать рейтинг и смотреть офферы, и не подходит тем, кому важна "
        "актуальность данных, кто чувствителен к маркетингу и спаму или рассчитывает на быструю живую "
        "поддержку."
    ),
}

with open(out_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(final, f, ensure_ascii=False, indent=2)
    f.write("\n")

# Verification: re-read the written file and check invariants
with open(out_path, encoding="utf-8") as f:
    check = json.load(f)

assert check["opinions"] == raw, "opinions differ from raw — copy is not verbatim"
assert len(check["opinions"]) == len(raw), "opinion count mismatch"
assert check["verdict"] and len(check["verdict"]) >= 120, "verdict too short"
for p in check["pros"] + check["cons"]:
    assert len(p["text"]) >= 15, "pro/con text shorter than 15 chars"
    assert isinstance(p["support"], int) and 1 <= p["support"] <= len(check["opinions"])

counts = {}
for o in check["opinions"]:
    counts[o["sentiment"]] = counts.get(o["sentiment"], 0) + 1

print("VERBATIM COPY OK — opinions:", len(check["opinions"]))
print("sentiment counts:", counts)
print("verdict length:", len(check["verdict"]))
print("pros support:", [p["support"] for p in check["pros"]])
print("cons support:", [c["support"] for c in check["cons"]])
