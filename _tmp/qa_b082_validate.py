import json, re, sys

SCHEMA = r"D:\Projects\finance-apps-directory\schema\criteria.json"
BATCH = r"D:\Projects\finance-apps-directory\data\apps\batch-b082.json"

with open(SCHEMA, encoding="utf-8") as f:
    schema = json.load(f)
with open(BATCH, encoding="utf-8") as f:
    batch = json.load(f)

field_types = {f["key"]: f for f in schema["fields"]}
feature_keys = {x["key"] for x in schema["features"]}
support_keys = {"email", "chat", "phone", "help-center", "community", "social-media"}
slug_re = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

problems = []
def p(i, key, msg):
    problems.append(f"[{i}:{key}] {msg}")

def check_enum(i, key, val, allowed):
    if val is None:
        return
    if not isinstance(val, str) or val not in allowed:
        p(i, key, f"value {val!r} not in allowedValues")

for i, rec in enumerate(batch, 1):
    rid = rec.get("slug", f"record{i}")
    # missing / extra fields
    missing = [k for k in field_types if k not in rec]
    extra = [k for k in rec if k not in field_types]
    for k in missing:
        p(i, rid, f"missing required-by-schema field {k!r}")
    for k in extra:
        p(i, rid, f"unknown extra field {k!r}")
    for k, spec in field_types.items():
        if k not in rec:
            continue
        v = rec[k]
        t = spec["type"]
        req = spec.get("required", False)
        if req and (v is None or v == "" or v == []):
            p(i, k, f"required field is empty/None")
            continue
        if v is None:
            continue
        if t == "string":
            if not isinstance(v, str) or not v.strip():
                p(i, k, f"expected non-empty string, got {v!r}")
        elif t == "text":
            if not isinstance(v, str) or not v.strip():
                p(i, k, f"expected non-empty text, got {v!r}")
        elif t == "number":
            if not isinstance(v, (int, float)) or isinstance(v, bool):
                p(i, k, f"expected number, got {v!r}")
        elif t == "boolean":
            if not isinstance(v, bool):
                p(i, k, f"expected boolean, got {v!r}")
        elif t == "enum":
            check_enum(i, k, v, spec["allowedValues"])
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) and x.strip() for x in v):
                p(i, k, f"expected string[] of non-empty strings, got {v!r}")
    # slug format + uniqueness handled below
    if "slug" in rec and rec["slug"] is not None and not slug_re.match(rec["slug"]):
        p(i, "slug", f"slug {rec['slug']!r} violates a-z0-9 and hyphens rule")
    # platforms allowed values + non-empty
    if "platforms" in rec:
        pl = rec["platforms"]
        if pl is not None:
            if not pl:
                p(i, "platforms", "empty platforms list")
            for x in pl:
                if x not in field_types["platforms"]["allowedValues"]:
                    p(i, "platforms", f"platform {x!r} not in allowedValues")
    # features allowed keys
    if rec.get("features"):
        for x in rec["features"]:
            if x not in feature_keys:
                p(i, "features", f"feature {x!r} not in schema features list")
    # openSource consistency
    if rec.get("openSource") is True:
        if not rec.get("license"):
            p(i, "license", "openSource=true but license empty")
        if not rec.get("sourceUrl"):
            p(i, "sourceUrl", "openSource=true but sourceUrl empty")
    else:
        if rec.get("license") not in (None, ""):
            p(i, "license", f"openSource is not true but license={rec.get('license')!r}")
        if rec.get("sourceUrl") not in (None, ""):
            p(i, "sourceUrl", f"openSource is not true but sourceUrl={rec.get('sourceUrl')!r}")
    # supportChannels allowed
    if rec.get("supportChannels"):
        for x in rec["supportChannels"]:
            if x not in support_keys:
                p(i, "supportChannels", f"channel {x!r} not in recommended set {sorted(support_keys)}")
    # status sanity: active but yearLatestRelease very old (>2y back)
    ylr = rec.get("yearLatestRelease")
    if rec.get("status") == "active" and isinstance(ylr, (int, float)) and ylr <= 2023:
        p(i, "status", f"status=active but yearLatestRelease={ylr}")
    # price currency hint: priceDetails mentions digits but no currency symbol/code
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d", pd) and not re.search(r"[$€₽₫฿₱₨৳]|USD|EUR|BDT|PKR|EGP|PHP|AED|THB|MYR|NGN|комисси|tariff|тариф|по запросу|бесплатно", pd, re.I):
        p(i, "priceDetails", f"numbers but no currency marker: {pd!r}")

slugs = [r.get("slug") for r in batch]
dup = {s for s in slugs if slugs.count(s) > 1}
if dup:
    problems.append(f"duplicate slugs: {dup}")

print(f"records: {len(batch)}")
print(f"problems: {len(problems)}")
for x in problems:
    print(" -", x)
