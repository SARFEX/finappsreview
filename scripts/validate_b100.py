"""Schema validator for data/apps/batch-b100.json against schema/criteria.json.

Run: python -I scripts/validate_b100.py schema/criteria.json data/apps/batch-b100.json
Prints per-record issues: missing fields, type mismatches, allowedValues violations,
feature-key violations, and the specific contradiction checks named by the controller ask.
"""
import json
import sys
import re

schema_path, data_path = sys.argv[1], sys.argv[2]

with open(schema_path, encoding="utf-8") as f:
    schema = json.load(f)
with open(data_path, encoding="utf-8") as f:
    records = json.load(f)

fields = {fd["key"]: fd for fd in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
slug_re = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

issues = []
extra_keys_seen = set()

def type_ok(val, t):
    if val is None:
        return True  # absence of data allowed unless required
    if t in ("string", "text"):
        return isinstance(val, str)
    if t == "enum":
        return isinstance(val, str)
    if t == "boolean":
        return isinstance(val, bool)
    if t == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if t == "string[]":
        return isinstance(val, list) and all(isinstance(x, str) for x in val)
    return False

for idx, rec in enumerate(records, 1):
    rid = rec.get("name") or rec.get("slug") or f"record#{idx}"
    # 1. missing / extra fields
    for key in fields:
        if key not in rec:
            issues.append(f"{rid}: ОТСУТСТВУЕТ поле '{key}'")
    for key in rec:
        if key not in fields:
            extra_keys_seen.add(key)
            issues.append(f"{rid}: ЛИШНЕЕ поле '{key}' (нет в схеме)")
    # 2. types + allowedValues
    for key, fd in fields.items():
        if key not in rec:
            continue
        val = rec[key]
        if not type_ok(val, fd["type"]):
            issues.append(f"{rid}: поле '{key}' неверного типа: {val!r} (ожидался {fd['type']})")
            continue
        if val is None and fd.get("required"):
            issues.append(f"{rid}: обязательное поле '{key}' = null")
            continue
        av = fd.get("allowedValues")
        if av and isinstance(val, str) and val not in av:
            issues.append(f"{rid}: '{key}'={val!r} вне allowedValues {av}")
        if av and isinstance(val, list):
            bad = [x for x in val if x not in av]
            if bad:
                issues.append(f"{rid}: '{key}' содержит значения вне allowedValues: {bad}")
    # 3. slug format + uniqueness
    slug = rec.get("slug")
    if isinstance(slug, str) and not slug_re.match(slug):
        issues.append(f"{rid}: slug '{slug}' не соответствует ^[a-z0-9]+(-[a-z0-9]+)*$")
    # 4. named contradiction checks
    if rec.get("openSource") is True:
        if not rec.get("license"):
            issues.append(f"{rid}: openSource=true без license")
        if not rec.get("sourceUrl"):
            issues.append(f"{rid}: openSource=true без sourceUrl")
    else:
        if rec.get("license") is not None:
            issues.append(f"{rid}: license заполнена при openSource!=true")
        if rec.get("sourceUrl") is not None:
            issues.append(f"{rid}: sourceUrl заполнен при openSource!=true")
    plats = rec.get("platforms")
    if plats == []:
        issues.append(f"{rid}: пустой platforms")
    if rec.get("status") == "active" and rec.get("yearLatestRelease") is not None:
        pass  # freshness judged in web pass, not here
    # prices without currency
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and pd.strip():
        money_digits = re.search(r"\d", pd)
        has_currency = re.search(r"[$€£¥₽]|USD|EUR|GBP|AUD|CAD|ZAR|руб|р\.|долл|евро|фунт", pd)
        if money_digits and not has_currency and rec.get("pricingModel") not in ("free",):
            issues.append(f"{rid}: priceDetails содержит числа без валюты: {pd!r}")
    if rec.get("pricingModel") == "free" and isinstance(pd, str) and re.search(r"\d+\s*[$€£]", pd):
        issues.append(f"{rid}: pricingModel=free, но в priceDetails есть платные суммы: {pd!r}")
    # features outside list
    feats = rec.get("features")
    if isinstance(feats, list):
        bad = [x for x in feats if x not in feature_keys]
        if bad:
            issues.append(f"{rid}: features вне списка схемы: {bad}")
    # audience sanity
    aud = rec.get("audience")
    if isinstance(aud, list) and len(aud) > 4:
        issues.append(f"{rid}: audience больше 4 значений: {aud}")

slugs = [r.get("slug") for r in records]
dupes = {s for s in slugs if slugs.count(s) > 1}
if dupes:
    issues.append(f"Дубликаты slug: {dupes}")

print(f"Записей: {len(records)}")
if extra_keys_seen:
    print(f"Лишние ключи в данных: {sorted(extra_keys_seen)}")
if issues:
    print(f"Проблемы ({len(issues)}):")
    for i in issues:
        print(" -", i)
else:
    print("Формальных проблем не найдено.")
