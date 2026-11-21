import json, re, sys

schema_path, batch_path = sys.argv[1], sys.argv[2]
schema = json.load(open(schema_path, encoding="utf-8"))
batch = json.load(open(batch_path, encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
required = [k for k, f in fields.items() if f.get("required")]
problems = []

def add(rid, msg):
    problems.append(f"[{rid}] {msg}")

for i, rec in enumerate(batch):
    rid = rec.get("slug") or rec.get("name") or f"#{i}"
    if not isinstance(rec, dict):
        add(rid, "record is not an object"); continue

    # 1. required fields present and non-null
    for k in required:
        v = rec.get(k)
        if k not in rec or v is None or (isinstance(v, str) and not v.strip()):
            add(rid, f"REQUIRED field '{k}' missing/empty")

    # 2. no unknown fields, report missing optional fields
    for k in rec:
        if k not in fields:
            add(rid, f"unknown field '{k}' (not in schema)")
    for k in fields:
        if k not in rec:
            add(rid, f"optional field '{k}' absent from record")

    # 3. types + allowedValues
    for k, f in fields.items():
        if k not in rec:
            continue
        v = rec[k]
        if v is None:
            continue
        t = f["type"]
        if t in ("string", "text"):
            if not isinstance(v, str):
                add(rid, f"'{k}' must be string, got {type(v).__name__}")
        elif t == "number":
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                add(rid, f"'{k}' must be number, got {type(v).__name__}")
        elif t == "boolean":
            if not isinstance(v, bool):
                add(rid, f"'{k}' must be boolean, got {type(v).__name__}")
        elif t == "string[]":
            if not isinstance(v, list) or not v or not all(isinstance(x, str) and x.strip() for x in v):
                add(rid, f"'{k}' must be non-empty string[]")
        if t == "enum" and "allowedValues" in f and v not in f["allowedValues"]:
            add(rid, f"'{k}'='{v}' not in allowedValues")
        if isinstance(v, list) and "allowedValues" in f:
            for x in v:
                if x not in f["allowedValues"]:
                    add(rid, f"'{k}' item '{x}' not in allowedValues")

    # 4. slug format
    slug = rec.get("slug")
    if isinstance(slug, str) and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        add(rid, f"slug '{slug}' violates [a-z0-9-] pattern")

    # 5. features subset of schema feature keys
    feats = rec.get("features")
    if isinstance(feats, list):
        for x in feats:
            if x not in feature_keys:
                add(rid, f"features item '{x}' not a known feature key")

    # 6. openSource consistency
    os_ = rec.get("openSource")
    if os_ is True:
        if not rec.get("license"):
            add(rid, "openSource=true but 'license' empty")
        if not rec.get("sourceUrl"):
            add(rid, "openSource=true but 'sourceUrl' empty")
    if os_ is False and (rec.get("license") or rec.get("sourceUrl")):
        add(rid, "openSource=false but license/sourceUrl filled")

    # 7. platform / other non-empty checks done above via string[]; sanity on years
    for k in ("yearCreated", "yearLatestRelease"):
        y = rec.get(k)
        if isinstance(y, (int, float)) and not isinstance(y, bool):
            if y < 1980 or y > 2027:
                add(rid, f"'{k}'={y} looks implausible")

    # 8. status=active vs stale latest release (schema: discontinued ~2y+ without updates)
    y = rec.get("yearLatestRelease")
    if rec.get("status") == "active" and isinstance(y, (int, float)) and not isinstance(y, bool) and y <= 2024:
        add(rid, f"status='active' but yearLatestRelease={y} (older than ~2y) - verify")
    if rec.get("status") == "active" and y is None:
        add(rid, "status='active' but yearLatestRelease unknown - verify")

    # 9. priceDetails must mention currency or 'по запросу'/free
    pd = rec.get("priceDetails")
    pm = rec.get("pricingModel")
    if isinstance(pd, str) and pd.strip():
        has_cur = re.search(r"[$€£¥]|₽|USD|EUR|руб|₩|CNY|USD", pd)
        freeish = re.search(r"[Бб]есплатно|free|по запросу|contact sales", pd)
        paidish = pm in ("subscription", "onetime", "freemium", "free-trial", "open-core")
        if paidish and not (has_cur or freeish):
            add(rid, "priceDetails has no currency marker for paid model")
    if pm in ("subscription", "onetime", "freemium") and (not pd or not str(pd).strip()):
        add(rid, f"pricingModel='{pm}' but priceDetails empty")

    # 10. description checks: non-empty, and not starting with marketing superlatives
    for k in ("descriptionShort", "descriptionLong"):
        d = rec.get(k)
        if isinstance(d, str) and d.strip():
            for w in ("лучший", "самый лучший", "№1", "непревзойденн", "revolutionary"):
                if w.lower() in d.lower():
                    add(rid, f"description contains marketing superlative '{w}'")

    # 11. website basic URL check
    w = rec.get("website")
    if isinstance(w, str) and w and not re.match(r"^https?://", w):
        add(rid, f"website '{w}' not an http(s) URL")

# 12. slug uniqueness across catalog batch
slugs = [r.get("slug") for r in batch if isinstance(r, dict)]
dupes = {s for s in slugs if slugs.count(s) > 1}
if dupes:
    problems.append(f"DUPLICATE slugs: {dupes}")

out = "\n".join(problems) if problems else "NO STRUCTURAL PROBLEMS"
print(out)
print(f"---\nrecords: {len(batch)}")
