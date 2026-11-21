# Validation of data/apps/batch-b184.json against schema/criteria.json
# Read-only check; run with: python -I scripts/validate_batch_b184.py
import json, re, sys

with open(r"D:\Projects\finance-apps-directory\schema\criteria.json", encoding="utf-8") as f:
    schema = json.load(f)
with open(r"D:\Projects\finance-apps-directory\data\apps\batch-b184.json", encoding="utf-8") as f:
    batch = json.load(f)

field_defs = {fd["key"]: fd for fd in schema["fields"]}
feature_keys = {x["key"] for x in schema["features"]}
slug_re = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
cyr = re.compile(r"[а-яёА-ЯЁ]")

problems = []

def check(rec, idx):
    name = rec.get("name", f"<record #{idx}>")
    # 1. unknown keys
    for k in rec:
        if k not in field_defs:
            problems.append(f"{name}: неизвестное схеме поле '{k}'")
    for k, fd in field_defs.items():
        v = rec.get(k, "<MISSING>")
        if v == "<MISSING>":
            problems.append(f"{name}: отсутствует поле '{k}' (required={fd['required']})")
            continue
        if v is None:
            if fd["required"]:
                problems.append(f"{name}: required-поле '{k}' = null")
            continue
        t = fd["type"]
        if t == "string" or t == "text":
            if not isinstance(v, str):
                problems.append(f"{name}: '{k}' должен быть string, получен {type(v).__name__}")
        elif t == "number":
            if not isinstance(v, (int, float)) or isinstance(v, bool):
                problems.append(f"{name}: '{k}' должен быть number, получен {type(v).__name__}")
        elif t == "boolean":
            if not isinstance(v, bool):
                problems.append(f"{name}: '{k}' должен быть boolean, получен {type(v).__name__}")
        elif t in ("string[]",):
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                problems.append(f"{name}: '{k}' должен быть string[]")
            elif v == []:
                problems.append(f"{name}: '{k}' — пустой массив")
        if "allowedValues" in fd and v not in ("<MISSING>",):
            if isinstance(v, str) and v not in fd["allowedValues"]:
                problems.append(f"{name}: '{k}'='{v}' вне allowedValues")
    # 2. slug format
    s = rec.get("slug")
    if isinstance(s, str) and not slug_re.match(s):
        problems.append(f"{name}: slug '{s}' не соответствует ^[a-z0-9]+(-[a-z0-9]+)*$")
    # 3. openSource consistency
    os_ = rec.get("openSource")
    if os_ is True and not rec.get("sourceUrl"):
        problems.append(f"{name}: openSource=true без sourceUrl")
    if os_ is True and not rec.get("license"):
        problems.append(f"{name}: openSource=true без license")
    if os_ is False:
        if rec.get("license") is not None:
            problems.append(f"{name}: license должен быть null при openSource=false")
        if rec.get("sourceUrl") is not None:
            problems.append(f"{name}: sourceUrl должен быть null при openSource=false")
    # 4. features keys
    feats = rec.get("features")
    if isinstance(feats, list):
        for fk in feats:
            if fk not in feature_keys:
                problems.append(f"{name}: feature '{fk}' вне списка возможностей схемы")
    # 5. priceDetails currency if pricing present
    pm = rec.get("pricingModel")
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and pm not in (None, "free", "unknown"):
        if not re.search(r"(\$|₽|€|£|USD|RUB|EUR|руб)", pd):
            problems.append(f"{name}: priceDetails без обозначения валюты")
    # 6. description language: Cyrillic share of letters
    for dk in ("descriptionShort", "descriptionLong"):
        d = rec.get(dk)
        if isinstance(d, str):
            letters = re.findall(r"[A-Za-zА-Яа-яёЁ]", d)
            if letters:
                cyr_share = sum(1 for x in letters if cyr.match(x)) / len(letters)
                if cyr_share < 0.6:
                    problems.append(f"{name}: {dk} — доля кириллицы {cyr_share:.0%}, похоже не на русский текст")
    # 7. status / year sanity
    ylr, yc = rec.get("yearLatestRelease"), rec.get("yearCreated")
    if isinstance(ylr, int) and ylr > 2026:
        problems.append(f"{name}: yearLatestRelease={ylr} в будущем")
    if isinstance(yc, int) and isinstance(ylr, int) and ylr < yc:
        problems.append(f"{name}: yearLatestRelease ({ylr}) раньше yearCreated ({yc})")
    # 8. ratings sanity
    for rk in ("appStoreRating", "googlePlayRating"):
        rv = rec.get(rk)
        if isinstance(rv, (int, float)) and not (1 <= rv <= 5):
            problems.append(f"{name}: {rk}={rv} вне шкалы 1-5")
    # 9. supportChannels / platforms values already covered by allowedValues

for i, rec in enumerate(batch, 1):
    check(rec, i)

# slug uniqueness across the batch
slugs = [r.get("slug") for r in batch if isinstance(r, dict)]
for sl in set(slugs):
    if slugs.count(sl) > 1:
        problems.append(f"дубликат slug '{sl}' в батче")

if problems:
    print(f"НАЙДЕНО ПРОБЛЕМ: {len(problems)}")
    for p in problems:
        print(" -", p)
else:
    print("OK: нарушений схемы не найдено")
print(f"\nЗаписей в батче: {len(batch)}")
for rec in batch:
    print(f" - {rec.get('name')} | category={rec.get('category')} | status={rec.get('status')} | platforms={rec.get('platforms')} | verificationNotes={'есть' if rec.get('verificationNotes') else 'null'}")
