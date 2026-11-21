"""Validate data/apps/batch-b013.json against schema/criteria.json.

Usage: python -I scripts/validate_b013.py
Exit code 0 always; prints a report. Flags do not modify the file.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
schema = json.loads((ROOT / "schema" / "criteria.json").read_text(encoding="utf-8"))
records = json.loads((ROOT / "data" / "apps" / "batch-b013.json").read_text(encoding="utf-8"))

field_spec = {f["key"]: f for f in schema["fields"]}
features_allowed = {f["key"] for f in schema["features"]}

ENUM_FIELDS = {
    "category", "pricingModel", "status", "userScale",
    "cashflowForecast", "e2eEncryption", "deviceSync", "multiUser",
    "bankSync", "dataExport", "api", "dataMonetization", "dataStorage",
}
ARRAY_FIELDS = {
    "audience", "platforms", "features", "integrations", "languages",
    "regions", "certifications", "supportChannels", "importFormats",
}
NUMBER_FIELDS = {"yearCreated", "yearLatestRelease", "appStoreRating", "googlePlayRating", "ratingsCount"}
STRING_FIELDS = {
    "name", "slug", "website", "descriptionShort", "descriptionLong",
    "priceDetails", "license", "sourceUrl", "developer", "developerCountry",
    "latestVersion", "verificationNotes", "pricingUrl", "minRequirements",
}
BOOL_FIELDS = {"openSource"}

problems = []
slugs = {}


def flag(rec_name, msg):
    problems.append(f"[{rec_name}] {msg}")


for idx, rec in enumerate(records, 1):
    name = rec.get("name", f"<record #{idx}>")

    # missing required fields
    for f in schema["fields"]:
        if f["required"] and (f["key"] not in rec or rec[f["key"]] is None):
            flag(name, f"missing required field: {f['key']}")

    # unknown extra fields
    for key in rec:
        if key not in field_spec:
            flag(name, f"unknown field not in schema: {key}")

    # type checks
    for key in ENUM_FIELDS:
        if key in rec and rec[key] is not None:
            allowed = field_spec[key]["allowedValues"]
            if rec[key] not in allowed:
                flag(name, f"{key}={rec[key]!r} not in allowedValues {allowed}")

    for key in ARRAY_FIELDS:
        if key in rec and rec[key] is not None:
            v = rec[key]
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                flag(name, f"{key} must be string[] (got {type(v).__name__})")
                continue
            allowed = field_spec[key].get("allowedValues")
            if allowed:
                for x in v:
                    if x not in allowed:
                        flag(name, f"{key} item {x!r} not in allowedValues")

    for key in NUMBER_FIELDS:
        if key in rec and rec[key] is not None and not isinstance(rec[key], (int, float)):
            flag(name, f"{key} must be number/null (got {type(rec[key]).__name__})")

    for key in STRING_FIELDS:
        if key in rec and rec[key] is not None and not isinstance(rec[key], str):
            flag(name, f"{key} must be string/null")

    for key in BOOL_FIELDS:
        if key in rec and not isinstance(rec[key], bool):
            flag(name, f"{key} must be boolean")

    # slug rules
    slug = rec.get("slug")
    if isinstance(slug, str):
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
            flag(name, f"slug {slug!r} violates pattern [a-z0-9-]")
        if slug in slugs:
            flag(name, f"duplicate slug {slug!r} (also in {slugs[slug]})")
        slugs[slug] = name

    # openSource consistency
    if rec.get("openSource") is True:
        if not rec.get("license"):
            flag(name, "openSource=true but license empty")
        if not rec.get("sourceUrl"):
            flag(name, "openSource=true but sourceUrl empty")
    elif rec.get("openSource") is False:
        if rec.get("license"):
            flag(name, "license set but openSource=false")
        if rec.get("sourceUrl"):
            flag(name, "sourceUrl set but openSource=false")

    # empty platforms
    if "platforms" in rec and rec["platforms"] is not None and len(rec["platforms"]) == 0:
        flag(name, "platforms is empty")

    # descriptions in Russian (heuristic: contain Cyrillic) and not obviously short
    for key in ("descriptionShort", "descriptionLong"):
        v = rec.get(key)
        if isinstance(v, str):
            if not re.search(r"[а-яёА-ЯЁ]", v):
                flag(name, f"{key} has no Cyrillic (expected Russian text)")
            if len(v) < 40:
                flag(name, f"{key} suspiciously short ({len(v)} chars)")

    # priceDetails currency check (skip if price explicitly 'contact sales'/unknown)
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and len(pd) > 0:
        low = pd.lower()
        has_currency = bool(re.search(r"[$€£₽]|\b(usd|eur|gbp|rub)\b", pd, re.I))
        mentions_free = ("бесплат" in low) or ("free" in low) or ("contact" in low)
        mentions_paid = bool(re.search(r"\d", pd))
        if not (has_currency or mentions_free):
            flag(name, f"priceDetails lacks currency/price tokens: {pd!r}")
        elif mentions_paid and not has_currency and not mentions_free:
            flag(name, f"priceDetails has digits but no currency: {pd!r}")

    # verificationNotes type sanity
    vn = rec.get("verificationNotes")
    if vn is not None and not isinstance(vn, str):
        flag(name, "verificationNotes must be string/null")

print(f"records: {len(records)}")
if problems:
    print(f"PROBLEMS: {len(problems)}")
    for p in problems:
        print(" -", p)
    sys.exit(1)
else:
    print("OK: no schema/type/consistency problems found")
