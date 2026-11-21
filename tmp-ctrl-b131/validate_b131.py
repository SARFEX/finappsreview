"""Формальная валидация data/apps/batch-b131.json по schema/criteria.json.

Проверяет: наличие полей, типы, allowedValues, ключи features/platforms/supportChannels,
формат slug, уникальность slug, согласованность openSource/license/sourceUrl,
пустые platforms, наличие валюты в priceDetails с числами, диапазоны рейтингов/годов.
Запуск: python -I validate_b131.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\Projects\finance-apps-directory")
schema = json.loads((ROOT / "schema" / "criteria.json").read_text(encoding="utf-8"))
batch = json.loads((ROOT / "data" / "apps" / "batch-b131.json").read_text(encoding="utf-8"))

FIELDS = {f["key"]: f for f in schema["fields"]}
FEATURE_KEYS = {f["key"] for f in schema["features"]}
AUDIENCE_RECOMMENDED = {"физлица", "фрилансеры", "малый бизнес", "средний бизнес", "крупный бизнес",
                        "инвесторы", "бухгалтеры", "студенты", "пары и семьи"}
PLATFORM_ALLOWED = set(FIELDS["platforms"]["allowedValues"])
SUPPORT_ALLOWED = set(FIELDS["supportChannels"]["allowedValues"])
# маркеры валют/процентов, которые считаем указанием единицы
CURRENCY_MARKERS = re.compile(r"[₽$€£¥]|SEK|NOK|DKK|EUR|GBP|USD|CZK|Kč|HUF|PLN|CHF|APR|годовых|%|процент", re.I)

def type_ok(val, t):
    if t == "string" or t == "text":
        return isinstance(val, str)
    if t == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if t == "boolean":
        return isinstance(val, bool)
    if t == "enum":
        return isinstance(val, str)
    if t == "string[]":
        return isinstance(val, list) and all(isinstance(x, str) for x in val)
    return False

issues = []
slugs = []
for idx, rec in enumerate(batch):
    rid = rec.get("name") or rec.get("slug") or f"#{idx}"
    prefix = f"[{rid}]"

    # 1. лишние/неизвестные поля
    extra = set(rec) - set(FIELDS)
    if extra:
        issues.append(f"{prefix} поля вне схемы: {sorted(extra)}")

    # 2. обязательные поля присутствуют и не null
    for key, f in FIELDS.items():
        if f.get("required"):
            if key not in rec:
                issues.append(f"{prefix} отсутствует обязательное поле {key}")
            elif rec[key] is None:
                issues.append(f"{prefix} обязательное поле {key} = null")

    # 3. отсутствующие поля схемы (не обязательные) — просто информируем
    missing_optional = set(FIELDS) - set(rec)
    if missing_optional:
        issues.append(f"{prefix} НЕ ЗАПОЛНЕНЫ (отсутствуют, не null): {sorted(missing_optional)}")

    # 4. типы и enum
    for key, val in rec.items():
        if key not in FIELDS:
            continue
        f = FIELDS[key]
        if val is None:
            continue
        if not type_ok(val, f["type"]):
            issues.append(f"{prefix} поле {key}: тип {type(val).__name__}, ожидается {f['type']}")
            continue
        if f["type"] == "enum" and val not in f.get("allowedValues", []):
            issues.append(f"{prefix} поле {key}: значение {val!r} вне allowedValues")

    # 5. slug
    slug = rec.get("slug")
    if isinstance(slug, str):
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
            issues.append(f"{prefix} slug {slug!r} не соответствует формату")
        slugs.append((slug, prefix))

    # 6. уникальность slug — после цикла

    # 7. openSource согласованность
    os_flag = rec.get("openSource")
    if os_flag is True:
        if not rec.get("license"):
            issues.append(f"{prefix} openSource=true без license")
        if not rec.get("sourceUrl"):
            issues.append(f"{prefix} openSource=true без sourceUrl")
    if os_flag is False:
        if rec.get("license") is not None:
            issues.append(f"{prefix} openSource=false, но license заполнена")
        if rec.get("sourceUrl") is not None:
            issues.append(f"{prefix} openSource=false, но sourceUrl заполнен")

    # 8. platforms
    plats = rec.get("platforms")
    if isinstance(plats, list):
        if not plats:
            issues.append(f"{prefix} platforms пустой")
        bad = [p for p in plats if p not in PLATFORM_ALLOWED]
        if bad:
            issues.append(f"{prefix} platforms вне allowedValues: {bad}")

    # 9. features
    feats = rec.get("features")
    if isinstance(feats, list):
        bad = [x for x in feats if x not in FEATURE_KEYS]
        if bad:
            issues.append(f"{prefix} features вне списка схемы: {bad}")
        if len(set(feats)) != len(feats):
            issues.append(f"{prefix} features содержит дубликаты")

    # 10. supportChannels
    sup = rec.get("supportChannels")
    if isinstance(sup, list):
        bad = [x for x in sup if x not in SUPPORT_ALLOWED]
        if bad:
            issues.append(f"{prefix} supportChannels вне allowedValues: {bad}")

    # 11. audience — рекомендованный набор (мягкая проверка)
    aud = rec.get("audience")
    if isinstance(aud, list):
        bad = [a for a in aud if a not in AUDIENCE_RECOMMENDED]
        if bad:
            issues.append(f"{prefix} audience вне рекомендованного набора: {bad}")

    # 12. priceDetails: если есть цифры — должна быть валюта/процент или 'по запросу'
    pd_ = rec.get("priceDetails")
    if isinstance(pd_, str) and re.search(r"\d", pd_):
        if not CURRENCY_MARKERS.search(pd_):
            issues.append(f"{prefix} priceDetails содержит числа без валюты: {pd_!r}")

    # 13. рейтинги 0..5
    for k in ("appStoreRating", "googlePlayRating"):
        v = rec.get(k)
        if isinstance(v, (int, float)) and not (0 <= v <= 5):
            issues.append(f"{prefix} {k}={v} вне диапазона 0-5")
    # 14. годы
    yc, yl = rec.get("yearCreated"), rec.get("yearLatestRelease")
    if isinstance(yc, (int, float)) and not (1950 <= yc <= 2026):
        issues.append(f"{prefix} yearCreated={yc} подозрителен")
    if isinstance(yl, (int, float)) and not (2000 <= yl <= 2026):
        issues.append(f"{prefix} yearLatestRelease={yl} подозрителен")
    if isinstance(yc, (int, float)) and isinstance(yl, (int, float)) and yl < yc:
        issues.append(f"{prefix} yearLatestRelease ({yl}) < yearCreated ({yc})")

dupes = {}
for slug, prefix in slugs:
    dupes.setdefault(slug, []).append(prefix)
for slug, where in dupes.items():
    if len(where) > 1:
        issues.append(f"ДУБЛИКАТ slug {slug!r}: {where}")

print(f"Записей в батче: {len(batch)}")
print(f"Полей в схеме: {len(FIELDS)}")
print("---")
if issues:
    for i in issues:
        print("!!", i)
else:
    print("Формальных нарушений не найдено")
print(f"Всего замечаний: {len(issues)}")
