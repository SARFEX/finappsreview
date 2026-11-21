"""Schema validator for batch-b020.json against schema/criteria.json."""
import json
import re
import sys

schema_path, batch_path = sys.argv[1], sys.argv[2]

with open(schema_path, encoding="utf-8") as f:
    schema = json.load(f)
with open(batch_path, encoding="utf-8") as f:
    batch = json.load(f)

fields = {fd["key"]: fd for fd in schema["fields"]}
feature_keys = {fd["key"] for fd in schema["features"]}
issues = []

if not isinstance(batch, list):
    sys.exit("batch is not a list")

slugs = {}
for i, rec in enumerate(batch):
    rid = rec.get("slug", f"#{i}")
    if isinstance(rid, str) and rid:
        slugs.setdefault(rid, []).append(i)
    tag = f"[{i} {rid}]"

    # 1. missing / extra fields
    for key, fd in fields.items():
        if key not in rec:
            issues.append(f"{tag} MISSING field '{key}' (required={fd['required']})")
    for key in rec:
        if key not in fields:
            issues.append(f"{tag} UNKNOWN field '{key}'")

    for key, fd in fields.items():
        if key not in rec:
            continue
        v = rec[key]
        t = fd["type"]
        if v is None:
            if fd["required"]:
                issues.append(f"{tag} {key}: required field is null")
            continue
        if t in ("string", "text"):
            if not isinstance(v, str):
                issues.append(f"{tag} {key}: expected string, got {type(v).__name__}")
        elif t == "number":
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                issues.append(f"{tag} {key}: expected number, got {type(v).__name__}")
        elif t == "boolean":
            if not isinstance(v, bool):
                issues.append(f"{tag} {key}: expected boolean, got {type(v).__name__}")
        elif t == "enum":
            if not isinstance(v, str) or v not in fd.get("allowedValues", []):
                issues.append(f"{tag} {key}: value {v!r} not in allowedValues")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                issues.append(f"{tag} {key}: expected string[]")
            elif "allowedValues" in fd:
                for x in v:
                    if x not in fd["allowedValues"]:
                        issues.append(f"{tag} {key}: item {x!r} not in allowedValues")

    # 2. cross-field rules
    if rec.get("openSource") is True:
        if not rec.get("license"):
            issues.append(f"{tag} openSource=true without license")
        if not rec.get("sourceUrl"):
            issues.append(f"{tag} openSource=true without sourceUrl")
    elif rec.get("openSource") is False:
        if rec.get("license") not in (None, ""):
            issues.append(f"{tag} openSource=false but license set: {rec.get('license')!r}")
        if rec.get("sourceUrl") not in (None, ""):
            issues.append(f"{tag} openSource=false but sourceUrl set")
    pl = rec.get("platforms")
    if pl is not None and len(pl) == 0:
        issues.append(f"{tag} platforms is empty")
    feats = rec.get("features")
    if isinstance(feats, list):
        for x in feats:
            if x not in feature_keys:
                issues.append(f"{tag} features: '{x}' not in schema features list")
    # slug format
    slugv = rec.get("slug")
    if isinstance(slugv, str) and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slugv):
        issues.append(f"{tag} slug '{slugv}' does not match ^[a-z0-9-]+$ pattern")
    # website basic url
    w = rec.get("website")
    if isinstance(w, str) and not re.match(r"^https?://", w):
        issues.append(f"{tag} website '{w}' is not an http(s) URL")

for slug, idxs in slugs.items():
    if len(idxs) > 1:
        issues.append(f"DUPLICATE slug '{slug}' at indexes {idxs}")

# 3. price currency heuristic: flag priceDetails mentioning a bare number that
# looks like a price without currency (rough heuristic, manual review needed)
for i, rec in enumerate(batch):
    pd_ = rec.get("priceDetails")
    if isinstance(pd_, str) and pd_.strip():
        has_cur = re.search(r"(₽|\$|€|£|HKD|USD|EUR|RUB|SGD|PHP|MYR|S\$|₱|RM|CNY|JPY|GBP|free|Free|бесплатн|contact sales|Contact)", pd_)
        if not has_cur:
            issues.append(f"[{i} {rec.get('slug')}] priceDetails has no currency marker: {pd_[:80]!r}")

print(f"records: {len(batch)}")
if issues:
    print(f"ISSUES ({len(issues)}):")
    for it in issues:
        print(" -", it)
else:
    print("NO SCHEMA ISSUES")
