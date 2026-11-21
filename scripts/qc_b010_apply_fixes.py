"""Apply QC fixes to data/apps/batch-b010.json by slug.

Usage: python -I qc_b010_apply_fixes.py <batch.json>
Only controller-verified corrections; records are never deleted.
"""
import json
import sys

NOTES_DATE = "01.11.2026"

edits = {
    "safe-wallet": {
        "license": "GPL-3.0",
        "sourceUrl": "https://github.com/safe-global/safe-wallet-monorepo",
        "latestVersion": "1.104.2 (web); 1.0.16 (Safe{Mobile})",
        "minRequirements": "iOS 15.1+",
        "verificationNotes": (
            f"Контролёр ({NOTES_DATE}): сверено с GitHub — репозиторий кошелька "
            "safe-global/safe-wallet-monorepo существует, лицензия GPL-3.0 (исправлено: "
            "при openSource=true лицензия не была указана; sourceUrl уточнён с org-профиля "
            "на монорепо); последний релиз web-v1.104.2 (28.10.2026). App Store США: "
            "Safe{Mobile} 1.0.16 (29.09.2026), продавец Safe Labs GmbH, Free, iOS 15.1+, "
            "рейтинг 2.3 при 12 оценках (в записи 2.33 — оставлено как более точное). "
            "Не перепроверено: браузерное расширение, dataExport=no, e2eEncryption=no, "
            "userScale."
        ),
        "descriptionReplacements": [],
    },
    "coin-wallet": {
        "license": "MIT",
        "userScale": ">10M",
        "verificationNotes": (
            f"Контролёр ({NOTES_DATE}): сверено с coin.space и GitHub: Coinspace LLC и "
            "«operating since 2015» подтверждены; репозиторий CoinSpace/CoinSpace "
            "существует, лицензия MIT (заполнено, было null); платформы web/iOS/Android/"
            "macOS/Windows/Linux (плюс Tor) подтверждены. Сайт заявляет «over 24 million "
            "users» — userScale исправлен с 10k-100k на >10M по заявлению разработчика; "
            "независимого подтверждения нет, счётчик оценок App Store ~508. Google Play "
            "из среды контроля недоступен — рейтинг и загрузки Play не проверены "
            "(googlePlayRating остался null); аудит безопасности не подтверждён."
        ),
        "descriptionReplacements": [
            (
                "Продукт бесплатный. При этом аудит безопасности и лицензия конкретных "
                "репозиториев в рамках этого исследования не подтверждены, а публичных "
                "данных о числе пользователей нет — популярность на порядок скромнее, "
                "чем у крупных биржевых кошельков.",
                "Продукт бесплатный. Лицензия основного репозитория — MIT (подтверждено "
                "в GitHub); независимый аудит безопасности не подтверждён. Разработчик "
                "заявляет более 24 млн пользователей, однако независимого подтверждения "
                "нет, а число оценок в магазинах приложений измеряется сотнями.",
            ),
        ],
    },
    "nexus-wallet": {
        "openSource": True,
        "license": "GPL-3.0",
        "sourceUrl": "https://github.com/litecoin-foundation/nexus",
        "integrations": ["Flexa"],
        "minRequirements": "iOS 16.0+",
        "verificationNotes": (
            f"Контролёр ({NOTES_DATE}): сверено с вебом. Сайт nexuswallet.com существует "
            "(«Nexus Wallet for Litecoin», «Designed by Squareblack»); полное название в "
            "сторах — «Nexus Wallet for Litecoin» (в записи краткое, оставлено). "
            "App Store США: продавец Litecoin Foundation Limited, версия 1.3.3 "
            "(11.08.2026), Free, iOS 16+, рейтинг 3.3 при 6 оценках — совпадает. "
            "Исправлено: код открыт — публичный репозиторий litecoin-foundation/nexus "
            "под GPL-3.0 (в записи ошибочно openSource=false, license/sourceUrl пустые); "
            "iOS-версия не «анонсирована», а выпущена в июне 2025 (litecoin.com); "
            "добавлена интеграция Flexa (checkout в анонсе и README). Не проверено: "
            "страна Litecoin Foundation, Google Play."
        ),
        "descriptionReplacements": [
            (
                "Nexus Wallet спроектирован студией Squareblack и построен Litecoin "
                "Foundation; релиз на Android состоялся в 2025 году, iOS-версия "
                "анонсирована летом 2025-го.",
                "Nexus Wallet спроектирован студией Squareblack и построен Litecoin "
                "Foundation; релиз на Android и iOS состоялся в июне 2025 года. Код "
                "открыт — публичный репозиторий litecoin-foundation/nexus на GitHub под "
                "лицензией GPL-3.0.",
            ),
        ],
    },
    "alphawallet": {
        "verificationNotes": (
            f"Контролёр ({NOTES_DATE}): проверено только соответствие схеме (типы, enum, "
            "обязательные поля — нарушений нет); по вебу не перепроверялось. Сомнительно: "
            "статус discontinued пограничный — последний релиз заявлен дек. 2024 (~23 мес. "
            "до даты проверки при пороге «примерно два года»); недоступность iOS-версии в "
            "поиске App Store США не проверена."
        ),
    },
    "coin98-super-wallet": {
        "verificationNotes": (
            f"Контролёр ({NOTES_DATE}): проверено соответствие схеме (нарушений нет); по "
            "вебу не перепроверялось. Сомнительно: заявка «10+ млн пользователей» в "
            "описании при userScale 1M-10M; версия 16.15.5 и рейтинг 4.49 не сверялись; "
            "годLatestRelease=2026 принят как есть."
        ),
    },
    "klever-wallet": {
        "verificationNotes": (
            f"Контролёр ({NOTES_DATE}): проверено соответствие схеме (нарушений нет); по "
            "вебу не перепроверялось. Сомнительно: developerCountry=Швейцария при юрлице "
            "KLEVER SERVICOS ... LTDA с португальским названием — возможна путаница "
            "юрисдикций; рейтинг 4.77, версия 5.9.13 и заявка 4 млн пользователей не "
            "сверялись."
        ),
    },
    "nault": {
        "verificationNotes": (
            f"Контролёр ({NOTES_DATE}): проверено соответствие схеме (нарушений нет); по "
            "вебу не перепроверялось. Статус discontinued согласуется с заявленным "
            "последним релизом v1.18.3 (сен. 2023, более 2 лет до даты проверки); "
            "работоспособность веб-сервиса nault.cc не проверялась."
        ),
    },
    "coinmarketcap": {
        "verificationNotes": (
            f"Контролёр ({NOTES_DATE}): проверено соответствие схеме (нарушений нет); по "
            "вебу не перепроверялось: принадлежность Binance с 2020, версия 5.23.3 и "
            "рейтинги (4.81, 173 099 оценок) не сверялись."
        ),
    },
    "coingecko": {
        "verificationNotes": (
            f"Контролёр ({NOTES_DATE}): проверено соответствие схеме (нарушений нет); по "
            "вебу не перепроверялось: поглощение Bullish (2023), цены Premium (~$10/мес, "
            "$99.90/год) и рейтинги не сверялись."
        ),
    },
    "coinstats": {
        "verificationNotes": (
            f"Контролёр ({NOTES_DATE}): проверено соответствие схеме (нарушений нет); по "
            "вебу не перепроверялось. Сомнительно: priceDetails внутренне несостыкован — "
            "~$1.66/мес при годовой оплате даёт ~$20/год, а не ~$30/год; без источника "
            "определить верное значение нельзя."
        ),
    },
    "delta": {
        "verificationNotes": (
            f"Контролёр ({NOTES_DATE}): проверено соответствие схеме (нарушений нет); по "
            "вебу не перепроверялось: тарифы PRO/PRO+ ($6.99/$13.99 в месяц, годовые "
            "скидки), версия 2026.3.1 и userScale 100k-1M не сверялись."
        ),
    },
    "crypto-pro": {
        "verificationNotes": (
            f"Контролёр ({NOTES_DATE}): проверено соответствие схеме (нарушений нет); по "
            "вебу не перепроверялось. Сомнительно: dataStorage=local при deviceSync=yes — "
            "синхронизация между устройствами обычно требует облака (возможно, iCloud "
            "пользователя, тогда корректно); dataMonetization=no принято со слов "
            "разработчика."
        ),
    },
}


def main():
    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        batch = json.load(f)

    changed, missing_slugs = [], []
    for rec in batch:
        slug = rec.get("slug")
        if slug not in edits:
            continue
        e = edits[slug]
        for key, val in e.items():
            if key in ("descriptionReplacements",):
                continue
            rec[key] = val
        for old, new in e.get("descriptionReplacements", []):
            if old in rec.get("descriptionLong", ""):
                rec["descriptionLong"] = rec["descriptionLong"].replace(old, new)
            else:
                print(f"WARN: fragment not found in {slug} descriptionLong")
        changed.append(slug)

    missing_slugs = [s for s in edits if s not in changed]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(batch, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"edited {len(changed)} records: {changed}")
    if missing_slugs:
        print(f"WARN slugs not found: {missing_slugs}")


if __name__ == "__main__":
    main()
