import json, re, sys

schema = json.load(open(r"D:\Projects\finance-apps-directory\schema\criteria.json", encoding="utf-8"))
batch = json.load(open(r"D:\Projects\finance-apps-directory\data\apps\batch-b153.json", encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
support_keys = {"email","chat","phone","help-center","community","social-media"}

errors = []
warnings = []

def check_record(i, rec):
    slug = rec.get("slug", f"#{i}")
    # missing required fields
    for k, f in fields.items():
        if f.get("required") and (k not in rec or rec[k] is None):
            errors.append(f"[{slug}] missing required field: {k}")
    # type checks
    def type_ok(v, t):
        if t == "string" or t == "text": return isinstance(v, str)
        if t == "number": return isinstance(v, (int, float)) and not isinstance(v, bool)
        if t == "boolean": return isinstance(v, bool)
        if t == "enum": return isinstance(v, str)
        if t == "string[]": return isinstance(v, list) and all(isinstance(x, str) for x in v)
        return True
    for k, f in fields.items():
        if k in rec and rec[k] is not None:
            if not type_ok(rec[k], f["type"]):
                errors.append(f"[{slug}] type mismatch {k}: expected {f['type']}, got {type(rec[k]).__name__} = {rec[k]!r}")
            if f["type"] == "enum" and "allowedValues" in f and rec[k] not in f["allowedValues"]:
                errors.append(f"[{slug}] enum {k} invalid: {rec[k]!r}")
            if f["type"] == "string[]" and k == "features":
                bad = [x for x in rec[k] if x not in feature_keys]
                if bad: errors.append(f"[{slug}] features outside list: {bad}")
            if k == "supportChannels":
                bad = [x for x in rec[k] if x not in support_keys]
                if bad: errors.append(f"[{slug}] supportChannels outside list: {bad}")
    # slug format
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", rec.get("slug","")):
        errors.append(f"[{slug}] slug format bad: {rec.get('slug')!r}")
    # openSource consistency
    if rec.get("openSource") is True:
        if not rec.get("license"): errors.append(f"[{slug}] openSource=true but no license")
        if not rec.get("sourceUrl"): errors.append(f"[{slug}] openSource=true but no sourceUrl")
    else:
        if rec.get("license") is not None: errors.append(f"[{slug}] openSource!=true but license set: {rec['license']!r}")
        if rec.get("sourceUrl") is not None: errors.append(f"[{slug}] openSource!=true but sourceUrl set: {rec['sourceUrl']!r}")
    # platforms empty
    if "platforms" in rec and not rec["platforms"]:
        errors.append(f"[{slug}] platforms empty")
    # status active vs stale
    yl = rec.get("yearLatestRelease")
    if rec.get("status") == "active" and isinstance(yl, int) and yl <= 2024:
        errors.append(f"[{slug}] status=active but yearLatestRelease={yl} (old)")
    # priceDetails currency check: digits present but no currency symbol/code
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d", pd):
        if not re.search(r"[$€£¥₽฿₫₴₸₹]|R\$|AU\$|US\$|Rp\s|IDR|USD|EUR|GBP|AUD|NZD|THB|VND|CNY|JPY|₩|₺|CHF|CAD|SGD|HKD|₦|KSh|Kč|zł|RON|BGN|руб|коп|₫", pd):
            errors.append(f"[{slug}] priceDetails has digits but no currency: {pd!r}")
    # audience/platforms duplicates
    for arrk in ("audience","platforms","features","languages","regions","integrations","certifications","importFormats","supportChannels"):
        v = rec.get(arrk)
        if isinstance(v, list):
            dups = {x for x in v if v.count(x) > 1}
            if dups: warnings.append(f"[{slug}] duplicates in {arrk}: {dups}")
    # extra fields not in schema
    known = set(fields) 
    extra = [k for k in rec if k not in known]
    if extra: errors.append(f"[{slug}] unknown fields: {extra}")
    # rating ranges
    for rk in ("appStoreRating","googlePlayRating"):
        v = rec.get(rk)
        if isinstance(v,(int,float)) and not (0 < v <= 5):
            errors.append(f"[{slug}] {rk} out of 1-5: {v}")
    # ratingsCount without any rating
    if isinstance(rec.get("ratingsCount"), (int,float)) and rec.get("appStoreRating") is None and rec.get("googlePlayRating") is None:
        warnings.append(f"[{slug}] ratingsCount={rec['ratingsCount']} but both ratings null")

for i, rec in enumerate(batch):
    check_record(i, rec)

# slug uniqueness across catalog dir
import os, glob
all_slugs = {}
for p in glob.glob(r"D:\Projects\finance-apps-directory\data\apps\batch-*.json"):
    try:
        data = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        continue
    if isinstance(data, list):
        for r in data:
            if isinstance(r, dict) and "slug" in r:
                all_slugs.setdefault(r["slug"], []).append(os.path.basename(p))
for s, ps in all_slugs.items():
    if len(ps) > 1 and "batch-b153.json" in ps:
        errors.append(f"slug '{s}' duplicated in: {ps}")

print(f"records: {len(batch)}")
print(f"ERRORS ({len(errors)}):")
for e in errors: print("  " + e)
print(f"WARNINGS ({len(warnings)}):")
for w in warnings: print("  " + w)
