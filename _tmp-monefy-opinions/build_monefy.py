# -*- coding: utf-8 -*-
"""Build final opinions package for Monefy from raw verified quotes.
Opinions are copied verbatim (deep copy) from the raw file; pros/cons/verdict
are analyst wording derived ONLY from those quotes."""
import json
import sys

RAW_PATH, OUT_PATH = sys.argv[1], sys.argv[2]

with open(RAW_PATH, encoding="utf-8") as f:
    raw = json.load(f)

assert isinstance(raw, list) and len(raw) == 13, f"expected 13 raw opinions, got {len(raw)}"

pros = [
    {"text": "Простота и удобство: приложение легко освоить с нуля, а запись расходов занимает секунды", "support": 4},
    {"text": "Многолетняя верность: пользователи остаются с приложением на 2–8 лет и называют его одним из немногих платных приложений, которые держат", "support": 4},
    {"text": "Глубокий ручной контроль над учётом, которого нет в большинстве других приложений для бюджета", "support": 2},
    {"text": "Облачная синхронизация данных между устройствами", "support": 1},
    {"text": "Хороша для новичков: бесплатной версии достаточно, чтобы начать вести бюджет без бумаги", "support": 1},
]

cons = [
    {"text": "Бесплатная версия сильно урезана: без подписки или pro-версии недоступны даже базовые действия, приложение практически бесполезно", "support": 3},
    {"text": "Разовую покупку заменили подпиской — давние пользователи, уже платившие когда-то, недовольны и уходят", "support": 2},
    {"text": "Купленные лицензии теряются при смене устройства или переносе с Android на iOS, восстановить не помогают", "support": 2},
    {"text": "Служба поддержки молчит и игнорирует письма неделями", "support": 1},
    {"text": "Необъяснимая потеря всех данных: накопленная статистика расходов обнулилась за ночь", "support": 1},
]

verdict = (
    "По опыту пользователей Monefy — простой, «затягивающий» трекер расходов: его хвалят за лёгкость освоения, "
    "быстрый ручной ввод, понятный интерфейс, гибкий ручной контроль без банковских подключений и облачную "
    "синхронизацию; многие остаются с ним на 2–8 лет и не жалеют о покупке. Основные жалобы касаются монетизации: "
    "бесплатная версия урезана, разовую покупку заменили подпиской, купленные «lifetime»-лицензии пропадают при "
    "смене устройства или переносе с Android на iOS, а поддержка игнорирует письма неделями; отдельный пользователь "
    "описал необъяснимую потерю всех данных. Подходит тем, кто хочет вести учёт вручную и готов платить; не подходит "
    "тем, кто ищет полноценный бесплатный вариант или полагается на сохранность лицензий и данных."
)

final = {
    "slug": "monefy",
    "name": "Monefy",
    "opinions": raw,  # verbatim, deep-copied at dump time
    "pros": pros,
    "cons": cons,
    "verdict": verdict,
}

with open(OUT_PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(final, f, ensure_ascii=False, indent=2)
    f.write("\n")

# ---- validation (checks run on the written file) ----
with open(OUT_PATH, encoding="utf-8") as f:
    check = json.load(f)

errs = []
if len(check["opinions"]) != len(raw):
    errs.append("opinions count mismatch")
for a, b in zip(raw, check["opinions"]):
    for k in ("platform", "url", "author", "date", "quote", "sentiment", "topic"):
        if a[k] != b[k]:
            errs.append(f"field {k} altered: {a[k]!r} -> {b[k]!r}")
sent = {"positive": 0, "negative": 0, "mixed": 0, "neutral": 0}
for o in check["opinions"]:
    sent[o["sentiment"]] += 1
if not (120 <= len(check["verdict"])):
    errs.append(f"verdict too short: {len(check['verdict'])}")
for name in ("pros", "cons"):
    lst = check[name]
    if not (3 <= len(lst) <= 6):
        errs.append(f"{name}: wrong count {len(lst)}")
    for p in lst:
        if len(p["text"]) < 15:
            errs.append(f"{name}: text <15 chars: {p['text']!r}")
        if not isinstance(p["support"], int) or p["support"] < 1:
            errs.append(f"{name}: bad support {p}")

print("SENTIMENTS:", sent, "TOTAL:", len(check["opinions"]))
print("VERDICT LEN:", len(check["verdict"]))
print("PROS:", len(check["pros"]), "CONS:", len(check["cons"]))
print("ERRORS:", errs if errs else "none")
