import json, re

SCHEMA = r"D:\Projects\finance-apps-directory\schema\criteria.json"
BATCH = r"D:\Projects\finance-apps-directory\data\apps\batch-b130.json"

with open(SCHEMA, encoding="utf-8") as f:
    schema = json.load(f)
with open(BATCH, encoding="utf-8") as f:
    batch = json.load(f)

types, required, allowed = {}, set(), {}
for fld in schema["fields"]:
    types[fld["key"]] = fld["type"]
    if fld.get("required"):
        required.add(fld["key"])
    if "allowedValues" in fld:
        allowed[fld["key"]] = set(fld["allowedValues"])

feature_keys = {f["key"] for f in schema["features"]}
supp_ok = {"email", "chat", "phone", "help-center", "community", "social-media"}

errors = []
slugs = set()

def err(i, msg):
    errors.append(f"[{i}] {batch[i].get('name','?')}: {msg}")

for i, rec in enumerate(batch):
    for key in types:
        if key not in rec:
            err(i, f"missing field {key}")
    for key in rec:
        if key not in types:
            err(i, f"unknown field {key}")
    for key in sorted(required):
        v = rec.get(key)
        if v is None or (isinstance(v, str) and not v.strip()):
            err(i, f"required field {key} empty")
    for key, v in rec.items():
        t = types.get(key)
        if t is None or v is None:
            continue
        if t in ("string", "text"):
            if not isinstance(v, str):
                err(i, f"{key}: not string ({type(v).__name__})")
        elif t == "boolean":
            if not isinstance(v, bool):
                err(i, f"{key}: not boolean ({type(v).__name__})")
        elif t == "number":
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                err(i, f"{key}: not number ({type(v).__name__})")
        elif t == "enum":
            if not isinstance(v, str) or v not in allowed.get(key, set()):
                err(i, f"{key}: bad enum value {v!r}")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                err(i, f"{key}: not string[] ({type(v).__name__})")
    slug = rec.get("slug")
    if isinstance(slug, str):
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
            err(i, f"bad slug {slug!r}")
        if slug in slugs:
            err(i, f"duplicate slug {slug!r}")
        slugs.add(slug)
    for fkey in (rec.get("features") or []):
        if fkey not in feature_keys:
            err(i, f"feature {fkey!r} not in schema features list")
    for ch in (rec.get("supportChannels") or []):
        if ch not in supp_ok:
            err(i, f"supportChannel {ch!r} not allowed")
    for pname in (rec.get("platforms") or []):
        if pname not in allowed["platforms"]:
            err(i, f"platform {pname!r} not allowed")
    for rname in ("appStoreRating", "googlePlayRating"):
        r_ = rec.get(rname)
        if r_ is not None and not (1 <= r_ <= 5):
            err(i, f"{rname} out of range {r_}")
    for yname in ("yearCreated", "yearLatestRelease"):
        y_ = rec.get(yname)
        if y_ is not None and not (1990 <= y_ <= 2026):
            err(i, f"{yname} implausible {y_}")
    if rec.get("openSource") is True:
        if not rec.get("license"):
            err(i, "openSource=true without license")
        if not rec.get("sourceUrl"):
            err(i, "openSource=true without sourceUrl")
    if rec.get("openSource") is False:
        if rec.get("license") is not None:
            err(i, "license set but openSource=false")
        if rec.get("sourceUrl") is not None:
            err(i, "sourceUrl set but openSource=false")
    if not rec.get("platforms"):
        err(i, "empty platforms")

print(f"records: {len(batch)}")
if errors:
    print("ERRORS:")
    for e in errors:
        print(" -", e)
else:
    print("NO SCHEMA ERRORS")
