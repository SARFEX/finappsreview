import json, re

BASE = r"D:\Projects\finance-apps-directory"
schema = json.load(open(BASE + r"\schema\criteria.json", encoding="utf-8"))
data = json.load(open(BASE + r"\data\apps\batch-b107.json", encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feat_keys = {f["key"] for f in schema["features"]}
errors, warns = [], []

for i, rec in enumerate(data):
    rid = rec.get("slug", f"#{i}")
    # required fields present and non-empty
    for k, f in fields.items():
        if f["required"] and (k not in rec or rec[k] is None or rec[k] == ""):
            errors.append(f"{rid}: required '{k}' missing/empty")
    # unknown fields
    for k in rec:
        if k not in fields:
            errors.append(f"{rid}: unknown field '{k}'")
    # types & allowedValues
    for k, f in fields.items():
        if k not in rec:
            continue
        v = rec[k]
        if v is None:
            continue
        t = f["type"]
        if t in ("string", "text"):
            if not isinstance(v, str):
                errors.append(f"{rid}: {k} must be string, got {type(v).__name__}")
        elif t == "number":
            if not isinstance(v, (int, float)) or isinstance(v, bool):
                errors.append(f"{rid}: {k} must be number, got {type(v).__name__}")
        elif t == "boolean":
            if not isinstance(v, bool):
                errors.append(f"{rid}: {k} must be boolean, got {type(v).__name__}")
        elif t == "enum":
            if not isinstance(v, str) or v not in f.get("allowedValues", []):
                errors.append(f"{rid}: {k}='{v}' not in allowedValues")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                errors.append(f"{rid}: {k} must be string[]")
            elif f.get("allowedValues"):  # only fields that define allowedValues (e.g. platforms)
                for x in v:
                    if x not in f["allowedValues"]:
                        errors.append(f"{rid}: {k} value '{x}' not allowed")
    # features whitelist
    for x in rec.get("features") or []:
        if x not in feat_keys:
            errors.append(f"{rid}: feature '{x}' not in schema features")
    # slug format
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", rec.get("slug", "")):
        errors.append(f"{rid}: bad slug format '{rec.get('slug')}'")
    # platforms non-empty + allowed (covered above, but emptiness check)
    if "platforms" in rec and not rec["platforms"]:
        errors.append(f"{rid}: platforms is empty")
    # openSource consistency
    if rec.get("openSource") is True:
        if not rec.get("license"):
            errors.append(f"{rid}: openSource=true without license")
        if not rec.get("sourceUrl"):
            errors.append(f"{rid}: openSource=true without sourceUrl")
    if rec.get("openSource") is False:
        if rec.get("license") is not None:
            errors.append(f"{rid}: openSource=false but license set")
        if rec.get("sourceUrl") is not None:
            errors.append(f"{rid}: openSource=false but sourceUrl set")
    # priceDetails with digits must carry a currency symbol/code
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d", pd) and not re.search(r"[$€£₽¥]|USD|EUR|RUB|руб|коп", pd):
        warns.append(f"{rid}: priceDetails has digits but no currency: '{pd}'")
    # Russian descriptions
    for dk in ("descriptionShort", "descriptionLong"):
        dv = rec.get(dk)
        if isinstance(dv, str) and not re.search(r"[а-яА-ЯёЁ]", dv):
            errors.append(f"{rid}: {dk} has no Cyrillic — not Russian?")
    # ratings in range
    for rk in ("appStoreRating", "googlePlayRating"):
        v = rec.get(rk)
        if isinstance(v, (int, float)) and not (1 <= v <= 5):
            errors.append(f"{rid}: {rk}={v} outside 1-5")
    # year plausibility (today 2026-11-01)
    for yk in ("yearCreated", "yearLatestRelease"):
        v = rec.get(yk)
        if isinstance(v, (int, float)) and not (1990 <= v <= 2026):
            errors.append(f"{rid}: {yk}={v} implausible")
    # yearLatestRelease must not be before yearCreated
    yc, yl = rec.get("yearCreated"), rec.get("yearLatestRelease")
    if isinstance(yc, (int, float)) and isinstance(yl, (int, float)) and yl < yc:
        errors.append(f"{rid}: yearLatestRelease {yl} < yearCreated {yc}")
    # status active + null latest release year is just unknown, fine; but active + old yearLatestRelease
    if rec.get("status") == "active" and isinstance(yl, (int, float)) and yl <= 2023:
        warns.append(f"{rid}: status=active but yearLatestRelease={yl} (old)")

slugs = [r.get("slug") for r in data]
dupes = sorted({s for s in slugs if slugs.count(s) > 1})
if dupes:
    errors.append(f"duplicate slugs: {dupes}")

print(f"records: {len(data)}; slugs: {', '.join(str(s) for s in slugs)}")
print(f"schema fields: {len(fields)}; per-record keys check:")
missing_all = [k for k in fields if any(k not in r for r in data)]
print("  records missing any schema field:", missing_all if missing_all else "none — all 42 keys present in all records")
print()
print("ERRORS:" if errors else "STRUCTURAL CHECK: PASS — no errors")
for e in errors:
    print("  E:", e)
for w in warns:
    print("  W:", w)
