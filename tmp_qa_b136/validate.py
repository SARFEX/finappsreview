import json, re, sys

SCHEMA = r"D:\Projects\finance-apps-directory\schema\criteria.json"
DATA = sys.argv[1]

with open(SCHEMA, encoding="utf-8") as f:
    schema = json.load(f)
with open(DATA, encoding="utf-8") as f:
    records = json.load(f)

fields = {fld["key"]: fld for fld in schema["fields"]}
feature_keys = {x["key"] for x in schema["features"]}
problems = []

def check(rec, i):
    rid = rec.get("slug", f"#{i}")
    # 1. unknown keys
    for k in rec:
        if k not in fields:
            problems.append(f"{rid}: неизвестное схеме поле '{k}'")
    # 2. missing required
    for k, fld in fields.items():
        if fld.get("required") and (k not in rec or rec[k] in (None, "")):
            problems.append(f"{rid}: отсутствует обязательное поле '{k}'")
    # 3. types + allowedValues
    for k, fld in fields.items():
        if k not in rec:
            continue
        v = rec[k]
        t = fld["type"]
        if v is None:
            continue
        if t == "string" and not isinstance(v, str):
            problems.append(f"{rid}: {k} должен быть string, получен {type(v).__name__}")
        elif t == "text" and not isinstance(v, str):
            problems.append(f"{rid}: {k} должен быть text(string), получен {type(v).__name__}")
        elif t == "number" and not isinstance(v, (int, float)) or isinstance(v, bool) and t == "number":
            problems.append(f"{rid}: {k} должен быть number, получен {type(v).__name__}={v!r}")
        elif t == "boolean" and not isinstance(v, bool):
            problems.append(f"{rid}: {k} должен быть boolean, получен {type(v).__name__}={v!r}")
        elif t == "enum":
            av = fld.get("allowedValues")
            if av and v not in av:
                problems.append(f"{rid}: {k}={v!r} вне allowedValues {av}")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                problems.append(f"{rid}: {k} должен быть string[], получен {v!r}")
            else:
                av = fld.get("allowedValues")
                if av:
                    for x in v:
                        if x not in av:
                            problems.append(f"{rid}: {k}: элемент {x!r} вне allowedValues")
    # 4. domain checks
    if rec.get("slug") and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", rec["slug"]):
        problems.append(f"{rid}: slug не соответствует формату a-z/0-9/дефисы: {rec['slug']!r}")
    if rec.get("website") and not re.match(r"^https?://", rec["website"] or ""):
        problems.append(f"{rid}: website не URL: {rec['website']!r}")
    plats = rec.get("platforms")
    if isinstance(plats, list) and len(plats) == 0:
        problems.append(f"{rid}: пустой platforms")
    if rec.get("openSource") is True and (not rec.get("license") or not rec.get("sourceUrl")):
        problems.append(f"{rid}: openSource=true без license или sourceUrl")
    if rec.get("openSource") is False and (rec.get("license") or rec.get("sourceUrl")):
        problems.append(f"{rid}: openSource=false, но заполнены license/sourceUrl")
    if isinstance(rec.get("features"), list):
        for x in rec["features"]:
            if x not in feature_keys:
                problems.append(f"{rid}: features: ключ {x!r} отсутствует в списке features схемы")
    for rk in ("appStoreRating", "googlePlayRating"):
        v = rec.get(rk)
        if isinstance(v, (int, float)) and not (1 <= v <= 5):
            problems.append(f"{rid}: {rk}={v} вне шкалы 1-5")
    yr = rec.get("yearCreated")
    if isinstance(yr, (int, float)) and not (1990 <= yr <= 2026):
        problems.append(f"{rid}: yearCreated={yr} подозрителен")
    if isinstance(rec.get("yearLatestRelease"), (int, float)) and rec["yearLatestRelease"] < (yr or 0):
        problems.append(f"{rid}: yearLatestRelease < yearCreated")
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and pd.strip() and "$" not in pd and "₽" not in pd and "₦" not in pd \
       and "KSh" not in pd and "EGP" not in pd and "%" not in pd and "₱" not in pd and "рупи" not in pd \
       and "песо" not in pd and "бесплатно" not in pd.lower() and "Free" not in pd and "0%" not in pd \
       and "комисси" not in pd.lower() and "ставки" not in pd.lower() and "процент" not in pd.lower():
        problems.append(f"{rid}: priceDetails без явной валюты/цены: {pd!r}")
    # multiUser allowed values lack allowedValues in schema? it has them; enum check covers
    if rec.get("status") == "active" and isinstance(rec.get("yearLatestRelease"), int) and rec["yearLatestRelease"] <= 2024:
        problems.append(f"{rid}: status=active при последнем релизе {rec['yearLatestRelease']} (давно?)")

for i, rec in enumerate(records, 1):
    check(rec, i)

# slug uniqueness
slugs = [r.get("slug") for r in records]
dups = {s for s in slugs if slugs.count(s) > 1}
if dups:
    problems.append(f"дубликаты slug: {dups}")

print(f"Записей: {len(records)}")
if problems:
    print("ПРОБЛЕМЫ:")
    for p in problems:
        print(" -", p)
else:
    print("Формальных проблем не найдено")
