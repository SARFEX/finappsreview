import json, sys, io

RAW = r"D:\Projects\finance-apps-directory\data-site\opinions-raw\tangem-wallet.json"
OUT = r"D:\Projects\finance-apps-directory\data-site\opinions\tangem-wallet.json"

raw = json.load(open(RAW, encoding="utf-8"))

pros = [
    {"text": "Простота и удобство: карту или кольцо достаточно приложить к телефону — осваивается за минуты даже без опыта", "support": 5},
    {"text": "Seedless-подход: seed-фразу можно вообще не создавать — нечего записать, потерять или испортить", "support": 2},
    {"text": "Стабильность при долгом использовании: пользователи работают с картами от полугода до двух лет и дольше без нареканий", "support": 3},
    {"text": "Нет батареи — устройство не разряжается и по опыту владельцев подходит для долгосрочного хранения", "support": 1},
    {"text": "Дешевле и удобнее дорогих конкурентов: пользователь называет Tangem заметно лучше Ledger Flex за $250", "support": 1},
]

cons = [
    {"text": "Клиентская поддержка: обращения остаются без ответа неделями, гарантийные замены и отказы устройств не решаются", "support": 4},
    {"text": "Закрытый исходный код и проприетарное приложение, в прошлом — инцидент с утечкой приватных ключей; часть биткоин-сообщества считает это красным флагом безопасности", "support": 4},
    {"text": "На устройстве нет экрана: детали транзакции нельзя проверить на карте (blind signing)", "support": 3},
    {"text": "Аппаратные сбои: отдельные карты не сканируются или со временем перестают работать, кольцо приходит с проблемами", "support": 3},
    {"text": "Свопы между активами часто завершаются ошибкой «asset unavailable/unsupported», не хватает вариантов стейкинга и обмена", "support": 1},
    {"text": "Приложение ежедневно навязывает дополнительные услуги за каждый добавленный кошелёк, интерфейс выглядит устаревшим", "support": 2},
]

verdict = ("По опыту пользователей Tangem Wallet — это прежде всего про простоту: карточку или кольцо достаточно приложить к телефону, "
           "seed-фразу можно вообще не использовать, батареи нет, поэтому устройство хвалят новики и те, кому нужно долгосрочное хранение; "
           "многие пользуются им от полугода до двух лет без нареканий и находят его удобнее и дешевле Ledger. "
           "Главные жалобы — закрытый исходный код, проприетарное приложение и прошлый инцидент с утечкой приватных ключей "
           "(для части биткоин-сообщества это красный флаг), отсутствие экрана на устройстве (blind signing — нельзя проверить детали транзакции), "
           "медленная и неотвечающая поддержка, брак и отказы карт и кольца, ошибки при свопах и навязчивые предложения услуг в приложении. "
           "Подходит тем, кто ставит удобство и скорость освоения выше верифицируемости; критики из числа биткоин-энтузиастов рекомендуют "
           "open-source кошельки с экраном (в отзывах упоминаются Coldcard Q и Jade) и советуют избегать Tangem.")

pkg = {
    "slug": "tangem-wallet",
    "name": "Tangem Wallet",
    "opinions": raw,          # copied verbatim, same order
    "pros": pros,
    "cons": cons,
    "verdict": verdict,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")

# ---- verification ----
out = json.load(open(OUT, encoding="utf-8"))
checks = []
checks.append(("opinions == raw (verbatim, order preserved)", out["opinions"] == raw))
checks.append(("opinions count == 20", len(out["opinions"]) == 20))
checks.append(("verdict length >= 120", len(out["verdict"]) >= 120))
checks.append(("pros count in 3..6", 3 <= len(out["pros"]) <= 6))
checks.append(("cons count in 3..6", 3 <= len(out["cons"]) <= 6))
checks.append(("all pros/cons text >= 15 chars",
               all(len(p["text"]) >= 15 for p in out["pros"] + out["cons"])))
checks.append(("slug/name match targets",
               (out["slug"], out["name"]) == ("tangem-wallet", "Tangem Wallet")))
checks.append(("schema keys match house format",
               set(out.keys()) == {"slug", "name", "opinions", "pros", "cons", "verdict"}))
checks.append(("each opinion has platform/url/quote/sentiment",
               all(all(k in o and o[k] for k in ("platform", "url", "quote", "sentiment")) for o in out["opinions"])))

for name, ok in checks:
    print(("PASS" if ok else "FAIL"), "-", name)
if not all(ok for _, ok in checks):
    sys.exit(1)
print("verdict chars:", len(out["verdict"]))
print("OK ->", OUT)
