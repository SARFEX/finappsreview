# -*- coding: utf-8 -*-
"""Mechanical schema validation for batch-b061.json against schema/criteria.json."""
import json, re, os, sys

BASE = r"D:\Projects\finance-apps-directory"
schema = json.load(open(os.path.join(BASE, "schema", "criteria.json"), encoding="utf-8"))
data = json.load(open(os.path.join(BASE, "data", "apps", "batch-b061.json"), encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
required = [f["key"] for f in schema["fields"] if f.get("required")]
issues = []
warnings = []

CURR = re.compile(r'(\$|₽|€|£|USD|EUR|GBP|руб|₸|₴|C\$|A\$)')
MIXED = re.compile(r'\w*[а-яА-ЯёЁ][a-zA-Z]\w*|\w*[a-zA-Z][а-яА-ЯёЁ]\w*')

for i, rec in enumerate(data):
    rid = rec.get("slug") or f"record#{i}"
    for k in required:
        if k not in rec or rec[k] is None or rec[k] == "":
            issues.append(f"{rid}: REQUIRED missing/empty/null: {k}")
    for k, v in rec.items():
        if k not in fields:
            issues.append(f"{rid}: UNKNOWN field: {k}")
            continue
        fd = fields[k]
        t = fd["type"]
        if v is None:
            continue
        if t in ("string", "text"):
            if not isinstance(v, str):
                issues.append(f"{rid}: {k}: not a string ({type(v).__name__})")
        elif t == "number":
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                issues.append(f"{rid}: {k}: not a number ({type(v).__name__})")
        elif t == "boolean":
            if not isinstance(v, bool):
                issues.append(f"{rid}: {k}: not a boolean ({type(v).__name__})")
        elif t == "enum":
            if v not in fd["allowedValues"]:
                issues.append(f"{rid}: {k}: value '{v}' not in allowedValues")
        elif t == "string[]":
            if not isinstance(v, list):
                issues.append(f"{rid}: {k}: not a list ({type(v).__name__})")
            else:
                for x in v:
                    if not isinstance(x, str):
                        issues.append(f"{rid}: {k}: non-string item {x!r}")
                if fd.get("allowedValues"):
                    for x in v:
                        if x not in fd["allowedValues"]:
                            issues.append(f"{rid}: {k}: item '{x}' not in allowedValues")
                if len(v) != len(set(v)):
                    issues.append(f"{rid}: {k}: duplicate items")

    feats = rec.get("features") or []
    for x in feats:
        if not isinstance(x, str) or x not in feature_keys:
            issues.append(f"{rid}: features: '{x}' not in schema features list")

    if rec.get("openSource") is True:
        if not rec.get("license"):
            issues.append(f"{rid}: openSource=true but license empty")
        if not rec.get("sourceUrl"):
            issues.append(f"{rid}: openSource=true but sourceUrl empty")
    else:
        if rec.get("license") is not None:
            issues.append(f"{rid}: openSource!=true but license set: {rec.get('license')!r}")
        if rec.get("sourceUrl") is not None:
            issues.append(f"{rid}: openSource!=true but sourceUrl set")

    pl = rec.get("platforms")
    if isinstance(pl, list) and not pl:
        issues.append(f"{rid}: platforms is empty")

    sl = rec.get("slug")
    if sl and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", sl):
        issues.append(f"{rid}: slug bad format: '{sl}'")

    if rec.get("status") == "active" and isinstance(rec.get("yearLatestRelease"), int) and rec["yearLatestRelease"] <= 2024:
        warnings.append(f"{rid}: status=active but yearLatestRelease={rec['yearLatestRelease']} (>=2 years back, check discontinued/active)")

    pd = rec.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d", pd) and not CURR.search(pd):
        warnings.append(f"{rid}: priceDetails has digits but no currency: '{pd}'")

    for rk in ("appStoreRating", "googlePlayRating"):
        rv = rec.get(rk)
        if isinstance(rv, (int, float)) and not (1 <= rv <= 5):
            issues.append(f"{rid}: {rk} out of 1..5: {rv}")
    rc = rec.get("ratingsCount")
    if isinstance(rc, (int, float)) and rc < 0:
        issues.append(f"{rid}: ratingsCount negative")
    for yk in ("yearCreated", "yearLatestRelease"):
        yv = rec.get(yk)
        if isinstance(yv, (int, float)) and not (1990 <= yv <= 2026):
            issues.append(f"{rid}: {yk} out of plausible range: {yv}")

    for dk in ("descriptionShort", "descriptionLong"):
        dv = rec.get(dk)
        if isinstance(dv, str):
            hits = MIXED.findall(dv.replace("App Store", "").replace("Google Play", "").replace("ETF", "").replace("ETFs", ""))
            if hits:
                warnings.append(f"{rid}: {dk}: mixed Cyrillic/Latin tokens: {hits[:5]}")

    web = rec.get("website")
    if isinstance(web, str) and not re.match(r"^https?://", web):
        issues.append(f"{rid}: website not a URL: '{web}'")
    purl = rec.get("pricingUrl")
    if isinstance(purl, str) and not re.match(r"^https?://", purl):
        issues.append(f"{rid}: pricingUrl not a URL: '{purl}'")

slugs = [r.get("slug") for r in data]
dups = sorted({s for s in slugs if slugs.count(s) > 1})
if dups:
    issues.append(f"DUPLICATE slugs: {dups}")

print(f"records: {len(data)}")
print(f"schema-issues: {len(issues)}")
for x in issues:
    print("  ISSUE -", x)
print(f"warnings: {len(warnings)}")
for x in warnings:
    print("  WARN  -", x)
