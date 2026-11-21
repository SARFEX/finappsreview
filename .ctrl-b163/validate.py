import json, re, sys

with open(r"D:\Projects\finance-apps-directory\schema\criteria.json", encoding="utf-8") as f:
    schema = json.load(f)

with open(r"D:\Projects\finance-apps-directory\data\apps\batch-b163.json", encoding="utf-8") as f:
    records = json.load(f)

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
feature_labels = {f["key"]: f["label"] for f in schema["features"]}

problems = []
def p(i, key, msg):
    problems.append(f"[{i}:{records[i].get('slug','?')}] {key}: {msg}")

for i, rec in enumerate(records):
    # required fields
    for k, f in fields.items():
        if f.get("required") and (k not in rec or rec[k] in (None, "")):
            p(i, k, "required but missing/empty")
    # unknown extra fields
    for k in rec:
        if k not in fields:
            p(i, k, "field not in schema")
    # type checks
    for k, f in fields.items():
        if k not in rec or rec[k] is None:
            continue
        v = rec[k]
        t = f["type"]
        if t == "string" and not isinstance(v, str):
            p(i, k, f"type string expected, got {type(v).__name__}")
        elif t == "text" and not isinstance(v, str):
            p(i, k, f"type text expected, got {type(v).__name__}")
        elif t == "number" and not isinstance(v, (int, float)) or isinstance(v, bool) and t == "number":
            p(i, k, f"type number expected, got {type(v).__name__}")
        elif t == "boolean" and not isinstance(v, bool):
            p(i, k, f"type boolean expected, got {type(v).__name__}")
        elif t == "enum" and v not in f.get("allowedValues", []):
            p(i, k, f"enum violation: {v!r} not in allowedValues")
        elif t == "string[]":
            if not isinstance(v, list):
                p(i, k, f"type string[] expected, got {type(v).__name__}")
            elif any(not isinstance(x, str) or not x.strip() for x in v):
                p(i, k, f"string[] contains non-string/empty: {v}")
    # slug format
    if isinstance(rec.get("slug"), str) and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", rec["slug"]):
        p(i, "slug", f"bad slug format: {rec['slug']!r}")
    # platforms
    if isinstance(rec.get("platforms"), list):
        if len(rec["platforms"]) == 0:
            p(i, "platforms", "empty platforms list")
        av = fields["platforms"]["allowedValues"]
        for x in rec["platforms"]:
            if x not in av:
                p(i, "platforms", f"value {x!r} not in allowedValues")
    # openSource consistency
    if rec.get("openSource") is True:
        if not rec.get("license"): p(i, "license", "openSource=true but license missing")
        if not rec.get("sourceUrl"): p(i, "sourceUrl", "openSource=true but sourceUrl missing")
    if rec.get("openSource") is False and (rec.get("license") or rec.get("sourceUrl")):
        p(i, "license/sourceUrl", "openSource=false but license/sourceUrl filled")
    # features
    if isinstance(rec.get("features"), list):
        for x in rec["features"]:
            if x not in feature_keys:
                p(i, "features", f"unknown feature key {x!r}")
    # audience recommended set
    rec_aud = {"физлица","фрилансеры","малый бизнес","средний бизнес","крупный бизнес","инвесторы","бухгалтеры","студенты","пары и семьи"}
    if isinstance(rec.get("audience"), list):
        for x in rec["audience"]:
            if x not in rec_aud:
                p(i, "audience", f"value {x!r} outside recommended set")
    # supportChannels
    if isinstance(rec.get("supportChannels"), list):
        for x in rec["supportChannels"]:
            if x not in fields["supportChannels"]["allowedValues"]:
                p(i, "supportChannels", f"value {x!r} not in allowedValues")
    # priceDetails currency check (if contains digits, should contain a currency symbol/code)
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d", pd):
        if not re.search(r"(€|\$|£|₽|USD|EUR|GBP|CAD|CHF|руб|сом|тенге|лари)", pd):
            p(i, "priceDetails", "digits but no currency found")
    # description language: cyrillic share
    for dk in ("descriptionShort", "descriptionLong"):
        d = rec.get(dk)
        if isinstance(d, str) and d:
            letters = re.findall(r"[A-Za-zА-Яа-яЁё]", d)
            cyr = re.findall(r"[А-Яа-яЁё]", d)
            if letters and len(cyr)/len(letters) < 0.5:
                p(i, dk, f"mostly non-Russian text ({len(cyr)}/{len(letters)} cyrillic)")
    # year sanity
    for yk in ("yearCreated", "yearLatestRelease"):
        y = rec.get(yk)
        if isinstance(y, (int, float)) and not (1980 <= y <= 2026):
            p(i, yk, f"year out of range: {y}")
    # status vs yearLatestRelease
    if rec.get("status") == "active" and isinstance(rec.get("yearLatestRelease"), int) and rec["yearLatestRelease"] <= 2024:
        p(i, "status", f"active but latest release {rec['yearLatestRelease']} (>=2y old)")
    if rec.get("status") == "discontinued" and isinstance(rec.get("yearLatestRelease"), int) and rec["yearLatestRelease"] >= 2025:
        p(i, "status", f"discontinued but latest release {rec['yearLatestRelease']}")

# duplicate slugs
slugs = [r.get("slug") for r in records]
dups = {s for s in slugs if slugs.count(s) > 1}
if dups: problems.append(f"DUPLICATE SLUGS: {dups}")

print(f"records: {len(records)}")
print(f"problems: {len(problems)}")
for x in problems: print(" -", x)
