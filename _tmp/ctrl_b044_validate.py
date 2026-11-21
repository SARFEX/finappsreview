import json, re, sys

BASE = r"D:\Projects\finance-apps-directory"
schema = json.load(open(BASE + r"\schema\criteria.json", encoding="utf-8"))
batch = json.load(open(BASE + r"\data\apps\batch-b044.json", encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
required = [k for k, f in fields.items() if f.get("required")]

CURRENCY_RE = re.compile(
    r"(€|\$|£|₽|₹|¥|₺|R\$|USD|EUR|GBP|AED|AUD|CAD|CHF|SEK|DKK|NOK|QAR|INR|BRL|SGD|NZD|CNY|ILS|ZAR|PKR|руб|рупий|рупии|тенге|гривн)", re.I)

def type_ok(val, t):
    if t in ("string", "text"):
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
for i, rec in enumerate(batch, 1):
    rid = rec.get("slug") or rec.get("name") or f"#{i}"
    keys = set(rec.keys())
    schema_keys = set(fields.keys())
    for k in keys - schema_keys:
        problems.append(f"[{rid}] лишнее поле, отсутствующее в схеме: {k}")
    for k in required:
        if k not in keys or rec.get(k) in (None, ""):
            problems.append(f"[{rid}] отсутствует обязательное поле: {k}")
    for k, v in rec.items():
        if k in fields and v is not None:
            f = fields[k]
            if not type_ok(v, f["type"]):
                problems.append(f"[{rid}] неверный тип поля {k} (ожидается {f['type']}): {type(v).__name__}")
            av = f.get("allowedValues")
            if av and isinstance(v, str) and v not in av:
                problems.append(f"[{rid}] {k}='{v}' вне allowedValues")
            if av and f["type"] == "string[]" and isinstance(v, list):
                for x in v:
                    if x not in av:
                        problems.append(f"[{rid}] {k}: элемент '{x}' вне allowedValues")
    # platforms
    pl = rec.get("platforms")
    if isinstance(pl, list):
        if not pl:
            problems.append(f"[{rid}] platforms пуст")
        for p in pl:
            if p not in fields["platforms"]["allowedValues"]:
                problems.append(f"[{rid}] platform '{p}' вне allowedValues")
    # slug
    sl = rec.get("slug", "")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", sl):
        problems.append(f"[{rid}] slug не соответствует [a-z0-9-]: '{sl}'")
    # openSource contradictions
    if rec.get("openSource") is True:
        if not rec.get("license"):
            problems.append(f"[{rid}] openSource=true без license")
        if not rec.get("sourceUrl"):
            problems.append(f"[{rid}] openSource=true без sourceUrl")
    else:
        for k in ("license", "sourceUrl"):
            if rec.get(k) not in (None,):
                problems.append(f"[{rid}] закрытый продукт, но {k} заполнено: {rec.get(k)}")
    # features
    for feat in rec.get("features") or []:
        if feat not in feature_keys:
            problems.append(f"[{rid}] feature '{feat}' отсутствует в списке features схемы")
    # price without currency
    pd_ = rec.get("priceDetails")
    if isinstance(pd_, str) and re.search(r"\d", pd_) and not CURRENCY_RE.search(pd_):
        problems.append(f"[{rid}] priceDetails содержит числа без валюты: '{pd_[:80]}'")
    # stale active
    yr = rec.get("yearLatestRelease")
    if rec.get("status") == "active" and isinstance(yr, int) and yr <= 2024:
        problems.append(f"[{rid}] status=active при последнем релизе {yr} (давно)")
    # cyrillic presence in descriptions
    for k in ("descriptionShort", "descriptionLong"):
        v = rec.get(k)
        if isinstance(v, str) and not re.search(r"[А-Яа-яЁё]", v):
            problems.append(f"[{rid}] {k} без кириллицы — возможно не по-русски")

print(f"Записей в батче: {len(batch)}")
if problems:
    print("НАЙДЕННЫЕ ПРОБЛЕМЫ:")
    for p in problems:
        print(" -", p)
else:
    print("Программные проверки схемы пройдены без замечаний.")
# duplicate slug / website check
from collections import Counter
dup_slugs = [s for s, c in Counter(r.get("slug") for r in batch).items() if c > 1]
dup_sites = [s for s, c in Counter(r.get("website") for r in batch).items() if c > 1]
if dup_slugs: print("Дубли слагов:", dup_slugs)
if dup_sites: print("Дубли сайтов:", dup_sites)
