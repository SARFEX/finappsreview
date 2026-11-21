import json, re

BASE = r"D:\Projects\finance-apps-directory"
schema = json.load(open(BASE + r"\schema\criteria.json", encoding="utf-8"))
apps = json.load(open(BASE + r"\data\apps\batch-b157.json", encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}

errors, warnings = [], []

def type_ok(val, t):
    if t in ("string", "text"):
        return isinstance(val, str)
    if t == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if t == "boolean":
        return isinstance(val, bool)
    if t == "enum":
        return isinstance(val, str)
    if t == "string[]":
        return isinstance(val, list) and all(isinstance(x, str) for x in val)
    return False

for i, app in enumerate(apps):
    rid = app.get("slug") or app.get("name") or "#%d" % i
    for f in schema["fields"]:
        k = f["key"]
        if k not in app:
            errors.append("%s: MISSING field %s" % (rid, k))
            continue
        v = app[k]
        if v is None:
            if f["required"]:
                errors.append("%s: required field %s is null" % (rid, k))
            continue
        if not type_ok(v, f["type"]):
            errors.append("%s: field %s TYPE mismatch (%s): %r" % (rid, k, type(v).__name__, v))
            continue
        if f["type"] == "enum" and "allowedValues" in f and v not in f["allowedValues"]:
            errors.append("%s: enum %s value %r not allowed" % (rid, k, v))
        if f["type"] == "string[]" and "allowedValues" in f:
            for x in v:
                if x not in f["allowedValues"]:
                    errors.append("%s: %s item %r not allowed" % (rid, k, x))
    for x in (app.get("features") or []):
        if x not in feature_keys:
            errors.append("%s: feature %r not in schema features" % (rid, x))
    if not app.get("platforms"):
        errors.append("%s: platforms EMPTY" % rid)
    if not re.fullmatch(r"[a-z0-9-]+", app.get("slug", "")):
        errors.append("%s: bad slug format" % rid)
    if app.get("openSource") is True:
        if not app.get("license"):
            errors.append("%s: openSource=true WITHOUT license" % rid)
        if not app.get("sourceUrl"):
            errors.append("%s: openSource=true WITHOUT sourceUrl" % rid)
    else:
        if app.get("license") is not None:
            warnings.append("%s: license set but openSource=false" % rid)
        if app.get("sourceUrl") is not None:
            warnings.append("%s: sourceUrl set but openSource=false" % rid)
    yr = app.get("yearLatestRelease")
    if app.get("status") == "active" and yr is not None and yr < 2024:
        warnings.append("%s: status=active but yearLatestRelease=%s" % (rid, yr))
    yc, ylr = app.get("yearCreated"), app.get("yearLatestRelease")
    if yc is not None and ylr is not None and ylr < yc:
        warnings.append("%s: yearLatestRelease %s < yearCreated %s" % (rid, ylr, yc))
    if yc is not None and yc > 2026:
        warnings.append("%s: yearCreated %s in the future" % (rid, yc))
    for price_field in ("priceDetails",):
        pv = app.get(price_field)
        if pv and not re.search(r"[$€₽£]|Бесплатно|бесплатн|не публик|Free|contact", pv):
            warnings.append("%s: %s may lack currency/price info: %r" % (rid, price_field, pv))

slugs = [a.get("slug") for a in apps]
dupes = sorted({s for s in slugs if slugs.count(s) > 1})
if dupes:
    errors.append("duplicate slugs: %s" % dupes)

names = [a.get("name") for a in apps]
print("records:", len(apps))
print("slugs:", ", ".join(slugs))
print("ERRORS:", len(errors))
for e in errors:
    print("  E -", e)
print("WARNINGS:", len(warnings))
for w in warnings:
    print("  W -", w)
