import json, re, sys, glob, os

base = r"D:/Projects/finance-apps-directory"
schema = json.load(open(os.path.join(base, "schema", "criteria.json"), encoding="utf-8"))
batch_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(base, "data", "apps", "batch-b055.json")
batch = json.load(open(batch_path, encoding="utf-8"))

schema_keys = [f["key"] for f in schema["fields"]]
fmap = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}

# slugs across whole catalog for uniqueness check
all_slugs = {}
for bf in glob.glob(os.path.join(base, "data", "apps", "batch-*.json")):
    try:
        data = json.load(open(bf, encoding="utf-8"))
        for r in data:
            all_slugs.setdefault(r.get("slug"), []).append(os.path.basename(bf))
    except Exception as e:
        print(f"[warn] cannot parse {bf}: {e}")

problems = []
def p(rec, msg):
    problems.append(f"{rec.get('name','?')}: {msg}")

def type_ok(val, t):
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

CURRENCY_HINTS = re.compile(r"[$€£₽¥]|[A-Z]{3}\b|₸|kr\.|DKK|EUR|USD|GBP|RUB|руб|тенге|крон")

for rec in batch:
    name = rec.get("name", "?")
    # key set
    missing = [k for k in schema_keys if k not in rec]
    extra = [k for k in rec if k not in schema_keys]
    if missing: p(rec, f"отсутствуют поля: {missing}")
    if extra: p(rec, f"лишние поля: {extra}")
    for k, f in fmap.items():
        if k not in rec: continue
        v = rec[k]
        if v is None:
            if f.get("required"): p(rec, f"required поле {k} = null")
            continue
        if not type_ok(v, f["type"]):
            p(rec, f"{k}: тип {type(v).__name__} не соответствует {f['type']}")
            continue
        if f["type"] == "enum" and v not in f["allowedValues"]:
            p(rec, f"{k}: '{v}' вне allowedValues")
        if f["type"] == "string[]" and f.get("allowedValues"):
            bad = [x for x in v if x not in f["allowedValues"]]
            if bad: p(rec, f"{k}: значения вне allowedValues: {bad}")
    if "slug" in rec and isinstance(rec["slug"], str) and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", rec["slug"]):
        p(rec, f"slug '{rec['slug']}' не соответствует шаблону")
    if isinstance(rec.get("name"), str) and not rec["name"].strip():
        p(rec, "name пустой")
    if isinstance(rec.get("website"), str) and not rec["website"].startswith(("http://", "https://")):
        p(rec, f"website '{rec['website']}' не URL")
    # contradictions
    if rec.get("openSource") is True:
        if not rec.get("license") and not rec.get("sourceUrl"):
            p(rec, "openSource=true без license и sourceUrl")
        if rec.get("license") and rec.get("sourceUrl") is None:
            p(rec, "openSource=true с license, но без sourceUrl")
    if rec.get("platforms") == []:
        p(rec, "platforms пустой массив")
    if isinstance(rec.get("features"), list):
        bad = [x for x in rec["features"] if x not in feature_keys]
        if bad: p(rec, f"features вне списка схемы: {bad}")
    pd_ = rec.get("priceDetails")
    if isinstance(pd_, str) and pd_.strip() and not CURRENCY_HINTS.search(pd_):
        p(rec, f"priceDetails без валюты: '{pd_[:60]}...'")
    for fld in ("descriptionShort", "descriptionLong"):
        v = rec.get(fld)
        if isinstance(v, str) and len(v.strip()) < 60:
            p(rec, f"{fld} подозрительно короткий ({len(v.strip())} симв.)")
    if rec.get("license") is not None and rec.get("openSource") is not True:
        p(rec, "license заполнена при openSource=false")
    if rec.get("sourceUrl") is not None and rec.get("openSource") is not True:
        p(rec, "sourceUrl заполнен при openSource=false")
    if rec.get("pricingModel") == "free" and isinstance(rec.get("priceDetails"), str) and "free" not in pd_.lower() and "беспл" not in pd_.lower():
        p(rec, "pricingModel=free, но priceDetails не подтверждает")

# slug uniqueness across catalog
for rec in batch:
    owners = all_slugs.get(rec.get("slug"), [])
    if len(owners) > 1:
        p(rec, f"slug '{rec['slug']}' встречается в: {owners}")

print(f"Записей в батче: {len(batch)}")
print(f"Проблем: {len(problems)}")
for x in problems:
    print(" -", x)
