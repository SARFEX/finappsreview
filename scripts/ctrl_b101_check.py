import json
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\Projects\finance-apps-directory")
schema = json.loads((ROOT / "schema" / "criteria.json").read_text(encoding="utf-8"))
batch_path = ROOT / "data" / "apps" / "batch-b101.json"
batch = json.loads(batch_path.read_text(encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
problems = []

def t_of(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, (int, float)):
        return "number"
    if isinstance(v, str):
        return "string"
    if isinstance(v, list):
        return "array"
    if isinstance(v, dict):
        return "object"
    return type(v).__name__

for i, rec in enumerate(batch, 1):
    rid = rec.get("slug") or rec.get("name") or f"#{i}"
    # missing / extra fields
    for key in fields:
        if key not in rec:
            problems.append(f"[{rid}] missing required-by-schema field: {key}")
    for key in rec:
        if key not in fields:
            problems.append(f"[{rid}] extra field not in schema: {key}")
    for key, spec in fields.items():
        if key not in rec:
            continue
        v = rec[key]
        typ = spec["type"]
        req = spec.get("required", False)
        if req and v is None:
            problems.append(f"[{rid}] required field {key} is null")
        if v is None:
            continue
        if typ in ("string", "text") and not isinstance(v, str):
            problems.append(f"[{rid}] {key}: expected string, got {t_of(v)} ({v!r})")
        if typ == "number" and (not isinstance(v, (int, float)) or isinstance(v, bool)):
            problems.append(f"[{rid}] {key}: expected number, got {t_of(v)} ({v!r})")
        if typ == "boolean" and not isinstance(v, bool):
            problems.append(f"[{rid}] {key}: expected boolean, got {t_of(v)} ({v!r})")
        if typ == "enum":
            av = spec.get("allowedValues", [])
            if v not in av:
                problems.append(f"[{rid}] {key}: enum value {v!r} not in allowedValues")
        if typ == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                problems.append(f"[{rid}] {key}: expected string[], got {v!r}")
            else:
                av = spec.get("allowedValues")
                if av:
                    for x in v:
                        if x not in av:
                            problems.append(f"[{rid}] {key}: item {x!r} not in allowedValues {av}")
    # features must be known feature keys
    for x in rec.get("features") or []:
        if x not in feature_keys:
            problems.append(f"[{rid}] features: unknown feature key {x!r}")
    # slug format
    slug = rec.get("slug") or ""
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        problems.append(f"[{rid}] slug invalid: {slug!r}")
    # cross-field contradictions from the ask
    if rec.get("openSource") is True and not rec.get("license") and not rec.get("sourceUrl"):
        problems.append(f"[{rid}] openSource=true but license and sourceUrl empty")
    if isinstance(rec.get("platforms"), list) and len(rec["platforms"]) == 0:
        problems.append(f"[{rid}] platforms is empty")
    if rec.get("status") == "active" and isinstance(rec.get("yearLatestRelease"), int) and rec["yearLatestRelease"] <= 2023:
        problems.append(f"[{rid}] status=active but yearLatestRelease={rec['yearLatestRelease']}")
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and pd.strip() and rec.get("pricingModel") != "unknown":
        if not re.search(r"[$€£₽]\s?|\b(USD|EUR|GBP|руб)\b|\b(?:\d+(?:[.,]\d+)?)\s?(?:\$|₽|€|£)\b|\bfree\b|\bбесплат", pd, re.I):
            problems.append(f"[{rid}] priceDetails may lack currency: {pd!r}")
    for k in ("license", "sourceUrl"):
        if rec.get("openSource") is False and rec.get(k) is not None:
            problems.append(f"[{rid}] {k} should be null for closed product")
    # ratings sanity
    for rk, lo, hi in (("appStoreRating", 1, 5), ("googlePlayRating", 1, 5)):
        rv = rec.get(rk)
        if rv is not None and not (lo <= rv <= hi):
            problems.append(f"[{rid}] {rk}={rv} out of range")
    # yearCreated / yearLatestRelease plausible
    for yk in ("yearCreated", "yearLatestRelease"):
        yv = rec.get(yk)
        if yv is not None and not (1990 <= yv <= 2026):
            problems.append(f"[{rid}] {yk}={yv} implausible")

# slug uniqueness within batch and across catalog
seen = {}
for i, rec in enumerate(batch):
    seen.setdefault(rec.get("slug"), []).append(f"b101#{i+1}")
for other in sorted((ROOT / "data" / "apps").glob("batch-b*.json")):
    if other.name == "batch-b101.json":
        continue
    try:
        data = json.loads(other.read_text(encoding="utf-8"))
    except Exception as e:
        continue
    if not isinstance(data, list):
        continue
    for j, r in enumerate(data):
        if isinstance(r, dict) and r.get("slug") in seen:
            seen[r["slug"]].append(f"{other.stem}#{j+1}")
for slug, where in seen.items():
    if len(where) > 1:
        problems.append(f"slug {slug!r} duplicated: {where}")

print(f"records: {len(batch)}")
if problems:
    print("PROBLEMS:")
    for p in problems:
        print(" -", p)
else:
    print("no structural problems found")
