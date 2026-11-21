# Validator for batch-b058.json against schema/criteria.json
# Run: python -I scripts/validate_b058.py
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
schema = json.loads((ROOT / "schema" / "criteria.json").read_text(encoding="utf-8"))
batch_path = ROOT / "data" / "apps" / "batch-b058.json"
records = json.loads(batch_path.read_text(encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}

problems = []
slugs = {}

def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)

for i, rec in enumerate(records, 1):
    rid = rec.get("slug", f"#{i}")
    # 1. all schema fields present
    missing = [k for k in fields if k not in rec]
    extra = [k for k in rec if k not in fields]
    if missing:
        problems.append(f"{rid}: missing fields: {missing}")
    if extra:
        problems.append(f"{rid}: extra fields: {extra}")
    for k in missing:
        continue
    # 2. types
    for k, f in fields.items():
        if k not in rec:
            continue
        v = rec[k]
        t = f["type"]
        if v is None:
            if f.get("required"):
                problems.append(f"{rid}.{k}: required field is null")
            continue
        if t in ("string", "text") and not isinstance(v, str):
            problems.append(f"{rid}.{k}: expected string/text, got {type(v).__name__}: {v!r}")
        if t == "boolean" and not isinstance(v, bool):
            problems.append(f"{rid}.{k}: expected boolean, got {type(v).__name__}")
        if t == "number" and not is_num(v):
            problems.append(f"{rid}.{k}: expected number, got {type(v).__name__}: {v!r}")
        if t == "enum" and v not in f["allowedValues"]:
            problems.append(f"{rid}.{k}: value {v!r} not in allowedValues")
        if t == "string[]":
            if not isinstance(v, list):
                problems.append(f"{rid}.{k}: expected string[], got {type(v).__name__}")
            else:
                for s in v:
                    if not isinstance(s, str):
                        problems.append(f"{rid}.{k}: non-string item {s!r}")
                if "allowedValues" in f:
                    bad = [s for s in v if s not in f["allowedValues"]]
                    if bad:
                        problems.append(f"{rid}.{k}: items not in allowedValues: {bad}")
    # 3. features subset of schema features
    for fkey in rec.get("features") or []:
        if fkey not in feature_keys:
            problems.append(f"{rid}.features: unknown feature key {fkey!r}")
    # 4. slug format + uniqueness
    slug = rec.get("slug")
    if isinstance(slug, str) and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        problems.append(f"{rid}.slug: bad format {slug!r}")
    slugs.setdefault(slug, []).append(rid)
    # 5. contradictions from the ask
    if rec.get("openSource") is True and not rec.get("license"):
        problems.append(f"{rid}: openSource=true without license")
    if rec.get("openSource") is True and not rec.get("sourceUrl"):
        problems.append(f"{rid}: openSource=true without sourceUrl")
    plats = rec.get("platforms")
    if plats == [] or plats is None:
        problems.append(f"{rid}: platforms empty")
    if rec.get("status") == "active" and isinstance(rec.get("yearLatestRelease"), int) and rec["yearLatestRelease"] <= 2024:
        problems.append(f"{rid}: status=active but yearLatestRelease={rec['yearLatestRelease']} (check discontinued)")
    # 6. license/sourceUrl filled for closed products
    if rec.get("openSource") is False:
        if rec.get("license") is not None:
            problems.append(f"{rid}: license set but openSource=false")
        if rec.get("sourceUrl") is not None:
            problems.append(f"{rid}: sourceUrl set but openSource=false")
    # 7. priceDetails without any currency sign while pricing model implies money
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and pd and rec.get("pricingModel") not in ("free", "unknown", None):
        if not re.search(r"[$€£¥₽]|USD|EUR|GBP|руб|долл|₩|₹", pd):
            problems.append(f"{rid}.priceDetails: no currency marker: {pd!r}")

for slug, rids in slugs.items():
    if len(rids) > 1:
        problems.append(f"duplicate slug {slug!r}: {rids}")

print(f"records: {len(records)}")
if problems:
    print("PROBLEMS:")
    for p in problems:
        print(" -", p)
else:
    print("no schema-level problems found")
sys.exit(0)
