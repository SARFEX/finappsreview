"""Schema conformance check for data/apps/batch-b173.json against schema/criteria.json."""
import json
import re
import sys

SCHEMA = r"D:\Projects\finance-apps-directory\schema\criteria.json"
BATCH = r"D:\Projects\finance-apps-directory\data\apps\batch-b173.json"

with open(SCHEMA, encoding="utf-8") as f:
    schema = json.load(f)
with open(BATCH, encoding="utf-8") as f:
    batch = json.load(f)

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
type_map = {
    "string": str,
    "text": str,
    "number": (int, float),
    "boolean": bool,
    "enum": str,
    "string[]": list,
}

errors = []
warns = []
required = [k for k, f in fields.items() if f.get("required")]

for idx, rec in enumerate(batch):
    rid = rec.get("name") or rec.get("slug") or f"#{idx}"
    # missing / extra fields
    missing = [k for k in fields if k not in rec]
    extra = [k for k in rec if k not in fields]
    if missing:
        errors.append(f"[{rid}] missing fields: {missing}")
    if extra:
        errors.append(f"[{rid}] unknown fields: {extra}")
    for k, f in fields.items():
        if k not in rec:
            continue
        v = rec[k]
        if v is None:
            continue
        t = f["type"]
        if t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                errors.append(f"[{rid}] {k}: expected string[], got {type(v).__name__}: {v!r}")
                continue
            if not v and k in ("platforms",):
                errors.append(f"[{rid}] {k}: empty array (required field)")
            if len(set(v)) != len(v):
                warns.append(f"[{rid}] {k}: duplicates in array: {v}")
        else:
            if t == "boolean":
                if not isinstance(v, bool):
                    errors.append(f"[{rid}] {k}: expected boolean, got {type(v).__name__}: {v!r}")
                    continue
            elif isinstance(v, bool) or not isinstance(v, type_map[t]):
                errors.append(f"[{rid}] {k}: expected {t}, got {type(v).__name__}: {v!r}")
                continue
        if "allowedValues" in f and v is not None and not isinstance(v, list):
            if v not in f["allowedValues"]:
                errors.append(f"[{rid}] {k}: value {v!r} not in allowedValues {f['allowedValues']}")
        if k == "features" and isinstance(v, list):
            bad = [x for x in v if x not in feature_keys]
            if bad:
                errors.append(f"[{rid}] features: unknown keys {bad}")
        if k == "slug" and isinstance(v, str):
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", v):
                errors.append(f"[{rid}] slug: bad format {v!r}")
        if k in ("license", "sourceUrl") and rec.get("openSource") is False and v is not None:
            errors.append(f"[{rid}] {k}: set but openSource=false")
        if k == "license" and rec.get("openSource") is True and not v:
            errors.append(f"[{rid}] license: openSource=true but license empty")
        if k == "sourceUrl" and rec.get("openSource") is True and not v:
            errors.append(f"[{rid}] sourceUrl: openSource=true but sourceUrl empty")

slugs = [r.get("slug") for r in batch]
dup = {s for s in slugs if slugs.count(s) > 1}
if dup:
    errors.append(f"duplicate slugs: {dup}")

print(f"records: {len(batch)}")
print(f"ERRORS ({len(errors)}):")
for e in errors:
    print("  -", e)
print(f"WARNINGS ({len(warns)}):")
for w in warns:
    print("  -", w)
sys.exit(0)
