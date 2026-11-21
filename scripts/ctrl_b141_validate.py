# -*- coding: utf-8 -*-
# Controller validation for batch-b141 against schema/criteria.json
# Run: python -I scripts/ctrl_b141_validate.py
import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = "D:/Projects/finance-apps-directory"
schema = json.load(open(BASE + "/schema/criteria.json", encoding="utf-8"))
batch = json.load(open(BASE + "/data/apps/batch-b141.json", encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}

problems = []
def P(rec_key, msg):
    problems.append(f"[{rec_key}] {msg}")

# ---- per-record schema validation ----
for rec in batch:
    key = rec.get("slug") or rec.get("name") or "?"
    # missing required / unexpected field types
    for fk, spec in fields.items():
        v = rec.get(fk)
        if spec.get("required") and (v is None or v == "" or (spec["type"]=="string[]" and v == [])):
            P(key, f"required field '{fk}' missing/empty")
            continue
        if v is None:
            continue
        t = spec["type"]
        if t in ("string","text") and not isinstance(v, str):
            P(key, f"'{fk}' must be string, got {type(v).__name__}")
        if t == "number" and not isinstance(v, (int,float)):
            P(key, f"'{fk}' must be number, got {type(v).__name__}")
        if t == "boolean" and not isinstance(v, bool):
            P(key, f"'{fk}' must be boolean, got {type(v).__name__}")
        if t == "enum":
            if isinstance(v, str) and "allowedValues" in spec and v not in spec["allowedValues"]:
                P(key, f"'{fk}' value '{v}' not in allowedValues")
        if t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                P(key, f"'{fk}' must be string[]")
                continue
            if "allowedValues" in spec:
                bad = [x for x in v if x not in spec["allowedValues"]]
                if bad:
                    P(key, f"'{fk}' invalid values {bad}")
            if v and len(set(v)) != len(v):
                P(key, f"'{fk}' duplicate values")
    # unknown keys
    extra = set(rec.keys()) - set(fields.keys())
    if extra:
        P(key, f"unexpected fields {sorted(extra)}")
    # slug format
    if "slug" in rec and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", rec["slug"]):
        P(key, f"slug '{rec['slug']}' violates a-z0-9 hyphen format")
    # contradictions
    if rec.get("openSource") is True and (not rec.get("license") or not rec.get("sourceUrl")):
        P(key, "openSource=true but license/sourceUrl missing")
    if rec.get("openSource") is False and (rec.get("license") or rec.get("sourceUrl")):
        P(key, "openSource=false but license/sourceUrl set (should be null)")
    if rec.get("platforms") == []:
        P(key, "platforms empty")
    if rec.get("status") == "active" and rec.get("yearLatestRelease") is not None and rec["yearLatestRelease"] <= 2023:
        P(key, f"status=active but yearLatestRelease={rec['yearLatestRelease']}")
    # rating ranges
    for rk in ("appStoreRating", "googlePlayRating"):
        v = rec.get(rk)
        if isinstance(v, (int, float)) and not (1 <= v <= 5):
            P(key, f"{rk}={v} outside 1..5")
    # price without currency heuristic
    pd = rec.get("priceDetails") or ""
    if pd and re.search(r"\d", pd):
        has_currency = bool(re.search(r"[$€£₽₦₹KES|R\$|BHD|AED|USD|EUR|GBP|ZAR|NGN|KSh|KES|KZT|₸|₴|тенге]", pd))
        if not has_currency:
            P(key, f"priceDetails may lack currency: '{pd[:80]}'")
    # features subset
    for f_ in (rec.get("features") or []):
        if f_ not in feature_keys:
            P(key, f"feature '{f_}' not in schema feature list")

# ---- cross-catalog slug/website collisions ----
import glob, os
all_slugs = {}
for path in sorted(glob.glob(BASE + "/data/apps/batch-*.json")):
    if os.path.getsize(path) < 10:  # empty placeholder batches
        continue
    try:
        data = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        print(f"WARN: cannot parse {path}: {e}")
        continue
    if not isinstance(data, list):
        continue
    for r in data:
        if isinstance(r, dict) and r.get("slug"):
            all_slugs.setdefault(r["slug"], []).append(os.path.basename(path))

for rec in batch:
    s = rec.get("slug")
    if s and len(all_slugs.get(s, [])) > 1:
        P(s, f"slug not unique in catalog: also in {all_slugs[s]}")

print(f"records: {len(batch)}")
if problems:
    print(f"PROBLEMS ({len(problems)}):")
    for p in problems:
        print(" -", p)
else:
    print("OK: no schema/consistency problems found")
