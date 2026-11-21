# -*- coding: utf-8 -*-
# Механическая валидация батча extra-new-batch-x06.json по schema/criteria.json.
# Запуск: python -I D:\Projects\finance-apps-directory\_qa_scripts\validate_x06.py
import json, re, sys, glob, os

ROOT = r"D:\Projects\finance-apps-directory"
schema = json.load(open(os.path.join(ROOT, "schema", "criteria.json"), encoding="utf-8"))
batch_path = os.path.join(ROOT, "data", "apps", "extra-new-batch-x06.json")
records = json.load(open(batch_path, encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
problems = []

def add(i, slug, msg):
    problems.append(f"[{i}] {slug}: {msg}")

# slug-и всех других батчей для проверки уникальности каталога
other_slugs = {}
for p in glob.glob(os.path.join(ROOT, "data", "apps", "*.json")):
    if os.path.basename(p) == os.path.basename(batch_path):
        continue
    try:
        data = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        print(f"WARN: не читается {p}: {e}")
        continue
    if isinstance(data, list):
        for r in data:
            if isinstance(r, dict) and "slug" in r:
                other_slugs.setdefault(r["slug"], []).append(os.path.basename(p))

for i, r in enumerate(records, 1):
    slug = r.get("slug", "?")
    # 1. обязательные поля
    for k, f in fields.items():
        if f.get("required") and (k not in r or r[k] is None):
            add(i, slug, f"обязательное поле {k} отсутствует/None")
    # 2. неизвестные поля (опечатки имён)
    for k in r:
        if k not in fields:
            add(i, slug, f"поле {k} отсутствует в схеме")
    # 3. типы
    type_map = {"string": str, "text": str, "boolean": bool, "number": (int, float)}
    for k, f in fields.items():
        if k not in r or r[k] is None:
            continue
        t = f["type"]
        v = r[k]
        if t in type_map:
            ok = isinstance(v, type_map[t]) and not (t == "number" and isinstance(v, bool))
            if t == "string" and isinstance(v, bool):
                ok = False
            if not ok:
                add(i, slug, f"{k}: ожидался {t}, получен {type(v).__name__} ({v!r})")
        elif t == "enum":
            av = f.get("allowedValues")
            if av and v not in av:
                add(i, slug, f"{k}: {v!r} не из allowedValues {av}")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                add(i, slug, f"{k}: ожидался string[], получен {v!r}")
    # 4. slug: формат и уникальность
    if not re.fullmatch(r"[a-z0-9-]+", str(slug)):
        add(i, slug, f"slug не соответствует [a-z0-9-]+: {slug!r}")
    if slug in other_slugs:
        add(i, slug, f"slug дублируется в других файлах: {other_slugs[slug]}")
    # 5. features из списка схемы
    for feat in r.get("features") or []:
        if feat not in feature_keys:
            add(i, slug, f"features: ключ {feat!r} не из схемы")
    # 6. платформы: непустой список и значения из allowedValues (уже выше, но акцент)
    pl = r.get("platforms")
    if isinstance(pl, list) and len(pl) == 0:
        add(i, slug, "platforms пуст")
    # 7. согласованность openSource / license / sourceUrl
    if r.get("openSource") is True and not (r.get("license") and r.get("sourceUrl")):
        add(i, slug, "openSource=true, но license или sourceUrl пусты")
    if r.get("openSource") is False and (r.get("license") or r.get("sourceUrl")):
        add(i, slug, "openSource=false, но license/sourceUrl заполнены")
    # 8. цена с валютой
    pm = r.get("pricingModel")
    pd = r.get("priceDetails")
    if pm not in ("free", "unknown") and isinstance(pd, str) and pd.strip() and \
       not re.search(r"[\$€£₽¥]\s*\d|\b(USD|EUR|GBP|RUB|UAH|KZT|INR|BRL|MXN|CAD|AUD|CHF|PLN|TRY)\b|\d+\s*(₽|\$|€|£|₴|₸|zł|₺)", pd):
        add(i, slug, f"priceDetails без валюты: {pd!r}")
    # 9. status=active при давнем последнем релизе
    yr = r.get("yearLatestRelease")
    if r.get("status") == "active" and isinstance(yr, (int, float)) and yr <= 2024:
        add(i, slug, f"status=active, но последний релиз {yr} (давно закрыт?)")
    # 10. рейтинг в допустимом диапазоне
    for rk in ("appStoreRating", "googlePlayRating"):
        v = r.get(rk)
        if isinstance(v, (int, float)) and not (0 < v <= 5):
            add(i, slug, f"{rk}={v} вне диапазона 1-5")
    # 11. verificationNotes у исследователя должен быть null; у контролёра — строка
    # (здесь просто печатаем состояние)

print(f"Записей в батче: {len(records)}")
dups_in_batch = {}
for r in records:
    dups_in_batch[r["slug"]] = dups_in_batch.get(r["slug"], 0) + 1
for s, n in dups_in_batch.items():
    if n > 1:
        problems.append(f"slug {s} повторяется в самом батче {n} раз")

if problems:
    print(f"ПРОБЛЕМЫ ({len(problems)}):")
    for p in problems:
        print(" -", p)
else:
    print("Механические проверки: ошибок не найдено.")
print()
for i, r in enumerate(records, 1):
    print(f"{i}. {r['name']}: verificationNotes={'null' if r.get('verificationNotes') is None else 'заполнено'}")
