# QC validator for batch b003 against schema/criteria.json (controller tool, throwaway)
import json, re, sys

SCHEMA = r"D:\Projects\finance-apps-directory\schema\criteria.json"
DATA = r"D:\Projects\finance-apps-directory\data\apps\batch-b003.json"

with open(SCHEMA, encoding="utf-8") as f:
    schema = json.load(f)
with open(DATA, encoding="utf-8") as f:
    records = json.load(f)

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {x["key"] for x in schema["features"]}
errors = []
warnings = []

def err(rid, msg): errors.append(f"[{rid}] {msg}")
def warn(rid, msg): warnings.append(f"[{rid}] {msg}")

slug_seen = {}
for idx, r in enumerate(records, 1):
    rid = r.get("name") or f"record#{idx}"

    # 1. field presence / nullability / types / enums
    for key, spec in fields.items():
        if key not in r:
            err(rid, f"missing field '{key}'")
            continue
        v = r[key]
        t = spec["type"]
        if v is None:
            if spec.get("required"):
                err(rid, f"required field '{key}' is null")
            continue
        if t in ("string", "text"):
            if not isinstance(v, str):
                err(rid, f"'{key}' expected string, got {type(v).__name__}")
        elif t == "number":
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                err(rid, f"'{key}' expected number, got {type(v).__name__}")
        elif t == "boolean":
            if not isinstance(v, bool):
                err(rid, f"'{key}' expected boolean, got {type(v).__name__}")
        elif t == "enum":
            if not isinstance(v, str):
                err(rid, f"'{key}' expected enum string, got {type(v).__name__}")
            elif v not in spec.get("allowedValues", []):
                err(rid, f"'{key}' = {v!r} not in allowedValues {spec.get('allowedValues')}")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                err(rid, f"'{key}' expected string[], got {type(v).__name__}")
            else:
                for x in v:
                    if "allowedValues" in spec and x not in spec["allowedValues"]:
                        err(rid, f"'{key}' item {x!r} not in allowedValues {spec['allowedValues']}")

    # extra keys not in schema
    for key in r:
        if key not in fields:
            err(rid, f"unknown field '{key}' not in schema")

    # 2. slug format + uniqueness
    slug = r.get("slug")
    if isinstance(slug, str):
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
            err(rid, f"slug '{slug}' does not match ^[a-z0-9]+(-[a-z0-9]+)*$")
        if slug in slug_seen:
            err(rid, f"slug '{slug}' duplicates record '{slug_seen[slug]}'")
        else:
            slug_seen[slug] = rid

    # 3. openSource consistency
    if r.get("openSource") is True:
        if not r.get("license"):
            err(rid, "openSource=true but license is empty")
        if not r.get("sourceUrl"):
            err(rid, "openSource=true but sourceUrl is empty")
    else:
        if r.get("license") not in (None, ""):
            warn(rid, f"openSource={r.get('openSource')} but license={r.get('license')!r} (schema: license only for openSource=true)")
        if r.get("sourceUrl") not in (None, ""):
            warn(rid, f"openSource={r.get('openSource')} but sourceUrl set")

    # 4. platforms
    pl = r.get("platforms")
    if pl == []:
        err(rid, "platforms is empty array")

    # 5. prices: heuristic currency check in priceDetails
    pd = r.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d", pd) and not re.search(r"unknown|contact sales|не публик|не показ|по запросу", pd, re.I):
        if not re.search(r"[$£€₽]|KSh|R\$|руб|₦|zł|CHF|CNY|¥|₩|₹", pd):
            warn(rid, f"priceDetails has digits but no recognized currency: {pd[:80]!r}")

    # 6. ratings sanity
    for k in ("appStoreRating", "googlePlayRating"):
        v = r.get(k)
        if isinstance(v, (int, float)) and not (0 < v <= 5):
            err(rid, f"{k}={v} outside 0..5")
    rc = r.get("ratingsCount")
    if isinstance(rc, (int, float)) and rc < 0:
        err(rid, f"ratingsCount={rc} negative")
    # rating present but count absent is fine (appstore hides it), warn anyway
    if r.get("appStoreRating") is not None and r.get("ratingsCount") is None:
        warn(rid, "appStoreRating set but ratingsCount null")

    # 7. status active vs last release year (if known)
    ylr, yc, st = r.get("yearLatestRelease"), r.get("yearCreated"), r.get("status")
    if isinstance(ylr, int) and st == "active" and ylr < 2024:
        warn(rid, f"status=active but yearLatestRelease={ylr}")
    if isinstance(ylr, int) and isinstance(yc, int) and ylr < yc:
        err(rid, f"yearLatestRelease={ylr} < yearCreated={yc}")

    # 8. audience values: recommended set
    rec_aud = {"физлица", "фрилансеры", "малый бизнес", "средний бизнес", "крупный бизнес", "инвесторы", "бухгалтеры", "студенты", "пары и семьи"}
    for a in r.get("audience") or []:
        if a not in rec_aud:
            warn(rid, f"audience value {a!r} outside recommended set")

    # 9. description language: crude check for latin-heavy descriptions
    for k in ("descriptionShort", "descriptionLong"):
        d = r.get(k)
        if isinstance(d, str) and d:
            # proportion of cyrillic letters
            cyr = len(re.findall(r"[а-яА-ЯёЁ]", d))
            lat = len(re.findall(r"[a-zA-Z]", d))
            if lat > cyr:
                warn(rid, f"{k}: mostly latin text ({lat} latin vs {cyr} cyrillic chars) — может быть не переводом на русский")

    # 10. features subset of features section
    for fx in r.get("features") or []:
        if fx not in feature_keys:
            err(rid, f"features item '{fx}' is not a known feature key")

    # 11. pricingUrl sanity
    pu = r.get("pricingUrl")
    if isinstance(pu, str) and pu:
        if not pu.startswith("http"):
            err(rid, f"pricingUrl '{pu}' is not absolute URL")
        site = r.get("website") or ""
        if site and not pu.startswith(site.rstrip("/").split("//")[-1].split("/")[0]) and (site.split("//")[-1].split("/")[0] not in pu):
            warn(rid, f"pricingUrl {pu} on different domain than website {site}")

print(f"records: {len(records)}")
print(f"\n=== ERRORS ({len(errors)}) ===")
for e in errors: print(e)
print(f"\n=== WARNINGS ({len(warnings)}) ===")
for w in warnings: print(w)

# per-record null-field summary for required=false fields (informational)
print("\n=== null optional fields per record ===")
for r in records:
    nulls = sorted(k for k, v in r.items() if v is None)
    print(f"- {r.get('name')}: {', '.join(nulls) if nulls else '(none)'}")
