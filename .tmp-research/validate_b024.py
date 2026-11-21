import json, io, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

schema = json.load(open("D:/Projects/finance-apps-directory/schema/criteria.json", encoding="utf-8"))
batch = json.load(open("D:/Projects/finance-apps-directory/data/plan/batch-b024.json", encoding="utf-8"))
apps = json.load(open("D:/Projects/finance-apps-directory/data/apps/batch-b024.json", encoding="utf-8"))

errors = []
schema_fields = [f["key"] for f in schema["fields"]]
feature_keys = {f["key"] for f in schema["features"]}
enums = {f["key"]: set(f["allowedValues"]) for f in schema["fields"] if "allowedValues" in f}

# 1. slugs match plan exactly, in order
plan_slugs = [b["slug"] for b in batch]
out_slugs = [a["slug"] for a in apps]
if out_slugs != plan_slugs:
    errors.append(f"SLUG MISMATCH: plan={plan_slugs} out={out_slugs}")

# 2. every app has all schema fields; no unknown fields
for a in apps:
    missing = [k for k in schema_fields if k not in a]
    extra = [k for k in a if k not in schema_fields]
    if missing:
        errors.append(f"{a['slug']}: missing {missing}")
    if extra:
        errors.append(f"{a['slug']}: extra {extra}")
    # verificationNotes must be null
    if a.get("verificationNotes") is not None:
        errors.append(f"{a['slug']}: verificationNotes not null")
    # enums
    for k, allowed in enums.items():
        v = a.get(k)
        if isinstance(v, list):
            continue
        if v is not None and v not in allowed:
            errors.append(f"{a['slug']}: {k}={v!r} not in allowed")
    # features keys valid
    for fkey in a.get("features") or []:
        if fkey not in feature_keys:
            errors.append(f"{a['slug']}: feature {fkey} not in schema features")
    # required fields non-empty
    for f in schema["fields"]:
        if f.get("required"):
            v = a.get(f["key"])
            if v is None or v == "":
                errors.append(f"{a['slug']}: required field {f['key']} empty")
    # types
    for k, t in [("openSource", bool), ("appStoreRating", (int, float)), ("googlePlayRating", (int, float)),
                 ("ratingsCount", int), ("yearCreated", int), ("yearLatestRelease", int)]:
        v = a.get(k)
        if v is not None and not isinstance(v, t):
            errors.append(f"{a['slug']}: {k} type {type(v).__name__} != {t}")
    for k in ["audience", "platforms", "features", "languages", "regions", "integrations", "certifications", "supportChannels", "importFormats"]:
        v = a.get(k)
        if v is not None and not isinstance(v, list):
            errors.append(f"{a['slug']}: {k} not list")
    # rating ranges
    for k in ["appStoreRating", "googlePlayRating"]:
        v = a.get(k)
        if v is not None and not (1 <= v <= 5):
            errors.append(f"{a['slug']}: {k} out of 1-5 range: {v}")
    # description lengths
    ds = a.get("descriptionShort") or ""
    if len(ds) < 100:
        errors.append(f"{a['slug']}: descriptionShort too short ({len(ds)} chars)")
    dl = a.get("descriptionLong") or ""
    if len(dl) < 400:
        errors.append(f"{a['slug']}: descriptionLong too short ({len(dl)} chars)")

# 3. platforms values valid
plat_allowed = {"windows", "macos", "linux", "web", "android", "ios", "ipados"}
for a in apps:
    for p in a.get("platforms") or []:
        if p not in plat_allowed:
            errors.append(f"{a['slug']}: platform {p} not allowed")

print("apps:", len(apps))
if errors:
    print("ERRORS:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("VALIDATION OK")
