import json, re, sys, glob, os

ROOT = r"D:\Projects\finance-apps-directory"
schema = json.load(open(os.path.join(ROOT, "schema", "criteria.json"), encoding="utf-8"))
batch_path = os.path.join(ROOT, "data", "apps", "batch-b014.json")
batch = json.load(open(batch_path, encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
required = [k for k, v in fields.items() if v.get("required")]
enum_fields = {k: v["allowedValues"] for k, v in fields.items() if v["type"] == "enum"}

slug_re = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
currencies = ["€", "$", "£", "₽", "DKK", "SEK", "NOK", "USD", "EUR", "GBP", "CHF", "PLN", "руб", "AER"]

problems = []
for i, r in enumerate(batch):
    rid = r.get("slug") or f"record#{i}"
    # required fields
    for k in required:
        if r.get(k) in (None, "", []) and not (k == "platforms" and r.get(k)):
            if k not in r or r[k] is None or r[k] == "" or r[k] == []:
                problems.append(f"[{rid}] required field missing/empty: {k}")
    # types + enums
    for k, v in fields.items():
        if k not in r:
            problems.append(f"[{rid}] field absent from schema order? missing key: {k}")
            continue
        val = r[k]
        t = v["type"]
        if val is None:
            if v.get("required"):
                problems.append(f"[{rid}] required field is null: {k}")
            continue
        if t == "string" and not isinstance(val, str):
            problems.append(f"[{rid}] {k}: expected string, got {type(val).__name__}")
        elif t == "text" and not isinstance(val, str):
            problems.append(f"[{rid}] {k}: expected text, got {type(val).__name__}")
        elif t == "number" and not isinstance(val, (int, float)):
            problems.append(f"[{rid}] {k}: expected number, got {type(val).__name__}")
        elif t == "boolean" and not isinstance(val, bool):
            problems.append(f"[{rid}] {k}: expected boolean, got {type(val).__name__}")
        elif t in ("string[]",) and not (isinstance(val, list) and all(isinstance(x, str) for x in val)):
            problems.append(f"[{rid}] {k}: expected string[], got {val!r}")
        if t == "enum" and val not in enum_fields[k]:
            problems.append(f"[{rid}] {k}: value {val!r} not in allowedValues")
    # slug pattern
    if not slug_re.match(r.get("slug", "")):
        problems.append(f"[{rid}] slug doesn't match ^[a-z0-9]+(-[a-z0-9]+)*$: {r.get('slug')!r}")
    # openSource consistency
    if r.get("openSource") is True:
        if not r.get("license"):
            problems.append(f"[{rid}] openSource=true without license")
        if not r.get("sourceUrl"):
            problems.append(f"[{rid}] openSource=true without sourceUrl")
    else:
        if r.get("license") is not None:
            problems.append(f"[{rid}] license set but openSource != true")
        if r.get("sourceUrl") is not None:
            problems.append(f"[{rid}] sourceUrl set but openSource != true")
    # platforms subset
    bad_pl = [p for p in r.get("platforms") or [] if p not in fields["platforms"]["allowedValues"]]
    if bad_pl:
        problems.append(f"[{rid}] platforms outside allowedValues: {bad_pl}")
    if not r.get("platforms"):
        problems.append(f"[{rid}] platforms empty")
    # features subset
    bad_f = [x for x in r.get("features") or [] if x not in feature_keys]
    if bad_f:
        problems.append(f"[{rid}] features outside schema list: {bad_f}")
    # supportChannels subset
    sc = fields["supportChannels"]["allowedValues"]
    bad_sc = [x for x in r.get("supportChannels") or [] if x not in sc]
    if bad_sc:
        problems.append(f"[{rid}] supportChannels outside allowedValues: {bad_sc}")
    # priceDetails currency check
    pd = r.get("priceDetails")
    if pd and re.search(r"\d", pd) and "/" in pd:
        if not any(c in pd for c in currencies):
            problems.append(f"[{rid}] priceDetails looks like price but no currency: {pd!r}")
    # status vs last release
    if r.get("status") == "active" and isinstance(r.get("yearLatestRelease"), int):
        if r["yearLatestRelease"] <= 2024:
            problems.append(f"[{rid}] status=active but yearLatestRelease={r['yearLatestRelease']} (>=2y stale?)")
    # rating ranges
    for k in ("appStoreRating", "googlePlayRating"):
        v = r.get(k)
        if isinstance(v, (int, float)) and not (1 <= v <= 5):
            problems.append(f"[{rid}] {k} out of 1-5: {v}")
    # year sanity
    for k in ("yearCreated", "yearLatestRelease"):
        v = r.get(k)
        if isinstance(v, (int, float)) and not (1990 <= v <= 2026):
            problems.append(f"[{rid}] {k} implausible: {v}")

# slug uniqueness across the whole catalog
seen = {}
for path in sorted(glob.glob(os.path.join(ROOT, "data", "apps", "batch-b*.json"))):
    if path.endswith(".bak"):
        continue
    try:
        arr = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        continue
    for r in arr:
        s = r.get("slug")
        if s:
            seen.setdefault(s, []).append(os.path.basename(path))

for s, paths in sorted(seen.items()):
    if len(paths) > 1:
        problems.append(f"DUPLICATE SLUG '{s}' in {paths}")

print(f"records checked: {len(batch)}")
print(f"problems: {len(problems)}")
for p in problems:
    print(" -", p)
