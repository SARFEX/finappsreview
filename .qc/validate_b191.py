"""Schema validator for batch-b191.json against schema/criteria.json."""
import json
import re
import sys

schema_path, data_path = sys.argv[1], sys.argv[2]
with open(schema_path, encoding="utf-8") as f:
    schema = json.load(f)
with open(data_path, encoding="utf-8") as f:
    records = json.load(f)

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {x["key"] for x in schema["features"]}
errors = []
slugs = set()

for i, rec in enumerate(records):
    rid = rec.get("name") or f"record#{i}"
    # missing schema fields
    for key in fields:
        if key not in rec:
            errors.append(f"{rid}: missing field '{key}'")
    # unknown extra fields
    for key in rec:
        if key not in fields:
            errors.append(f"{rid}: unknown field '{key}'")
    for key, spec in fields.items():
        if key not in rec:
            continue
        val = rec[key]
        t = spec["type"]
        required = spec.get("required", False)
        if val is None:
            if required:
                errors.append(f"{rid}: required field '{key}' is null")
            continue
        if t == "string" or t == "text":
            if not isinstance(val, str) or not val.strip():
                errors.append(f"{rid}: '{key}' must be non-empty string, got {val!r}")
        elif t == "number":
            if not isinstance(val, (int, float)) or isinstance(val, bool):
                errors.append(f"{rid}: '{key}' must be number, got {val!r}")
        elif t == "boolean":
            if not isinstance(val, bool):
                errors.append(f"{rid}: '{key}' must be boolean, got {val!r}")
        elif t == "enum":
            av = spec.get("allowedValues")
            if av and val not in av:
                errors.append(f"{rid}: '{key}'={val!r} not in allowedValues")
        elif t == "string[]":
            if not isinstance(val, list) or not all(isinstance(x, str) and x.strip() for x in val):
                errors.append(f"{rid}: '{key}' must be string[] of non-empty strings, got {val!r}")
            elif not val and required:
                errors.append(f"{rid}: required array '{key}' is empty")
            else:
                av = spec.get("allowedValues")
                if av:
                    bad = [x for x in val if x not in av]
                    if bad:
                        errors.append(f"{rid}: '{key}' has values outside allowedValues: {bad}")
    # slug format + uniqueness
    slug = rec.get("slug")
    if isinstance(slug, str):
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
            errors.append(f"{rid}: slug '{slug}' violates format")
        if slug in slugs:
            errors.append(f"{rid}: duplicate slug '{slug}'")
        slugs.add(slug)
    # cross-field contradictions
    if rec.get("openSource") is True and not rec.get("license") and not rec.get("sourceUrl"):
        errors.append(f"{rid}: openSource=true without license/sourceUrl")
    if rec.get("openSource") is not True and (rec.get("license") or rec.get("sourceUrl")):
        errors.append(f"{rid}: license/sourceUrl set but openSource is not true")
    plat = rec.get("platforms")
    if plat is not None and isinstance(plat, list) and len(plat) == 0:
        errors.append(f"{rid}: platforms is empty")

print(f"records: {len(records)}")
if errors:
    print(f"ERRORS ({len(errors)}):")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("OK: all schema checks passed")
