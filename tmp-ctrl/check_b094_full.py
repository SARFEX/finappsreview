"""Extra controller check for batch-b094: all schema keys present, type map, quick facts.
Usage: python -I tmp-ctrl/check_b094_full.py schema/criteria.json data/apps/batch-b094.json
"""
import json
import sys
import re

schema_path, batch_path = sys.argv[1], sys.argv[2]
with open(schema_path, encoding="utf-8") as f:
    schema = json.load(f)
with open(batch_path, encoding="utf-8") as f:
    batch = json.load(f)

schema_keys = [f["key"] for f in schema["fields"]]
issues = []
for rec in batch:
    rid = rec.get("slug", "<no-slug>")
    missing = [k for k in schema_keys if k not in rec]
    extra = [k for k in rec if k not in schema_keys]
    if missing:
        issues.append(f"{rid}: MISSING keys: {missing}")
    if extra:
        issues.append(f"{rid}: EXTRA keys: {extra}")
    # verificationNotes should be null or non-empty string
    vn = rec.get("verificationNotes")
    if vn is not None and (not isinstance(vn, str) or not vn.strip()):
        issues.append(f"{rid}: verificationNotes empty string -> use null")
    # status vs yearLatestRelease
    st, ylr = rec.get("status"), rec.get("yearLatestRelease")
    if st == "discontinued" and isinstance(ylr, (int, float)) and ylr >= 2025:
        issues.append(f"{rid}: status=discontinued but last release {ylr}")
    # marketing-ish phrases in descriptions
    for k in ("descriptionShort", "descriptionLong"):
        d = rec.get(k)
        if isinstance(d, str):
            for pat in ("лучший", "ведущий", "#1", "самый лучший", "инновационный", "world-class", "best-in-class"):
                if pat.lower() in d.lower():
                    issues.append(f"{rid}: '{k}' contains marketing superlative: {pat!r}")
    # license/sourceUrl null for closed products
    if rec.get("openSource") is False:
        if rec.get("license") not in (None,):
            issues.append(f"{rid}: openSource=false but license={rec.get('license')!r}")
        if rec.get("sourceUrl") not in (None,):
            issues.append(f"{rid}: openSource=false but sourceUrl={rec.get('sourceUrl')!r}")
    # ratings ranges
    for rk in ("appStoreRating", "googlePlayRating"):
        rv = rec.get(rk)
        if rv is not None and not (1 <= rv <= 5):
            issues.append(f"{rid}: {rk}={rv} out of 1..5")
    if rec.get("ratingsCount") is not None and rec.get("ratingsCount") < 0:
        issues.append(f"{rid}: negative ratingsCount")

print(f"records: {len(batch)}")
if issues:
    print(f"ISSUES: {len(issues)}")
    for i in issues:
        print("  -", i)
    sys.exit(1)
print("ISSUES: 0")
