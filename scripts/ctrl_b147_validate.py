"""Schema-conformance validator for batch b147 (controller check)."""
import json, re, sys
from pathlib import Path

ROOT = Path(r"D:\Projects\finance-apps-directory")
schema = json.loads((ROOT / "schema" / "criteria.json").read_text(encoding="utf-8"))
batch = json.loads((ROOT / "data" / "apps" / "batch-b147.json").read_text(encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
platform_values = set(fields["platforms"]["allowedValues"])

issues = []
def issue(slug, msg):
    issues.append(f"[{slug}] {msg}")

TYPE_CHECKS = {
    "string": lambda v: isinstance(v, str),
    "text": lambda v: isinstance(v, str),
    "enum": lambda v: isinstance(v, str),
    "boolean": lambda v: isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "string[]": lambda v: isinstance(v, list) and all(isinstance(x, str) for x in v),
}

slugs = set()
for i, rec in enumerate(batch):
    slug = rec.get("slug", f"<index {i}>")
    # field presence / extra fields
    missing = [k for k in fields if k not in rec]
    extra = [k for k in rec if k not in fields]
    if missing: issue(slug, f"missing fields: {missing}")
    if extra: issue(slug, f"extra fields not in schema: {extra}")
    # slug format + uniqueness
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(slug)):
        issue(slug, f"slug format invalid: {slug!r}")
    if slug in slugs: issue(slug, "duplicate slug")
    slugs.add(slug)
    # required fields non-null
    for k, f in fields.items():
        if f.get("required") and rec.get(k) in (None, ""):
            issue(slug, f"required field {k} is null/empty")
        if k not in rec:
            continue
        v = rec[k]
        if v is None:
            continue  # optional nulls allowed
        t = f["type"]
        chk = TYPE_CHECKS[t]
        if not chk(v):
            issue(slug, f"field {k} type {t} violated: {v!r}")
        if t == "enum" and "allowedValues" in f and v not in f["allowedValues"]:
            issue(slug, f"field {k} value {v!r} not in allowedValues {f['allowedValues']}")
        if t == "string[]" and v == []:
            # empty arrays allowed in schema? flag for review
            issue(slug, f"field {k} is empty array (review: allowed but suspicious)")
    # ratings range
    for rk in ("appStoreRating", "googlePlayRating", "ratingsCount"):
        v = rec.get(rk)
        if v is not None and not (isinstance(v, (int, float)) and v > 0):
            issue(slug, f"{rk} must be positive number, got {v!r}")
    for rk in ("appStoreRating", "googlePlayRating"):
        v = rec.get(rk)
        if v is not None and not (1 <= v <= 5):
            issue(slug, f"{rk} out of 1..5 range: {v!r}")
    # features keys
    for fv in rec.get("features") or []:
        if fv not in feature_keys:
            issue(slug, f"feature {fv!r} not in schema features list")
    # platforms values
    for pv in rec.get("platforms") or []:
        if pv not in platform_values:
            issue(slug, f"platform {pv!r} not in allowedValues {sorted(platform_values)}")
    # contradiction: openSource=true without license or sourceUrl
    if rec.get("openSource") is True and not rec.get("sourceUrl"):
        issue(slug, "openSource=true but sourceUrl is null")
    if rec.get("openSource") is True and not rec.get("license"):
        issue(slug, "openSource=true but license is null")
    if rec.get("openSource") is False and (rec.get("license") or rec.get("sourceUrl")):
        issue(slug, "openSource=false but license/sourceUrl set")
    # empty platforms
    if rec.get("platforms") is not None and len(rec.get("platforms") or []) == 0:
        issue(slug, "platforms is empty")
    # priceDetails without currency
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and pd and not re.search(r"[\$€£₽¥]|\bUSD\b|\bEUR\b|\bGBP\b|руб|₸|/мес|/год|по запросу|Contact sales|бесплатно|Free|free|триал|trial", pd):
        issue(slug, f"priceDetails has no currency marker: {pd!r}")
    # status=active but last release >= 2 years old (only checkable when yearLatestRelease present)
    if rec.get("status") == "active" and isinstance(rec.get("yearLatestRelease"), int) and rec["yearLatestRelease"] <= 2024:
        issue(slug, f"status=active but yearLatestRelease={rec['yearLatestRelease']} (<=2024)")
    # year sanity
    yc, yl = rec.get("yearCreated"), rec.get("yearLatestRelease")
    if isinstance(yc, int) and (yc < 1990 or yc > 2026): issue(slug, f"yearCreated suspicious: {yc}")
    if isinstance(yl, int) and (yl < 2000 or yl > 2026): issue(slug, f"yearLatestRelease suspicious: {yl}")
    if isinstance(yc, int) and isinstance(yl, int) and yl < yc: issue(slug, f"yearLatestRelease {yl} < yearCreated {yc}")
    # supportChannels allowedValues
    for sc in rec.get("supportChannels") or []:
        if sc not in {"email","chat","phone","help-center","community","social-media"}:
            issue(slug, f"supportChannel {sc!r} not in allowedValues")

print(f"records: {len(batch)}")
print(f"schema fields: {len(fields)}; feature keys: {len(feature_keys)}")
if issues:
    print(f"\n=== {len(issues)} ISSUE(S) ===")
    for it in issues: print(" -", it)
else:
    print("\nNo schema issues found.")
