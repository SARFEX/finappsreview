import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
BASE = r"D:\Projects\finance-apps-directory"
schema = json.load(open(BASE + r"\schema\criteria.json", encoding="utf-8"))
data = json.load(open(BASE + r"\data\apps\batch-b175.json", encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
slugs = []
problems = []
warn = []

for i, rec in enumerate(data):
    rid = rec.get("name") or f"record#{i}"
    # required fields
    for k, f in fields.items():
        if f.get("required") and (k not in rec or rec[k] is None):
            problems.append(f"[{rid}] missing required field: {k}")
    # unknown keys in record
    for k in rec:
        if k not in fields:
            problems.append(f"[{rid}] unknown field not in schema: {k}")
    for k, v in rec.items():
        f = fields.get(k)
        if f is None:
            continue
        t = f["type"]
        if v is None:
            continue
        if t in ("string", "text"):
            if not isinstance(v, str):
                problems.append(f"[{rid}] {k}: expected string, got {type(v).__name__}")
        elif t == "enum":
            av = f.get("allowedValues")
            if av and v not in av:
                problems.append(f"[{rid}] {k}: value {v!r} not in allowedValues")
        elif t == "boolean":
            if not isinstance(v, bool):
                problems.append(f"[{rid}] {k}: expected boolean, got {type(v).__name__}")
        elif t == "number":
            if not isinstance(v, (int, float)) or isinstance(v, bool):
                problems.append(f"[{rid}] {k}: expected number, got {type(v).__name__}")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                problems.append(f"[{rid}] {k}: expected string[]")
            elif av := f.get("allowedValues"):
                bad = [x for x in v if x not in av]
                if bad:
                    problems.append(f"[{rid}] {k}: values not allowed: {bad}")
    # platforms specifics
    p = rec.get("platforms")
    if isinstance(p, list):
        if len(p) == 0:
            problems.append(f"[{rid}] platforms: empty list")
        bad = [x for x in p if x not in fields["platforms"]["allowedValues"]]
        if bad:
            problems.append(f"[{rid}] platforms: not allowed: {bad}")
    # features keys
    ft = rec.get("features")
    if isinstance(ft, list):
        bad = [x for x in ft if x not in feature_keys]
        if bad:
            problems.append(f"[{rid}] features: unknown keys: {bad}")
    # openSource consistency
    os_flag = rec.get("openSource")
    if os_flag is True:
        if not rec.get("license"): problems.append(f"[{rid}] openSource=true but license empty")
        if not rec.get("sourceUrl"): problems.append(f"[{rid}] openSource=true but sourceUrl empty")
    elif os_flag is False:
        if rec.get("license") is not None: problems.append(f"[{rid}] openSource=false but license not null")
        if rec.get("sourceUrl") is not None: problems.append(f"[{rid}] openSource=false but sourceUrl not null")
    # slug
    s = rec.get("slug")
    if isinstance(s, str):
        if not re.fullmatch(r"[a-z0-9-]+", s):
            problems.append(f"[{rid}] slug: bad format {s!r}")
        slugs.append(s)
    # priceDetails currency heuristic
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and pd and not re.search(r"[$€£¥₽]|%/год|% в год|%/мес|contact sales|€|USD|EUR|GBP", pd, re.I):
        warn.append(f"[{rid}] priceDetails without obvious currency: {pd[:60]!r}")
    # years sanity
    for yk in ("yearCreated", "yearLatestRelease"):
        yv = rec.get(yk)
        if isinstance(yv, (int, float)) and not (1980 <= yv <= 2026):
            warn.append(f"[{rid}] {yk}={yv} out of plausible range")
    # ratings sanity
    for rk in ("appStoreRating", "googlePlayRating"):
        rv = rec.get(rk)
        if isinstance(rv, (int, float)) and not (1 <= rv <= 5):
            problems.append(f"[{rid}] {rk}={rv} out of 1..5")

dupes = {s for s in slugs if slugs.count(s) > 1}
if dupes:
    problems.append(f"duplicate slugs: {dupes}")

print(f"records: {len(data)}")
print(f"PROBLEMS: {len(problems)}")
for p in problems: print("  -", p)
print(f"WARNINGS: {len(warn)}")
for w in warn: print("  -", w)
