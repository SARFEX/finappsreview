import json, re, sys

SCHEMA = r"D:\Projects\finance-apps-directory\schema\criteria.json"
BATCH = r"D:\Projects\finance-apps-directory\data\apps\batch-b160.json"

schema = json.load(open(SCHEMA, encoding="utf-8"))
batch = json.load(open(BATCH, encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
field_keys = [f["key"] for f in schema["fields"]]
feature_keys = {f["key"] for f in schema["features"]}
platform_allowed = set(fields["platforms"]["allowedValues"])
sc_allowed = set(fields["supportChannels"]["allowedValues"])

def type_ok(f, v):
    t = f["type"]
    if t in ("string", "text"): return isinstance(v, str)
    if t == "number": return isinstance(v, (int, float)) and not isinstance(v, bool)
    if t == "boolean": return isinstance(v, bool)
    if t == "enum":
        av = f.get("allowedValues")
        return v in av if av else isinstance(v, str)
    if t == "string[]":
        return isinstance(v, list) and all(isinstance(x, str) for x in v)
    return True

issues = []
slugs = set()
for i, rec in enumerate(batch):
    rid = rec.get("slug") or f"record#{i}"
    missing = [k for k in field_keys if k not in rec]
    extra = [k for k in rec if k not in field_keys]
    if missing: issues.append(f"{rid}: MISSING fields {missing}")
    if extra: issues.append(f"{rid}: EXTRA fields {extra}")
    for k in field_keys:
        if k not in rec: continue
        f, v = fields[k], rec[k]
        if f.get("required") and (v is None or v == ""):
            issues.append(f"{rid}.{k}: REQUIRED but empty/null")
        if v is not None and not type_ok(f, v):
            issues.append(f"{rid}.{k}: bad type/allowedValue: {v!r}")
    slug = rec.get("slug", "")
    if not re.fullmatch(r"[a-z0-9-]+", slug):
        issues.append(f"{rid}: bad slug format {slug!r}")
    if slug in slugs: issues.append(f"{rid}: DUPLICATE slug")
    slugs.add(slug)
    if rec.get("openSource") is True and not rec.get("license") and not rec.get("sourceUrl"):
        issues.append(f"{rid}: openSource=true WITHOUT license/sourceUrl")
    if rec.get("openSource") is False and (rec.get("license") or rec.get("sourceUrl")):
        issues.append(f"{rid}: openSource=false but license/sourceUrl set")
    plats = rec.get("platforms")
    if plats is not None and len(plats) == 0:
        issues.append(f"{rid}: EMPTY platforms")
    bad_plat = [p for p in plats or [] if p not in platform_allowed]
    if bad_plat: issues.append(f"{rid}: platforms OUTSIDE allowed: {bad_plat}")
    bad_f = [x for x in rec.get("features") or [] if x not in feature_keys]
    if bad_f: issues.append(f"{rid}: features OUTSIDE list: {bad_f}")
    bad_sc = [x for x in rec.get("supportChannels") or [] if x not in sc_allowed]
    if bad_sc: issues.append(f"{rid}: supportChannels OUTSIDE allowed: {bad_sc}")
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d", pd):
        if not re.search(r"[$€£₽]|\bUSD\b|\bEUR\b|доллар|рубл|евро", pd):
            issues.append(f"{rid}: priceDetails digits WITHOUT currency: {pd[:70]}")
    w = rec.get("website")
    if isinstance(w, str) and not w.startswith(("http://", "https://")):
        issues.append(f"{rid}: website not absolute URL: {w}")
    pu = rec.get("pricingUrl")
    if isinstance(pu, str) and not pu.startswith(("http://", "https://")):
        issues.append(f"{rid}: pricingUrl not absolute URL: {pu}")
    su = rec.get("sourceUrl")
    if isinstance(su, str) and not su.startswith(("http://", "https://")):
        issues.append(f"{rid}: sourceUrl not absolute URL: {su}")
    # status sanity: discontinued claims
    st = rec.get("status")
    if st == "active" and isinstance(rec.get("name"), str) and rec.get("yearLatestRelease") and rec["yearLatestRelease"] <= 2023:
        issues.append(f"{rid}: status=active but yearLatestRelease={rec['yearLatestRelease']}")

print(f"records: {len(batch)}")
print(f"issues: {len(issues)}")
for s in issues: print(" -", s)
