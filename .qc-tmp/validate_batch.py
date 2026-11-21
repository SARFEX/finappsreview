import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")

BASE = r"D:\Projects\finance-apps-directory"
schema = json.load(open(BASE + r"\schema\criteria.json", encoding="utf-8"))
data = json.load(open(BASE + r"\data\apps\batch-b165.json", encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}

def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)

problems = []
for i, rec in enumerate(data):
    rid = rec.get("slug") or rec.get("name") or "#%d" % i
    # 1. required fields present
    for key, f in fields.items():
        if f.get("required"):
            v = rec.get(key)
            if v is None or v == "" or (isinstance(v, list) and len(v) == 0):
                problems.append("%s: REQUIRED field '%s' missing/empty: %r" % (rid, key, v))
    # 2. types and enums
    for key, f in fields.items():
        if key not in rec:
            problems.append("%s: field '%s' absent from record" % (rid, key))
            continue
        v = rec[key]
        if v is None:
            continue
        t = f["type"]
        if t in ("string", "text") and not isinstance(v, str):
            problems.append("%s: %s must be string, got %s" % (rid, key, type(v).__name__))
        if t == "number" and not is_num(v):
            problems.append("%s: %s must be number, got %r" % (rid, key, v))
        if t == "boolean" and not isinstance(v, bool):
            problems.append("%s: %s must be boolean, got %r" % (rid, key, v))
        if t == "string[]" and (not isinstance(v, list) or not all(isinstance(x, str) for x in v)):
            problems.append("%s: %s must be string[], got %r" % (rid, key, v))
        if "allowedValues" in f:
            vals = v if isinstance(v, list) else [v]
            for x in vals:
                if x not in f["allowedValues"]:
                    problems.append("%s: %s value %r not in allowedValues" % (rid, key, x))
    # 3. slug pattern
    slug = rec.get("slug")
    if slug is not None and not re.fullmatch(r"[a-z0-9-]+", slug):
        problems.append("%s: slug %r violates [a-z0-9-]+" % (rid, slug))
    # 4. features must exist in schema
    for x in rec.get("features") or []:
        if x not in feature_keys:
            problems.append("%s: feature %r not defined in schema" % (rid, x))
    # 5. openSource consistency
    if rec.get("openSource") is True:
        if not rec.get("license"):
            problems.append("%s: openSource=true without license" % rid)
        if not rec.get("sourceUrl"):
            problems.append("%s: openSource=true without sourceUrl" % rid)
    else:
        if rec.get("license") is not None:
            problems.append("%s: license set but openSource!=true" % rid)
        if rec.get("sourceUrl") is not None:
            problems.append("%s: sourceUrl set but openSource!=true" % rid)
    # 6. currency in priceDetails
    pd = rec.get("priceDetails")
    if pd and not re.search(r"[₽$€£¥₱₩]|USD|EUR|RUB|PHP|KRW|BRL|GBP|contact", pd):
        problems.append("%s: priceDetails lacks currency: %r" % (rid, pd))
    # 7. extra keys not in schema
    for k in rec:
        if k not in fields:
            problems.append("%s: unknown key '%s'" % (rid, k))

print("records:", len(data))
if problems:
    print("PROBLEMS (%d):" % len(problems))
    for p in problems:
        print(" -", p)
else:
    print("NO SCHEMA PROBLEMS")
