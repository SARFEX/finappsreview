import json, re, sys

BASE = r"D:\Projects\finance-apps-directory"
schema = json.load(open(BASE + r"\schema\criteria.json", encoding="utf-8"))
records = json.load(open(BASE + r"\data\apps\batch-b185.json", encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
issues = []

def check(rec, idx):
    name = rec.get("name", f"<record#{idx}>")
    # 1. fields present / extra
    for key, f in fields.items():
        if f.get("required") and key not in rec:
            issues.append(f"[{name}] REQUIRED missing: {key}")
    for key in rec:
        if key not in fields:
            issues.append(f"[{name}] EXTRA field not in schema: {key}")
    # 2. types + enums
    for key, val in rec.items():
        f = fields.get(key)
        if f is None:
            continue
        t = f["type"]
        if val is None:
            continue
        if t in ("string", "text"):
            if not isinstance(val, str):
                issues.append(f"[{name}] {key}: expected string, got {type(val).__name__}")
        elif t == "number":
            if not isinstance(val, (int, float)) or isinstance(val, bool):
                issues.append(f"[{name}] {key}: expected number, got {type(val).__name__}")
        elif t == "boolean":
            if not isinstance(val, bool):
                issues.append(f"[{name}] {key}: expected boolean, got {type(val).__name__}")
        elif t == "enum":
            av = f.get("allowedValues")
            if av and val not in av:
                issues.append(f"[{name}] {key}: '{val}' not in allowedValues {av}")
        elif t in ("string[]",):
            if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
                issues.append(f"[{name}] {key}: expected string[], got {val!r}")
    # 3. specific vocab checks
    if "features" in rec and rec["features"]:
        for k in rec["features"]:
            if k not in feature_keys:
                issues.append(f"[{name}] features: '{k}' not in schema features list")
    if "platforms" in rec and rec["platforms"] is not None:
        for p in rec["platforms"]:
            if p not in fields["platforms"]["allowedValues"]:
                issues.append(f"[{name}] platforms: '{p}' not allowed")
    if "supportChannels" in rec and rec["supportChannels"] is not None:
        for c in rec["supportChannels"]:
            if c not in fields["supportChannels"]["allowedValues"]:
                issues.append(f"[{name}] supportChannels: '{c}' not allowed")
    # 4. slug format
    if "slug" in rec and rec["slug"] and not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", rec["slug"]):
        issues.append(f"[{name}] slug: '{rec['slug']}' fails ^[a-z0-9-]+$ pattern")
    # 5. contradictions
    if rec.get("openSource") is True:
        if not rec.get("license") and not rec.get("sourceUrl"):
            issues.append(f"[{name}] openSource=true but license and sourceUrl both empty")
    if "platforms" in rec and rec.get("platforms") == []:
        issues.append(f"[{name}] platforms is empty array")
    # prices without currency in priceDetails
    pd = rec.get("priceDetails")
    if isinstance(pd, str):
        digits = re.search(r"\d", pd)
        has_cur = any(s in pd for s in ("$", "€", "₽", "£", "¥", "USD", "EUR", "RUB", "руб", "долл", "евро"))
        if digits and not has_cur:
            issues.append(f"[{name}] priceDetails has digits but no currency marker: {pd!r}")
    # status=active sanity vs yearLatestRelease
    if rec.get("status") == "active" and isinstance(rec.get("yearLatestRelease"), int) and rec["yearLatestRelease"] <= 2023:
        issues.append(f"[{name}] status=active but yearLatestRelease={rec['yearLatestRelease']} (stale?)")
    # description non-empty and no obviously english-marketing copy
    for k in ("descriptionShort", "descriptionLong"):
        v = rec.get(k)
        if isinstance(v, str) and len(v.strip()) < 40:
            issues.append(f"[{name}] {k}: suspiciously short ({len(v.strip())} chars)")
        if isinstance(v, str) and re.search(r"[A-Za-z]{4,}\s+[A-Za-z]{4,}\s+[A-Za-z]{4,}\s+[A-Za-z]{4,}", v) and not re.search(r"[А-Яа-яЁё]", v):
            issues.append(f"[{name}] {k}: looks non-Russian: {v[:80]!r}")

for i, rec in enumerate(records):
    check(rec, i)

# uniqueness of slugs across the whole catalog data dir
import glob, os
slugs = {}
for p in sorted(glob.glob(os.path.join(BASE, "data", "apps", "batch-*.json"))):
    try:
        data = json.load(open(p, encoding="utf-8"))
    except Exception:
        continue
    if not isinstance(data, list):
        continue
    for r in data:
        if isinstance(r, dict) and r.get("slug"):
            slugs.setdefault(r["slug"], []).append(os.path.basename(p))
for s, files in sorted(slugs.items()):
    if len(files) > 1:
        issues.append(f"DUPLICATE slug '{s}' in {files}")

print(f"records checked: {len(records)}")
print(f"issues found: {len(issues)}")
for it in issues:
    print(" -", it)
