"""QC validator for batch-b134.json against schema/criteria.json.

Usage: python -I validate_b134.py <schema.json> <batch.json> [other-batches-dir]
"""
import json
import re
import sys
import os
import glob

schema_path, batch_path = sys.argv[1], sys.argv[2]
others_dir = sys.argv[3] if len(sys.argv) > 3 else None

with open(schema_path, encoding="utf-8") as fh:
    schema = json.load(fh)
with open(batch_path, encoding="utf-8") as fh:
    batch = json.load(fh)

fields = {f["key"]: f for f in schema["fields"]}
feat_keys = {f["key"] for f in schema.get("features", [])}

# slug uniqueness across the whole catalog
slugs_seen = {}
if others_dir:
    for p in sorted(glob.glob(os.path.join(others_dir, "batch-b*.json"))):
        if os.path.abspath(p) == os.path.abspath(batch_path):
            continue
        try:
            with open(p, encoding="utf-8") as fh:
                other = json.load(fh)
            for rec in other:
                if isinstance(rec, dict) and isinstance(rec.get("slug"), str):
                    slugs_seen.setdefault(rec["slug"], []).append(os.path.basename(p))
        except Exception as e:  # noqa: BLE001
            print(f"WARN: cannot read {p}: {e}")

issues = []
for i, rec in enumerate(batch):
    rid = rec.get("slug") or rec.get("name") or f"#{i}"
    if not isinstance(rec, dict):
        issues.append(f"{rid}: record is not an object")
        continue
    # missing / extra keys
    for k in fields:
        if k not in rec:
            issues.append(f"{rid}: MISSING field '{k}' (required={fields[k].get('required')})")
    for k in rec:
        if k not in fields:
            issues.append(f"{rid}: EXTRA field '{k}' not in schema")
    # types and allowedValues
    for k, f in fields.items():
        if k not in rec:
            continue
        v = rec[k]
        if v is None:
            if f.get("required"):
                issues.append(f"{rid}: required field '{k}' is null")
            continue
        t = f["type"]
        if t in ("string", "text"):
            if not isinstance(v, str) or not v.strip():
                issues.append(f"{rid}: '{k}' must be non-empty string, got {v!r}")
        elif t == "number":
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                issues.append(f"{rid}: '{k}' must be number, got {v!r}")
        elif t == "boolean":
            if not isinstance(v, bool):
                issues.append(f"{rid}: '{k}' must be boolean, got {v!r}")
        elif t == "enum":
            av = f.get("allowedValues")
            if av and v not in av:
                issues.append(f"{rid}: '{k}'={v!r} NOT in allowedValues {av}")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                issues.append(f"{rid}: '{k}' must be string[], got {v!r}")
            elif f.get("allowedValues"):
                for x in v:
                    if x not in f["allowedValues"]:
                        issues.append(f"{rid}: '{k}' value {x!r} not in allowedValues")
    # features against schema feature list
    fv = rec.get("features")
    if isinstance(fv, list):
        for x in fv:
            if x not in feat_keys:
                issues.append(f"{rid}: feature {x!r} NOT in schema features")
    # openSource consistency
    os_flag = rec.get("openSource")
    if os_flag is True:
        if not rec.get("license"):
            issues.append(f"{rid}: openSource=true without license")
        if not rec.get("sourceUrl"):
            issues.append(f"{rid}: openSource=true without sourceUrl")
    elif os_flag is False:
        if rec.get("license") is not None:
            issues.append(f"{rid}: license set but openSource=false")
        if rec.get("sourceUrl") is not None:
            issues.append(f"{rid}: sourceUrl set but openSource=false")
    # platforms
    p = rec.get("platforms")
    if p is not None and isinstance(p, list) and len(p) == 0:
        issues.append(f"{rid}: EMPTY platforms")
    # slug format
    s = rec.get("slug")
    if isinstance(s, str) and not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", s):
        issues.append(f"{rid}: slug '{s}' fails ^[a-z0-9-]+$ pattern")
    if isinstance(s, str) and s in slugs_seen:
        issues.append(f"{rid}: slug duplicate with {slugs_seen[s]}")
    slugs_seen.setdefault(s, []).append("b134")
    # website URL
    w = rec.get("website")
    if isinstance(w, str) and not re.match(r"^https?://[^\s]+$", w):
        issues.append(f"{rid}: website '{w}' is not a valid URL")
    # ratings ranges
    for rk in ("appStoreRating", "googlePlayRating"):
        rv = rec.get(rk)
        if rv is not None and (isinstance(rv, bool) or not isinstance(rv, (int, float)) or not (1 <= rv <= 5)):
            issues.append(f"{rid}: '{rk}' out of 1..5 range: {rv!r}")
    # currency heuristic in priceDetails: digits but no currency marker
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d", pd):
        cur = re.search(
            r"(\$|₽|€|£|₪|₦|₹|RUB|USD|EUR|GBP|ILS|AED|SAR|OMR|ETB|birr|br\b|ZWL|ZiG|IQD|GHS|TND|DZD|Dhs|dirham|shilling|CBE|KES|NGN|ZAR|MAD|CHF|CNY|JPY|CAD|AUD|INR|PKR|TRY|UAH|KZT|UAH)",
            pd,
            re.I,
        )
        pct_only = re.search(r"%", pd)
        if not cur and not pct_only:
            issues.append(f"{rid}: priceDetails has numbers but no currency marker: {pd!r}")
    # audience values (recommended set, informational)
    aud = rec.get("audience")
    recommended = {"физлица", "фрилансеры", "малый бизнес", "средний бизнес", "крупный бизнес",
                   "инвесторы", "бухгалтеры", "студенты", "пары и семьи"}
    if isinstance(aud, list):
        for x in aud:
            if x not in recommended:
                issues.append(f"INFO {rid}: audience value '{x}' outside recommended set")

print(f"Checked {len(batch)} records in {os.path.basename(batch_path)}")
print(f"{'=' * 60}")
if issues:
    for x in issues:
        print(x)
else:
    print("No schema-level issues found.")
