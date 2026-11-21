import json, re, sys

base = r"D:\Projects\finance-apps-directory"
with open(base + r"\schema\criteria.json", encoding="utf-8") as f:
    schema = json.load(f)
with open(base + r"\data\apps\batch-b130.json", encoding="utf-8") as f:
    records = json.load(f)

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {x["key"] for x in schema["features"]}
required = [k for k, v in fields.items() if v.get("required")]

def type_ok(val, t):
    if val is None:
        return True
    if t == "string" or t == "text":
        return isinstance(val, str)
    if t == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if t == "boolean":
        return isinstance(val, bool)
    if t == "string[]":
        return isinstance(val, list) and all(isinstance(x, str) for x in val)
    if t == "enum":
        return isinstance(val, str)
    return True

problems = []
slugs = {}
for i, rec in enumerate(records):
    rid = rec.get("slug") or rec.get("name") or f"#{i}"
    slugs.setdefault(rid, []).append(i)
    for k, v in rec.items():
        if k not in fields:
            problems.append(f"{rid}: поле '{k}' отсутствует в схеме")
    for k in fields:
        if k not in rec:
            problems.append(f"{rid}: отсутствует поле схемы '{k}' (required={fields[k].get('required')})")
            continue
        val = rec[k]
        t = fields[k]["type"]
        if fields[k].get("required") and val is None:
            problems.append(f"{rid}: required поле '{k}' = null")
        if not type_ok(val, t):
            problems.append(f"{rid}: '{k}' не соответствует типу {t}: {val!r}")
        av = fields[k].get("allowedValues")
        if av and val is not None and t == "enum" and val not in av:
            problems.append(f"{rid}: '{k}'={val!r} вне allowedValues")
        if av and val is not None and t == "string[]" and any(x not in av for x in val):
            bad = [x for x in val if x not in av]
            problems.append(f"{rid}: '{k}' содержит значения вне allowedValues: {bad}")
    # slug format
    if isinstance(rec.get("slug"), str) and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", rec["slug"]):
        problems.append(f"{rid}: slug не по формату: {rec['slug']!r}")
    # contradictions
    if rec.get("openSource") is True and (not rec.get("license") or not rec.get("sourceUrl")):
        problems.append(f"{rid}: openSource=true без license/sourceUrl")
    if rec.get("platforms") is not None and len(rec.get("platforms") or []) == 0:
        problems.append(f"{rid}: пустой platforms")
    # features subset
    fv = rec.get("features")
    if isinstance(fv, list):
        bad = [x for x in fv if x not in feature_keys]
        if bad:
            problems.append(f"{rid}: features вне списка: {bad}")
    # price currency heuristic: digits present -> need currency marker or percent
    pd_ = rec.get("priceDetails")
    if isinstance(pd_, str) and re.search(r"\d", pd_):
        if not re.search(r"[€$₽£¥]|\b(SEK|USD|EUR|GBP|NOK|DKK|CHF|CNY|JPY|INR|BRL|RUB|UAH|PLN|CZK|HUF|TRY|MXN)\b|%", pd_):
            problems.append(f"{rid}: priceDetails содержит числа без валюты: {pd_!r}")
    # russian descriptions heuristic
    for dk in ("descriptionShort", "descriptionLong"):
        d = rec.get(dk)
        if isinstance(d, str) and d and not re.search(r"[а-яА-ЯёЁ]", d):
            problems.append(f"{rid}: {dk} без кириллицы — не по-русски?")

for slug, idxs in slugs.items():
    if len(idxs) > 1:
        problems.append(f"дубликат slug '{slug}' в записях {idxs}")

print(f"Записей: {len(records)}")
if problems:
    print(f"Проблемы ({len(problems)}):")
    for p in problems:
        print(" -", p)
else:
    print("Проблем не найдено.")
