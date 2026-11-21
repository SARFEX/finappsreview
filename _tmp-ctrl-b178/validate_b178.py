import json, re, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE = r"D:\Projects\finance-apps-directory"
with open(os.path.join(BASE, "schema", "criteria.json"), encoding="utf-8") as f:
    schema = json.load(f)
with open(os.path.join(BASE, "data", "apps", "batch-b178.json"), encoding="utf-8") as f:
    records = json.load(f)

field_specs = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
issues = []
slugs_seen = {}

def type_ok(val, t):
    if t in ("string", "text"):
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

for i, rec in enumerate(records):
    rid = rec.get("slug") or f"record#{i}"
    # unknown extra fields
    for k in rec:
        if k not in field_specs:
            issues.append(f"[{rid}] лишнее поле '{k}' — его нет в схеме")
    # required fields
    for key, spec in field_specs.items():
        if spec.get("required"):
            if key not in rec or rec[key] is None or (isinstance(rec[key], str) and not rec[key].strip()):
                issues.append(f"[{rid}] обязательное поле '{key}' отсутствует/пусто")
    # types and enums
    for key, val in rec.items():
        if key not in field_specs:
            continue
        spec = field_specs[key]
        if val is None:
            continue
        if not type_ok(val, spec["type"]):
            issues.append(f"[{rid}] '{key}': тип не соответствует {spec['type']} (значение: {val!r})")
            continue
        if spec["type"] == "enum" and "allowedValues" in spec and val not in spec["allowedValues"]:
            issues.append(f"[{rid}] '{key}': значение '{val}' вне allowedValues {spec['allowedValues']}")
        if spec["type"] == "string[]" and "allowedValues" in spec:
            for x in val:
                if x not in spec["allowedValues"]:
                    issues.append(f"[{rid}] '{key}': элемент '{x}' вне allowedValues")
        if spec["type"] == "string[]" and key == "features":
            for x in val:
                if x not in feature_keys:
                    issues.append(f"[{rid}] features: элемент '{x}' не входит в список возможностей схемы")
    # slug format
    slug = rec.get("slug")
    if slug and not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        issues.append(f"[{rid}] slug '{slug}' не соответствует формату (a-z, 0-9, дефисы)")
    if slug:
        slugs_seen.setdefault(slug, []).append(rid)
    # contradictions
    if rec.get("openSource") is True:
        if not rec.get("license"):
            issues.append(f"[{rid}] openSource=true без license")
        if not rec.get("sourceUrl"):
            issues.append(f"[{rid}] openSource=true без sourceUrl")
    else:
        for k in ("license", "sourceUrl"):
            if rec.get(k) is not None:
                issues.append(f"[{rid}] openSource=false, но '{k}' заполнено ({rec.get(k)})")
    plats = rec.get("platforms")
    if plats == []:
        issues.append(f"[{rid}] platforms пуст")
    if rec.get("status") == "discontinued" and rec.get("yearLatestRelease") and rec["yearLatestRelease"] >= 2025:
        issues.append(f"[{rid}] status=discontinued, но yearLatestRelease={rec['yearLatestRelease']} — противоречие?")
    # price without currency: look for digits without currency symbols/codes in priceDetails
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and pd.strip() and re.search(r"\d", pd):
        if not re.search(r"(USD|AUD|MXN|CAD|BRL|EUR|GBP|R\$|\$|₽|€|£|USDC|MX\$)", pd):
            issues.append(f"[{rid}] priceDetails содержит цифры без валюты: {pd!r}")
    # audience empty array
    for arrk in ("audience", "features", "languages", "regions", "certifications", "importFormats"):
        v = rec.get(arrk)
        if isinstance(v, list) and len(v) == 0:
            # empty arrays allowed for some (importFormats explicitly), flag others only if required
            if field_specs[arrk].get("required"):
                issues.append(f"[{rid}] '{arrk}' пуст")

# slug uniqueness across whole catalog
catalog_dir = os.path.join(BASE, "data", "apps")
all_slugs = {}
for fn in os.listdir(catalog_dir):
    if not fn.endswith(".json") or not fn.startswith("batch-"):
        continue
    try:
        with open(os.path.join(catalog_dir, fn), encoding="utf-8") as f:
            batch = json.load(f)
        for r in batch:
            if isinstance(r, dict) and r.get("slug"):
                all_slugs.setdefault(r["slug"], []).append(fn.replace("batch-", "").replace(".json", ""))
    except Exception as e:
        print(f"WARN: не удалось прочитать {fn}: {e}")

for slug, batches in sorted(all_slugs.items()):
    if len(batches) > 1:
        print(f"ДУБЛЬ SLUG '{slug}' в батчах: {', '.join(sorted(set(batches)))}")

for slug, ids in slugs_seen.items():
    if len(ids) > 1:
        issues.append(f"внутри батча дублируется slug '{slug}'")

print(f"\nЗаписей в батче: {len(records)}")
print(f"Всего slug в каталоге: {len(all_slugs)}")
print(f"\n=== ПРОБЛЕМЫ ({len(issues)}) ===")
for x in issues:
    print(" -", x)
