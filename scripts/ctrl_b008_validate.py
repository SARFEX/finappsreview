# Controller validation script for batch-b008.json against schema/criteria.json
import json, sys, re

schema_path = sys.argv[1]
batch_path = sys.argv[2]

with open(schema_path, encoding="utf-8") as f:
    schema = json.load(f)
with open(batch_path, encoding="utf-8") as f:
    batch = json.load(f)

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {x["key"] for x in schema["features"]}
platform_vals = set(fields["platforms"]["allowedValues"])
support_vals = set(fields["supportChannels"]["allowedValues"])
enums = {k: set(v["allowedValues"]) for k, v in fields.items() if v["type"] == "enum"}

errors = []
warnings = []

def check_record(rec, i):
    rid = rec.get("name") or f"#{i}"
    # 1. missing fields
    for key, spec in fields.items():
        if key not in rec:
            if spec.get("required"):
                errors.append(f"[{rid}] MISSING required field '{key}'")
            else:
                warnings.append(f"[{rid}] missing optional field '{key}'")
    # 2. extra fields
    for key in rec:
        if key not in fields:
            errors.append(f"[{rid}] EXTRA field '{key}' not in schema")
    # 3. types + allowedValues
    for key, spec in fields.items():
        if key not in rec:
            continue
        val = rec[key]
        t = spec["type"]
        if val is None:
            if spec.get("required"):
                errors.append(f"[{rid}] required field '{key}' is null")
            continue
        if t == "string":
            if not isinstance(val, str):
                errors.append(f"[{rid}] '{key}' type: expected string, got {type(val).__name__} ({val!r})")
        elif t == "text":
            if not isinstance(val, str):
                errors.append(f"[{rid}] '{key}' type: expected text(string), got {type(val).__name__}")
        elif t == "number":
            if not isinstance(val, (int, float)) or isinstance(val, bool):
                errors.append(f"[{rid}] '{key}' type: expected number, got {type(val).__name__} ({val!r})")
        elif t == "boolean":
            if not isinstance(val, bool):
                errors.append(f"[{rid}] '{key}' type: expected boolean, got {type(val).__name__} ({val!r})")
        elif t == "enum":
            if val not in enums[key]:
                errors.append(f"[{rid}] '{key}' = {val!r} not in allowedValues {sorted(enums[key])}")
        elif t == "string[]":
            if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
                errors.append(f"[{rid}] '{key}' type: expected string[], got {val!r}")
            else:
                if key == "features":
                    for x in val:
                        if x not in feature_keys:
                            errors.append(f"[{rid}] features: unknown key {x!r}")
                if key == "platforms":
                    for x in val:
                        if x not in platform_vals:
                            errors.append(f"[{rid}] platforms: {x!r} not in {sorted(platform_vals)}")
                if key == "supportChannels":
                    for x in val:
                        if x not in support_vals:
                            errors.append(f"[{rid}] supportChannels: {x!r} not in {sorted(support_vals)}")
    # 4. slug format
    slug = rec.get("slug", "")
    if slug and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        errors.append(f"[{rid}] slug {slug!r} not lowercase-latin-hyphen")
    # 5. contradictions
    if rec.get("openSource") is True:
        if not rec.get("license"):
            errors.append(f"[{rid}] openSource=true but license empty")
        if not rec.get("sourceUrl"):
            errors.append(f"[{rid}] openSource=true but sourceUrl empty")
    if rec.get("openSource") is False:
        if rec.get("license"):
            warnings.append(f"[{rid}] openSource=false but license set ({rec['license']})")
        if rec.get("sourceUrl"):
            warnings.append(f"[{rid}] openSource=false but sourceUrl set")
    if isinstance(rec.get("platforms"), list) and len(rec["platforms"]) == 0:
        errors.append(f"[{rid}] platforms is empty")
    if rec.get("license") and rec.get("openSource") is not True:
        warnings.append(f"[{rid}] license set while openSource!=true")
    # 6. ratings plausibility
    for rk in ("appStoreRating", "googlePlayRating"):
        v = rec.get(rk)
        if isinstance(v, (int, float)) and not (1 <= v <= 5):
            errors.append(f"[{rid}] {rk}={v} out of 1..5")
    # 7. year sanity
    for yk in ("yearCreated", "yearLatestRelease"):
        y = rec.get(yk)
        if isinstance(y, (int, float)) and not (1990 <= y <= 2026):
            warnings.append(f"[{rid}] {yk}={y} suspicious")
    # 8. url sanity
    for uk in ("website", "sourceUrl", "pricingUrl"):
        u = rec.get(uk)
        if isinstance(u, str) and u and not u.startswith("http"):
            warnings.append(f"[{rid}] {uk}={u!r} not an absolute http(s) URL")
    # 9. status=active but latest release very old
    if rec.get("status") == "active" and isinstance(rec.get("yearLatestRelease"), (int, float)):
        if 2026 - rec["yearLatestRelease"] >= 2:
            errors.append(f"[{rid}] status=active but yearLatestRelease={rec['yearLatestRelease']} (>=2y old)")

for i, rec in enumerate(batch):
    check_record(rec, i)

# duplicate slugs
slugs = [r.get("slug") for r in batch if isinstance(r.get("slug"), str)]
dups = {s for s in slugs if slugs.count(s) > 1}
if dups:
    errors.append(f"DUPLICATE slugs: {dups}")

print(f"Records: {len(batch)}")
print(f"--- ERRORS ({len(errors)}) ---")
for e in errors:
    print("ERR:", e)
print(f"--- WARNINGS ({len(warnings)}) ---")
for w in warnings:
    print("WARN:", w)
