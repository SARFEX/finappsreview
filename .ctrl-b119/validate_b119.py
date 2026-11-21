import json, os, re, sys, glob

ROOT = "D:/Projects/finance-apps-directory"
SCHEMA = os.path.join(ROOT, "schema", "criteria.json")
BATCH = os.path.join(ROOT, "data", "apps", "batch-b119.json")

with open(SCHEMA, encoding="utf-8") as f:
    schema = json.load(f)
with open(BATCH, encoding="utf-8") as f:
    records = json.load(f)

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {x["key"] for x in schema["features"]}
CUR_YEAR = 2026

def type_ok(val, ftype):
    if val is None:
        return True
    if ftype in ("string", "text", "enum"):
        return isinstance(val, str)
    if ftype == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if ftype == "boolean":
        return isinstance(val, bool)
    if ftype == "string[]":
        return isinstance(val, list) and all(isinstance(x, str) for x in val)
    return False

problems = []
for i, r in enumerate(records):
    ident = r.get("name", f"record#{i}")
    # 1. required present & non-null
    for key, f in fields.items():
        if f.get("required") and (key not in r or r[key] is None or r[key] == ""):
            problems.append(f"[{ident}] required field missing/empty: {key}")
    # 2. unknown extra fields
    for key in r:
        if key not in fields:
            problems.append(f"[{ident}] unknown field not in schema: {key}")
    # 3. types
    for key, f in fields.items():
        if key in r and not type_ok(r[key], f["type"]):
            problems.append(f"[{ident}] wrong type for {key} (expected {f['type']}): {r[key]!r}")
    # 4. enums
    for key, f in fields.items():
        if f["type"] == "enum" and key in r and r[key] is not None:
            if r[key] not in f["allowedValues"]:
                problems.append(f"[{ident}] enum {key} not in allowedValues: {r[key]!r}")
    # 5. slug format
    slug = r.get("slug", "")
    if slug and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        problems.append(f"[{ident}] slug malformed: {slug!r}")
    # 6. features subset
    for feat in (r.get("features") or []):
        if feat not in feature_keys:
            problems.append(f"[{ident}] feature key outside schema list: {feat!r}")
    # 7. platforms non-empty + allowed
    plats = r.get("platforms")
    if not plats:
        problems.append(f"[{ident}] platforms empty")
    else:
        allowed_p = fields["platforms"]["allowedValues"]
        for p in plats:
            if p not in allowed_p:
                problems.append(f"[{ident}] platform not allowed: {p!r}")
    # 8. openSource=true requires license or sourceUrl
    if r.get("openSource") is True and not (r.get("license") or r.get("sourceUrl")):
        problems.append(f"[{ident}] openSource=true but license and sourceUrl both empty")
    if r.get("openSource") is not True and (r.get("license") is not None or r.get("sourceUrl") is not None):
        problems.append(f"[{ident}] license/sourceUrl filled but openSource is not true")
    # 9. status=active but no release in last ~2 years
    if r.get("status") == "active" and r.get("yearLatestRelease") is not None:
        if r["yearLatestRelease"] <= CUR_YEAR - 3:
            problems.append(f"[{ident}] status=active but yearLatestRelease={r['yearLatestRelease']} (stale)")
    # 10. currency in priceDetails when it mentions digits
    pd = r.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d", pd):
        if not re.search(r"[$€£₹¥₽]|CLP|MXN|USD|EUR|BRL|COP|PEN|GBP|INR|ARS|долл|€|₩", pd):
            problems.append(f"[{ident}] priceDetails has numbers but no currency marker: {pd!r}")
    # 11. supportChannels allowed values
    allowed_sc = fields["supportChannels"]["allowedValues"]
    for sc in (r.get("supportChannels") or []):
        if sc not in allowed_sc:
            problems.append(f"[{ident}] supportChannel outside list: {sc!r}")
    # 12. audience sanity (recommended set, soft check)
    rec_aud = {"физлица","фрилансеры","малый бизнес","средний бизнес","крупный бизнес","инвесторы","бухгалтеры","студенты","пары и семьи"}
    for a in (r.get("audience") or []):
        if a not in rec_aud:
            problems.append(f"[{ident}] audience value outside recommended set: {a!r}")
    # 13. ratings bounds
    for k in ("appStoreRating", "googlePlayRating"):
        v = r.get(k)
        if v is not None and not (1 <= v <= 5):
            problems.append(f"[{ident}] {k} out of 1-5: {v}")
    # 14. descriptions must contain Cyrillic (Russian text)
    for k in ("descriptionShort", "descriptionLong"):
        v = r.get(k)
        if isinstance(v, str) and not re.search(r"[а-яА-ЯёЁ]", v):
            problems.append(f"[{ident}] {k} has no Cyrillic (probably not Russian)")
    # 15. year sanity
    for k in ("yearCreated", "yearLatestRelease"):
        v = r.get(k)
        if v is not None and not (1990 <= v <= CUR_YEAR):
            problems.append(f"[{ident}] {k} implausible: {v}")

# duplicate slugs across whole catalog
slug_index = {}
for path in glob.glob(os.path.join(ROOT, "data", "apps", "batch-*.json")):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        continue
    if isinstance(data, list):
        for r in data:
            s = r.get("slug")
            if s:
                slug_index.setdefault(s, []).append(os.path.basename(path))
for s, paths in sorted(slug_index.items()):
    if len(paths) > 1:
        problems.append(f"DUPLICATE SLUG '{s}' in: {', '.join(paths)}")

print(f"records in batch: {len(records)}")
if problems:
    print(f"PROBLEMS ({len(problems)}):")
    for p in problems:
        print(" -", p)
else:
    print("OK: no schema/consistency problems found")
