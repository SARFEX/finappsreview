# -*- coding: utf-8 -*-
"""Build data-site/opinions/morningstar.json from data-site/opinions-raw/morningstar.json.
Opinions are copied verbatim from raw (loaded programmatically, never retyped).
slug/name taken from data-site/opinions-targets.json entry for morningstar.
"""
import json
import io

RAW = r"D:\Projects\finance-apps-directory\data-site\opinions-raw\morningstar.json"
OUT = r"D:\Projects\finance-apps-directory\data-site\opinions\morningstar.json"

with io.open(RAW, "r", encoding="utf-8") as f:
    raw = json.load(f)

opinions = [
    {
        "platform": o["platform"],
        "url": o["url"],
        "author": o["author"],
        "date": o["date"],
        "quote": o["quote"],
        "sentiment": o["sentiment"],
        "topic": o["topic"],
    }
    for o in raw
]

pros = [
    {
        "text": "Подробные отчёты и исследовательские инструменты, которые пользователи активно изучают перед покупкой акций",
        "support": 3,
    },
    {
        "text": "По опыту пользователей подписка окупается: исследования помогают избежать покупок неудачных акций",
        "support": 2,
    },
    {
        "text": "Точные и информативные отчёты аналитиков по взаимным фондам",
        "support": 1,
    },
    {
        "text": "Особо хвалят разделы Fair Value и Profit Drivers в полных отчётах по акциям",
        "support": 1,
    },
]

cons = [
    {
        "text": "Дорогая премиум-подписка ($35 в месяц) и высокие сборы, которые многие считают неоправданными",
        "support": 5,
    },
    {
        "text": "Слабые, по мнению части пользователей, исследования по акциям и рейтинги аналитиков, к которым стоит относиться скептически",
        "support": 1,
    },
    {
        "text": "Неработающая агрегация счетов и пустой экран в приложении при оплаченной подписке",
        "support": 1,
    },
    {
        "text": "Малоценна для пассивных инвесторов с простым портфелем из индексных фондов, которым советуют обычные target date funds",
        "support": 2,
    },
]

verdict = (
    "По отзывам в интернете Morningstar — это прежде всего исследовательская платформа для инвесторов, "
    "а не трекер портфеля. Хвалят глубину и практическую пользу исследований: пользователи читают полные "
    "отчёты по акциям перед покупкой (особо отмечают разделы Fair Value и Profit Drivers), отмечают "
    "\u00abна удивление точные\u00bb отчёты аналитиков по взаимным фондам и говорят, что подписка окупается — "
    "исследования помогли не покупать \u00abпроседающие\u00bb акции, а один из пользователей заработал больше, "
    "чем с личным инвестиционным советником. Главные жалобы — цена: премиум за $35 в месяц и \u00abбезумные сборы\u00bb, "
    "которые многие считают нестоящими денег, особенно пассивные инвесторы с портфелем из нескольких индексных "
    "фондов Vanguard, которым советуют обычные target date funds. Также критикуют качество исследований по акциям "
    "и рейтинги аналитиков, которые советуют принимать \u00abс солью\u00bb, а в Google Play жалуются на пустой экран "
    "приложения и неработающую агрегацию счетов: часть инвестиций не подтягивается в интерфейс. По опыту пользователей "
    "подходит активным частным инвесторам, которым нужны глубокие отчёты по акциям и фондам, и не подходит тем, "
    "кто не готов платить за подписку и придерживается простой пассивной стратегии."
)

data = {
    "slug": "morningstar",
    "name": "Morningstar",
    "opinions": opinions,
    "pros": pros,
    "cons": cons,
    "verdict": verdict,
}

with io.open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write("\n")

print("written:", OUT)
print("opinions copied:", len(opinions))
