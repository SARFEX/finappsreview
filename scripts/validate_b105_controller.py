import json, re, sys

BASE = r"D:\Projects\finance-apps-directory"
with open(BASE + r"\schema\criteria.json", encoding="utf-8") as f:
    schema = json.load(f)
with open(BASE + r"\data\apps\batch-b105.json", encoding="utf-8") as f:
    data = json.load(f)

fields = {fd["key"]: fd for fd in schema["fields"]}
feature_keys = {fe["key"] for fe in schema["features"]}
enum_fields = {k: v["allowedValues"] for k, v in fields.items() if v["type"] == "enum" and "allowedValues" in v}
required = [k for k, v in fields.items() if v.get("required")]
arr_fields = {k for k, v in fields.items() if v["type"] == "string[]"}
num_fields = {k for k, v in fields.items() if v["type"] == "number"}

errors = []
warnings = []

def check(rec, i):
    name = rec.get("name", f"<record {i}>")
    # 1. required fields
    for k in required:
        if k not in rec:
            errors.append(f"[{name}] отсутствует обязательное поле {k}")
    # 2. all schema fields present (full coverage)
    missing_optional = [k for k in fields if k not in rec]
    if missing_optional:
        warnings.append(f"[{name}] нет необязательных полей: {missing_optional}")
    extra = [k for k in rec if k not in fields]
    if extra:
        errors.append(f"[{name}] поля вне схемы: {extra}")
    # 3. enums
    for k, allowed in enum_fields.items():
        v = rec.get(k)
        if v is None:
            continue
        if v not in allowed:
            errors.append(f"[{name}] {k}={v!r} вне allowedValues {allowed}")
    # 4. array-of-string fields with allowed item values
    for k in arr_fields:
        v = rec.get(k)
        if v is None:
            continue
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            errors.append(f"[{name}] {k} должен быть string[], получено {v!r}")
        elif k in enum_fields:
            for x in v:
                if x not in enum_fields[k]:
                    errors.append(f"[{name}] {k}: элемент {x!r} вне allowedValues")
    # 5. features subset
    fv = rec.get("features")
    if isinstance(fv, list):
        for x in fv:
            if x not in feature_keys:
                errors.append(f"[{name}] features: ключ {x!r} не входит в список схемы")
    # 6. numbers
    for k in num_fields:
        v = rec.get(k)
        if v is not None and not isinstance(v, (int, float)):
            errors.append(f"[{name}] {k} должен быть number, получено {type(v).__name__}")
    yv = rec.get("yearCreated"); yl = rec.get("yearLatestRelease")
    if isinstance(yv, (int, float)) and not (1990 <= yv <= 2026):
        errors.append(f"[{name}] yearCreated={yv} вне правдоподобного диапазона")
    if isinstance(yl, (int, float)) and not (1990 <= yl <= 2026):
        errors.append(f"[{name}] yearLatestRelease={yl} вне правдоподобного диапазона")
    r = rec.get("appStoreRating")
    if isinstance(r, (int, float)) and not (1 <= r <= 5):
        errors.append(f"[{name}] appStoreRating={r} вне шкалы 1-5")
    # 7. slug format + uniqueness handled globally
    s = rec.get("slug", "")
    if not re.fullmatch(r"[a-z0-9-]+", s):
        errors.append(f"[{name}] slug={s!r} не соответствует ^[a-z0-9-]+$")
    # 8. openSource consistency
    if rec.get("openSource") is True:
        if not rec.get("license") or not rec.get("sourceUrl"):
            errors.append(f"[{name}] openSource=true без license/sourceUrl")
    else:
        if rec.get("license") is not None or rec.get("sourceUrl") is not None:
            errors.append(f"[{name}] license/sourceUrl заполнены при openSource != true")
    # 9. empty platforms
    if rec.get("platforms") is not None and len(rec.get("platforms", [])) == 0:
        errors.append(f"[{name}] platforms пуст")
    # 10. priceDetails with digits must contain a currency symbol/code
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d(?!\s*%)", pd) and not re.search(r"[$€£₽]|USD|EUR|GBP|RUB|руб|фунт|евро|долл|млн|млрд|цент", pd):
        errors.append(f"[{name}] priceDetails содержит число без валюты: {pd!r}")
    # 11. verificationNotes presence for controlled records
    if not rec.get("verificationNotes"):
        errors.append(f"[{name}] verificationNotes пуст — запись не помечена контролёром")
    # 12. status sanity
    if rec.get("status") == "active" and isinstance(yl, (int, float)) and yl <= 2024:
        warnings.append(f"[{name}] status=active при yearLatestRelease={yl} — проверить, не заброшен ли продукт")

slugs = []
for i, rec in enumerate(data, 1):
    check(rec, i)
    slugs.append(rec.get("slug"))
dupes = [s for s in set(slugs) if slugs.count(s) > 1]
if dupes:
    errors.append(f"Дубликаты slug: {dupes}")

print(f"Записей: {len(data)}")
print(f"Ошибок: {len(errors)}")
for e in errors:
    print("  ERROR:", e)
print(f"Предупреждений: {len(warnings)}")
for w in warnings:
    print("  WARN:", w)
print("RESULT:", "PASS" if not errors else "FAIL")
sys.exit(0 if not errors else 1)
