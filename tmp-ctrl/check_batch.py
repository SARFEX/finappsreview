import json, re, sys

schema = json.load(open(sys.argv[1], encoding="utf-8"))
records = json.load(open(sys.argv[2], encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
enum_fields = {k: f["allowedValues"] for k, f in fields.items() if f.get("allowedValues")}

issues = []
slugs = set()
for i, r in enumerate(records):
    rid = r.get("slug", f"<index {i}>")
    for k, f in fields.items():
        if f.get("required") and (k not in r or r[k] is None or r[k] == ""):
            issues.append(f"[{rid}] required field missing/empty: {k}")
    for k, v in r.items():
        if k not in fields:
            issues.append(f"[{rid}] unknown field: {k}")
            continue
        f = fields[k]
        t = f["type"]
        if v is None:
            continue
        if t in ("string", "text") and not isinstance(v, str):
            issues.append(f"[{rid}] {k}: expected {t}, got {type(v).__name__}")
        elif t == "number" and not isinstance(v, (int, float)) or isinstance(v, bool) and t == "number":
            issues.append(f"[{rid}] {k}: expected number, got {type(v).__name__}")
        elif t == "boolean" and not isinstance(v, bool):
            issues.append(f"[{rid}] {k}: expected boolean, got {type(v).__name__}")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                issues.append(f"[{rid}] {k}: expected string[]")
    for k, allowed in enum_fields.items():
        v = r.get(k)
        if v is None:
            continue
        if fields[k]["type"] == "string[]":
            for x in v:
                if x not in allowed:
                    issues.append(f"[{rid}] {k}: element {x!r} not in allowedValues")
        elif v not in allowed:
            issues.append(f"[{rid}] {k}: value {v!r} not in allowedValues")
    plats = r.get("platforms")
    if plats == []:
        issues.append(f"[{rid}] platforms is empty array")
    slug = r.get("slug")
    if slug is not None and not re.fullmatch(r"[a-z0-9-]+", slug):
        issues.append(f"[{rid}] slug malformed: {slug!r}")
    if slug in slugs:
        issues.append(f"[{rid}] duplicate slug")
    slugs.add(slug)
    for x in (r.get("features") or []):
        if x not in feature_keys:
            issues.append(f"[{rid}] features: unknown key {x!r}")
    if r.get("openSource") is True:
        if not r.get("license"):
            issues.append(f"[{rid}] openSource=true without license")
        if not r.get("sourceUrl"):
            issues.append(f"[{rid}] openSource=true without sourceUrl")
    for k in ("appStoreRating", "googlePlayRating"):
        v = r.get(k)
        if isinstance(v, (int, float)) and not (1 <= v <= 5):
            issues.append(f"[{rid}] {k} out of 1..5: {v}")
    for k in ("yearCreated", "yearLatestRelease"):
        v = r.get(k)
        if isinstance(v, (int, float)) and not (1980 <= v <= 2026):
            issues.append(f"[{rid}] {k} implausible: {v}")
    pd = r.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d", pd) and not re.search(
        "[\x24\xA3\u20AC\u20BD\u20B9]|S\\$|US\\$|RM\\b|USD|EUR|GBP|INR|SGD|MYR|RUB|руб|рупи|рупий", pd
    ):
        issues.append(f"[{rid}] priceDetails has digits but no currency marker")

print(f"records checked: {len(records)}")
if issues:
    print(f"ISSUES ({len(issues)}):")
    for x in issues:
        print(" -", x)
else:
    print("NO SCHEMA/CONSISTENCY ISSUES FOUND")
