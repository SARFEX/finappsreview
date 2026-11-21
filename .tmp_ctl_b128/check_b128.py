"""Validator for batch-b128.json against schema/criteria.json.
Run: python -I check_b128.py <schema.json> <batch.json>
Prints per-record problems; exit code 1 if any problem found.
"""
import json
import re
import sys


def main(schema_path, batch_path):
    with open(schema_path, encoding="utf-8") as f:
        schema = json.load(f)
    with open(batch_path, encoding="utf-8") as f:
        batch = json.load(f)

    fields = {fd["key"]: fd for fd in schema["fields"]}
    feature_keys = {ft["key"] for ft in schema["features"]}
    problems = []

    def p(idx, slug, msg):
        problems.append(f"[{idx}] {slug}: {msg}")

    slugs = []
    for i, rec in enumerate(batch, 1):
        slug = rec.get("slug", f"<no-slug idx{i}>")
        slugs.append(slug)

        # missing / extra fields
        for key in fields:
            if key not in rec:
                p(i, slug, f"missing field '{key}'")
        for key in rec:
            if key not in fields:
                p(i, slug, f"extra field '{key}' not in schema")

        for key, fd in fields.items():
            if key not in rec:
                continue
            val = rec[key]
            typ = fd["type"]
            if val is None:
                if fd.get("required"):
                    p(i, slug, f"required field '{key}' is null")
                continue
            if typ in ("string", "text"):
                if not isinstance(val, str):
                    p(i, slug, f"'{key}' must be string, got {type(val).__name__}")
                elif typ == "string" and not val.strip():
                    p(i, slug, f"'{key}' is empty string")
            elif typ == "enum":
                if val not in fd["allowedValues"]:
                    p(i, slug, f"'{key}'='{val}' not in allowedValues {fd['allowedValues']}")
            elif typ == "boolean":
                if not isinstance(val, bool):
                    p(i, slug, f"'{key}' must be boolean, got {type(val).__name__}")
            elif typ == "number":
                if isinstance(val, bool) or not isinstance(val, (int, float)):
                    p(i, slug, f"'{key}' must be number, got {type(val).__name__}")
            elif typ == "string[]":
                if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
                    p(i, slug, f"'{key}' must be string[]")
                    continue
                if key == "platforms" and len(val) == 0:
                    p(i, slug, "platforms is empty")
                if key == "platforms":
                    bad = [x for x in val if x not in fields["platforms"]["allowedValues"]]
                    if bad:
                        p(i, slug, f"platforms bad values: {bad}")
                if key == "supportChannels":
                    bad = [x for x in val if x not in fields["supportChannels"]["allowedValues"]]
                    if bad:
                        p(i, slug, f"supportChannels bad values: {bad}")
                if key == "features":
                    bad = [x for x in val if x not in feature_keys]
                    if bad:
                        p(i, slug, f"features not in schema feature list: {bad}")
                if len(val) != len(set(val)):
                    p(i, slug, f"'{key}' has duplicates")

        # cross-field rules
        if rec.get("openSource") is True and not rec.get("license"):
            p(i, slug, "openSource=true without license")
        if rec.get("openSource") is True and not rec.get("sourceUrl"):
            p(i, slug, "openSource=true without sourceUrl")
        if rec.get("openSource") is not True and (rec.get("license") or rec.get("sourceUrl")):
            p(i, slug, "license/sourceUrl filled but openSource is not true")

        pd = rec.get("priceDetails")
        if pd:
            has_currency = re.search(r"[€$₽¥£]|\bCHF\b|\bUSD\b|\bEUR\b|₣", pd)
            no_price = re.search(r"по запросу|не публик|contact|бесплатно|0 %|0%", pd, re.I)
            if not has_currency and not no_price:
                p(i, slug, f"priceDetails without currency: {pd!r}")

        for rkey in ("appStoreRating", "googlePlayRating"):
            v = rec.get(rkey)
            if v is not None and not (1 <= v <= 5):
                p(i, slug, f"{rkey}={v} out of 1..5")

        yc = rec.get("yearCreated")
        if yc is not None and not (1980 <= yc <= 2026):
            p(i, slug, f"yearCreated={yc} implausible")
        ylr = rec.get("yearLatestRelease")
        if ylr is not None and not (2000 <= ylr <= 2026):
            p(i, slug, f"yearLatestRelease={ylr} implausible")
        if rec.get("status") == "discontinued" and rec.get("yearLatestRelease") and rec["yearLatestRelease"] >= 2025:
            p(i, slug, "status=discontinued but yearLatestRelease >= 2025 (check)")

    dupes = {s for s in slugs if slugs.count(s) > 1}
    for d in dupes:
        problems.append(f"duplicate slug: {d}")

    if problems:
        print(f"PROBLEMS ({len(problems)}):")
        for x in problems:
            print(" -", x)
        sys.exit(1)
    print(f"OK: {len(batch)} records, all schema checks passed")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
