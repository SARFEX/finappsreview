import json, re, sys, os

BASE = r"D:\Projects\finance-apps-directory"
with open(os.path.join(BASE, "schema", "criteria.json"), encoding="utf-8") as f:
    criteria = json.load(f)
with open(os.path.join(BASE, "data", "apps", "batch-b028.json"), encoding="utf-8") as f:
    batch = json.load(f)

schema_fields = criteria["fields"]
feature_keys = {x["key"] for x in criteria["features"]}

by_key = {x["key"]: x for x in schema_fields}
required = [k for k, v in by_key.items() if v["required"]]
enums = {k: v["allowedValues"] for k, v in by_key.items() if "allowedValues" in v}

problems = []
warns = []

def add(rec, msg):
    problems.append(f"[{rec.get('name','?')}] {msg}")

def warn(rec, msg):
    warns.append(f"[{rec.get('name','?')}] {msg}")

# global: slugs unique
slugs = {}

for i, rec in enumerate(batch):
    if not isinstance(rec, dict):
        add(rec, "record is not an object")
        continue
    name = rec.get("name", f"#index{i}")
    # 1. required fields
    for k in required:
        if k not in rec or rec[k] in (None, "", []):
            add(rec, f"required field missing/empty: {k}")
    # 2. unknown extra/missing optional fields -> just check presence of every schema key
    for k in by_key:
        if k not in rec:
            warn(rec, f"schema key absent: {k}")
    # 3. types
    for k, spec in by_key.items():
        if k not in rec:
            continue
        v = rec[k]
        t = spec["type"]
        if v is None:
            continue
        if t == "string" or t == "text":
            if not isinstance(v, str):
                add(rec, f"{k}: expected string, got {type(v).__name__}")
        elif t == "boolean":
            if not isinstance(v, bool):
                add(rec, f"{k}: expected boolean, got {type(v).__name__}")
        elif t == "number":
            if not isinstance(v, (int, float)) or isinstance(v, bool):
                add(rec, f"{k}: expected number, got {type(v).__name__}")
        elif t == "string[]":
            if not isinstance(v, list) or any(not isinstance(x, str) for x in v):
                add(rec, f"{k}: expected string[], got {v!r}")
            elif any(x.strip() == "" for x in v):
                add(rec, f"{k}: contains empty string")
    # 4. enum checks (only scalar enum fields; string[] fields handled below element-wise)
    for k, allowed in enums.items():
        if by_key[k]["type"] != "enum":
            continue
        if k in rec and rec[k] is not None and rec[k] not in allowed:
            add(rec, f"{k}: value {rec[k]!r} not in allowedValues")
    # platforms subset (element-wise)
    if "platforms" in rec and rec["platforms"] is not None:
        if len(rec["platforms"]) == 0:
            add(rec, "platforms empty")
        bad = [p for p in rec["platforms"] if p not in enums["platforms"]]
        if bad:
            add(rec, f"platforms: not in allowedValues: {bad}")
    # supportChannels subset (element-wise)
    if rec.get("supportChannels") is not None:
        bad = [c for c in rec["supportChannels"] if c not in enums["supportChannels"]]
        if bad:
            add(rec, f"supportChannels: not in allowedValues: {bad}")
    # features subset
    if rec.get("features"):
        bad = [ft for ft in rec["features"] if ft not in feature_keys]
        if bad:
            add(rec, f"features: keys outside schema features list: {bad}")
    # slug
    slug = rec.get("slug", "")
    if slug and not re.fullmatch(r"[a-z0-9-]+", slug):
        add(rec, f"slug malformed: {slug!r}")
    if slug in slugs:
        add(rec, f"slug duplicate: {slug} (also in {slugs[slug]})")
    slugs[slug] = name
    # openSource contradiction
    if rec.get("openSource") is True:
        if not rec.get("license") and not rec.get("sourceUrl"):
            add(rec, "openSource=true but no license and no sourceUrl")
    if rec.get("openSource") is False:
        if rec.get("license") is not None or rec.get("sourceUrl") is not None:
            add(rec, "openSource=false but license/sourceUrl filled (must be null)")
    # prices without currency: a price-like number (2+ digits or decimals) with no currency symbol/code
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d{2,}|\d[.,]\d", pd):
        if not re.search(r"[$€£₽]|USD|EUR|RUB|руб|₴|₸|PLN|GBP", pd):
            warn(rec, f"priceDetails has price-like digits but no currency: {pd!r}")
    # status=active vs yearLatestRelease stale (today 2026)
    if rec.get("status") == "active":
        yl = rec.get("yearLatestRelease")
        if isinstance(yl, (int, float)) and yl <= 2023:
            warn(rec, f"status=active but yearLatestRelease={yl} (stale >2y)")
    # description language heuristic: should contain cyrillic
    for k in ("descriptionShort", "descriptionLong"):
        v = rec.get(k)
        if isinstance(v, str) and not re.search(r"[а-яА-ЯёЁ]", v):
            add(rec, f"{k}: no cyrillic — not Russian?")
        if isinstance(v, str) and v.strip() == "":
            add(rec, f"{k}: empty")
    # audience non-empty strings
    if rec.get("audience") is not None and len(rec.get("audience", [])) == 0:
        warn(rec, "audience is empty array")
    # ratings range
    for k in ("appStoreRating", "googlePlayRating"):
        v = rec.get(k)
        if isinstance(v, (int, float)) and not (1 <= v <= 5):
            add(rec, f"{k} out of 1-5: {v}")
    # website basic
    w = rec.get("website")
    if isinstance(w, str) and not re.match(r"^https?://", w):
        add(rec, f"website not a URL: {w!r}")
    # pricingUrl
    pu = rec.get("pricingUrl")
    if isinstance(pu, str) and not re.match(r"^https?://", pu):
        add(rec, f"pricingUrl not a URL: {pu!r}")

print(f"records: {len(batch)}")
print("\n=== PROBLEMS ===")
print("\n".join(problems) if problems else "(none)")
print("\n=== WARNINGS ===")
print("\n".join(warns) if warns else "(none)")
