import json, re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SCHEMA = r"D:\Projects\finance-apps-directory\schema\criteria.json"
BATCH = r"D:\Projects\finance-apps-directory\data\apps\batch-b067.json"

with open(SCHEMA, encoding="utf-8") as f:
    schema = json.load(f)
with open(BATCH, encoding="utf-8") as f:
    batch = json.load(f)

fields = {fl["key"]: fl for fl in schema["fields"]}
feature_keys = {fl["key"] for fl in schema["features"]}
problems = []

def type_ok(val, t):
    if t == "string" or t == "text":
        return isinstance(val, str)
    if t == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if t == "boolean":
        return isinstance(val, bool)
    if t == "string[]":
        return isinstance(val, list) and all(isinstance(x, str) for x in val)
    if t == "enum":
        return isinstance(val, str)
    return True

for i, rec in enumerate(batch):
    where = f"[{i}] {rec.get('name','?')} (slug={rec.get('slug','?')})"
    # unknown extra keys / missing keys
    for key in fields:
        if key not in rec:
            req = fields[key]["required"]
            problems.append(f"{where}: MISSING field '{key}' (required={req})")
    for key in rec:
        if key not in fields:
            problems.append(f"{where}: EXTRA field '{key}' not in schema")
    for key, val in rec.items():
        if key not in fields:
            continue
        fl = fields[key]
        if val is None:
            if fl["required"]:
                problems.append(f"{where}: required '{key}' is null")
            continue
        if not type_ok(val, fl["type"]):
            problems.append(f"{where}: '{key}' type {type(val).__name__}, expected {fl['type']}")
            continue
        av = fl.get("allowedValues")
        if av:
            if isinstance(val, list):
                bad = [x for x in val if x not in av]
                if bad:
                    problems.append(f"{where}: '{key}' items outside allowedValues: {bad}")
            elif val not in av:
                problems.append(f"{where}: '{key}'='{val}' not in allowedValues")
        if key == "features":
            bad = [x for x in val if x not in feature_keys]
            if bad:
                problems.append(f"{where}: features outside list: {bad}")
        if key == "slug" and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", val):
            problems.append(f"{where}: slug '{val}' not lowercase-latin-hyphen")
        if key in ("appStoreRating", "googlePlayRating") and not (1 <= val <= 5):
            problems.append(f"{where}: '{key}'={val} out of 1-5")
    # cross-field consistency
    if rec.get("openSource") is True:
        if not rec.get("license"):
            problems.append(f"{where}: openSource=true without license")
        if not rec.get("sourceUrl"):
            problems.append(f"{where}: openSource=true without sourceUrl")
    if rec.get("license") is not None or rec.get("sourceUrl") is not None:
        if rec.get("openSource") is not True:
            problems.append(f"{where}: license/sourceUrl set but openSource != true")
    if isinstance(rec.get("platforms"), list) and len(rec["platforms"]) == 0:
        problems.append(f"{where}: platforms empty")
    if rec.get("status") == "active" and rec.get("yearLatestRelease") is not None and rec["yearLatestRelease"] < 2024:
        problems.append(f"{where}: status=active but last release {rec['yearLatestRelease']} (old)")

# slug uniqueness across catalog? at least within batch
slugs = [r.get("slug") for r in batch]
dupes = {s for s in slugs if slugs.count(s) > 1}
if dupes:
    problems.append(f"DUPLICATE slugs within batch: {dupes}")

print(f"Records: {len(batch)}")
if problems:
    print(f"PROBLEMS ({len(problems)}):")
    for p in problems:
        print(" -", p)
else:
    print("No schema problems found.")
