import json, re, sys

schema = json.load(open(r"D:\Projects\finance-apps-directory\schema\criteria.json", encoding="utf-8"))
batch = json.load(open(r"D:\Projects\finance-apps-directory\data\apps\batch-b108.json", encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
platform_keys = set(fields["platforms"]["allowedValues"])

type_ok = {
    "string": str, "text": str, "enum": str, "number": (int, float),
    "boolean": bool, "string[]": list,
}

problems = []
for i, rec in enumerate(batch):
    rid = rec.get("slug", f"#{i}")
    # missing required
    for key, f in fields.items():
        if key not in rec:
            problems.append(f"{rid}: ОТСУТСТВУЕТ поле {key}")
            continue
        v = rec[key]
        if v is None:
            if f.get("required"):
                problems.append(f"{rid}: required поле {key} = null")
            continue
        t = f["type"]
        if t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                problems.append(f"{rid}: {key} не string[]")
                continue
            if f.get("allowedValues"):
                for x in v:
                    if x not in f["allowedValues"]:
                        problems.append(f"{rid}: {key} значение '{x}' вне allowedValues")
            if key == "platforms" and len(v) == 0:
                problems.append(f"{rid}: platforms пуст")
            if key == "features":
                for x in v:
                    if x not in feature_keys:
                        problems.append(f"{rid}: features '{x}' нет в списке features схемы")
        elif t == "enum":
            if not isinstance(v, str):
                problems.append(f"{rid}: {key} не string")
            elif f.get("allowedValues") and v not in f["allowedValues"]:
                problems.append(f"{rid}: {key}='{v}' вне allowedValues")
        else:
            want = type_ok.get(t)
            if want and not isinstance(v, want):
                problems.append(f"{rid}: {key} тип {type(v).__name__}, ожидался {t}")
            if t == "number" and isinstance(v, bool):
                problems.append(f"{rid}: {key} boolean вместо number")
    # cross-field rules
    if rec.get("openSource") is True:
        if not rec.get("license") and not rec.get("sourceUrl"):
            problems.append(f"{rid}: openSource=true без license и sourceUrl")
    if rec.get("license") and rec.get("openSource") is not True:
        problems.append(f"{rid}: license заполнена при openSource!=true")
    if rec.get("sourceUrl") and rec.get("openSource") is not True:
        problems.append(f"{rid}: sourceUrl заполнен при openSource!=true")
    if rec.get("pricingModel") == "free" and rec.get("priceDetails") and "$" not in rec.get("priceDetails","") and "₽" not in rec.get("priceDetails","") and "€" not in rec.get("priceDetails","") and "Бесплатно" not in rec.get("priceDetails","") and "бесплатно" not in rec.get("priceDetails",""):
        problems.append(f"{rid}: цена без валюты/бесплатно? -> {rec['priceDetails']}")
    # rating ranges
    for rk in ("appStoreRating", "googlePlayRating"):
        rv = rec.get(rk)
        if rv is not None and not (1 <= rv <= 5):
            problems.append(f"{rid}: {rk}={rv} вне 1-5")
    # slug format
    if not re.fullmatch(r"[a-z0-9-]+", rec.get("slug","")):
        problems.append(f"{rid}: slug не соответствует [a-z0-9-]")
    # unknown heuristic fields that claim 'no' where evidence absent -> flag for manual look
    if rec.get("e2eEncryption") == "no":
        problems.append(f"{rid}: e2eEncryption='no' (проверить, есть ли источник)")

print(f"Записей: {len(batch)}")
print(f"Проблем: {len(problems)}")
for p in problems:
    print(" -", p)
