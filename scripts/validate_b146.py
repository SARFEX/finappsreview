# Validator for batch-b146 against schema/criteria.json
import json, re, glob, os, sys

BASE = r"D:\Projects\finance-apps-directory"
schema_path = os.path.join(BASE, "schema", "criteria.json")
batch_path = os.path.join(BASE, "data", "apps", "batch-b146.json")

with open(schema_path, encoding="utf-8") as f:
    schema = json.load(f)
with open(batch_path, encoding="utf-8") as f:
    batch = json.load(f)

fields = {fd["key"]: fd for fd in schema["fields"]}
feature_keys = {ft["key"] for ft in schema["features"]}

problems = []
warn = []

def add(msg):
    problems.append(msg)

for i, rec in enumerate(batch):
    rid = rec.get("name") or f"#{i}"
    # required fields present and not None
    for key, fd in fields.items():
        if fd.get("required") and (key not in rec or rec[key] is None):
            add(f"{rid}: missing required field '{key}'")
    # unknown extra fields
    for key in rec:
        if key not in fields:
            add(f"{rid}: extra field not in schema '{key}'")
    # types / allowedValues
    for key, fd in fields.items():
        if key not in rec or rec[key] is None:
            continue
        v = rec[key]
        t = fd["type"]
        if t in ("string", "text"):
            if not isinstance(v, str):
                add(f"{rid}: {key} not string: {v!r}")
            elif key in ("descriptionShort", "descriptionLong") and not v.strip():
                add(f"{rid}: {key} empty text")
        elif t == "enum":
            if not isinstance(v, str) or v not in fd["allowedValues"]:
                add(f"{rid}: {key} not in allowedValues: {v!r}")
        elif t == "boolean":
            if not isinstance(v, bool):
                add(f"{rid}: {key} not boolean: {v!r}")
        elif t == "number":
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                add(f"{rid}: {key} not number: {v!r}")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                add(f"{rid}: {key} not string[]: {v!r}")
            else:
                if fd.get("allowedValues"):
                    bad = [x for x in v if x not in fd["allowedValues"]]
                    if bad:
                        add(f"{rid}: {key} values not in allowedValues: {bad}")
        # range checks
        if key in ("appStoreRating", "googlePlayRating") and isinstance(v, (int, float)) and not isinstance(v, bool):
            if not (1 <= v <= 5):
                add(f"{rid}: {key}={v} outside 1..5")
        if key in ("yearCreated", "yearLatestRelease") and isinstance(v, (int, float)) and not isinstance(v, bool):
            if not (1980 <= v <= 2026):
                add(f"{rid}: {key}={v} year out of plausible range")
        if key == "ratingsCount" and isinstance(v, (int, float)) and not isinstance(v, bool) and v < 0:
            add(f"{rid}: ratingsCount negative")
    # features subset of schema feature keys
    if isinstance(rec.get("features"), list):
        bad = [x for x in rec["features"] if x not in feature_keys]
        if bad:
            add(f"{rid}: features not in schema feature list: {bad}")
    # cross-field contradictions
    if rec.get("openSource") is True and (not rec.get("license") or not rec.get("sourceUrl")):
        add(f"{rid}: openSource=true without license or sourceUrl")
    if rec.get("openSource") is False and (rec.get("license") is not None or rec.get("sourceUrl") is not None):
        add(f"{rid}: openSource=false but license/sourceUrl not null")
    if isinstance(rec.get("platforms"), list) and len(rec["platforms"]) == 0:
        add(f"{rid}: empty platforms")
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and pd.strip():
        if not re.search(r"[₽$€₸£]|руб|USD|EUR|RUB|KZT|тенге", pd):
            add(f"{rid}: priceDetails without currency: {pd!r}")
    slug = rec.get("slug", "")
    if isinstance(slug, str) and slug and not re.fullmatch(r"[a-z0-9-]+", slug):
        add(f"{rid}: bad slug format: {slug!r}")
    # status=active sanity: yearLatestRelease older than ~2 years vs 2026
    if rec.get("status") == "active" and isinstance(rec.get("yearLatestRelease"), (int, float)):
        if 2026 - rec["yearLatestRelease"] >= 3:
            add(f"{rid}: status=active but yearLatestRelease={rec['yearLatestRelease']} (>=3y old)")

# slug uniqueness across whole catalog
slugs = {}
for p in glob.glob(os.path.join(BASE, "data", "apps", "batch-*.json")):
    if p.endswith(".bak"):
        continue
    try:
        with open(p, encoding="utf-8") as f:
            arr = json.load(f)
    except Exception:
        continue
    if not isinstance(arr, list):
        continue
    for rec in arr:
        if not isinstance(rec, dict):
            continue
        s = rec.get("slug")
        if not s:
            continue
        slugs.setdefault(s, []).append(os.path.basename(p).replace("batch-", "").replace(".json", ""))
for s, bs in sorted(slugs.items()):
    if "b146" in bs and len(bs) > 1:
        add(f"slug '{s}' duplicated across catalog: {','.join(bs)}")

# slugs duplicated inside this batch
from collections import Counter
c = Counter(r.get("slug") for r in batch)
for s, n in c.items():
    if n > 1:
        add(f"slug '{s}' duplicated within batch ({n}x)")

print(f"records in batch: {len(batch)}")
print(f"hard problems: {len(problems)}")
for p in problems:
    print("  PROBLEM -", p)
