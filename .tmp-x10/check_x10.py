import json, re, sys

SCHEMA = r"D:\Projects\finance-apps-directory\schema\criteria.json"
DATA = sys.argv[1]

with open(SCHEMA, encoding="utf-8") as f:
    schema = json.load(f)
fields = {fl["key"]: fl for fl in schema["fields"]}
feature_keys = {x["key"] for x in schema["features"]}

with open(DATA, encoding="utf-8") as f:
    data = json.load(f)

scalar_types = {"string": str, "text": str, "enum": str, "number": (int, float)}
slug_re = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
currency_re = re.compile(r"[$€£₽]|\bUSD\b|\bEUR\b|\bRUB\b|\bруб\b|₹|INR|BYN|₴|₸")
num_re = re.compile(r"\d")

def is_list_of_str(v):
    return isinstance(v, list) and all(isinstance(x, str) for x in v)

total_issues = 0
for i, rec in enumerate(data, 1):
    issues = []
    rid = rec.get("slug") or rec.get("name") or f"#{i}"

    extra = sorted(set(rec) - set(fields))
    if extra:
        issues.append(f"лишние поля: {extra}")
    missing = [k for k, fl in fields.items() if fl.get("required") and k not in rec]
    if missing:
        issues.append(f"нет обязательных полей: {missing}")

    for key, val in rec.items():
        fl = fields.get(key)
        if fl is None:
            continue
        t = fl["type"]
        if val is None:
            if fl.get("required"):
                issues.append(f"{key}: null у обязательного поля")
            continue
        if t == "string[]":
            if not is_list_of_str(val):
                issues.append(f"{key}: не массив строк ({val!r})")
                continue
            if val == [] and key == "platforms":
                issues.append("platforms: пустой массив")
        elif t in scalar_types:
            if t == "boolean":
                if not isinstance(val, bool):
                    issues.append(f"{key}: не boolean ({val!r})")
                    continue
            elif not isinstance(val, scalar_types[t]) or isinstance(val, bool):
                issues.append(f"{key}: ожидался {t}, получено {type(val).__name__} ({val!r})")
                continue
        if t == "enum" and "allowedValues" in fl and val not in fl["allowedValues"]:
            issues.append(f"{key}: значение вне allowedValues ({val!r})")

    # enums in arrays
    for key in ("platforms", "supportChannels"):
        av = fields[key].get("allowedValues")
        if rec.get(key):
            bad = [x for x in rec[key] if x not in av]
            if bad:
                issues.append(f"{key}: вне allowedValues {bad}")
    if rec.get("features"):
        bad = [x for x in rec["features"] if x not in feature_keys]
        if bad:
            issues.append(f"features: ключи вне списка схемы {bad}")

    if not slug_re.match(rec.get("slug") or ""):
        issues.append(f"slug: не подходит по шаблону ({rec.get('slug')!r})")
    if not str(rec.get("website", "")).startswith("http"):
        issues.append(f"website: не URL ({rec.get('website')!r})")

    if rec.get("openSource") is True and not rec.get("license") and not rec.get("sourceUrl"):
        issues.append("openSource=true без license и sourceUrl")
    if rec.get("openSource") is False and (rec.get("license") or rec.get("sourceUrl")):
        issues.append("openSource=false, но заполнены license/sourceUrl")

    pd = rec.get("priceDetails")
    if isinstance(pd, str) and num_re.search(pd) and not currency_re.search(pd):
        issues.append(f"priceDetails: числа без валюты ({pd[:60]}...)")

    # arrays of strings allowed for these optional fields; check str elements
    for key in ("audience", "integrations", "languages", "regions", "certifications", "importFormats"):
        if key in rec and rec[key] is not None and not is_list_of_str(rec[key]):
            issues.append(f"{key}: не массив строк")

    for key in ("yearCreated", "yearLatestRelease", "appStoreRating", "googlePlayRating", "ratingsCount"):
        v = rec.get(key)
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float))):
            issues.append(f"{key}: не number ({v!r})")

    if issues:
        total_issues += len(issues)
        print(f"--- [{i}] {rid}")
        for s in issues:
            print("   * " + s)

print(f"\nИтого записей: {len(data)}; проблем: {total_issues}")
