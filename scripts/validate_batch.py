"""Schema validator for finance-apps-directory batches.

Usage: python -I scripts/validate_batch.py schema/criteria.json data/apps/batch-b054.json
Reads only the two files passed as arguments. Prints ERRORS/WARNINGS and exit code 1 on errors.
"""
import json
import re
import sys

schema_path, batch_path = sys.argv[1], sys.argv[2]

with open(schema_path, encoding="utf-8") as f:
    schema = json.load(f)
with open(batch_path, encoding="utf-8") as f:
    batch = json.load(f)

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {x["key"] for x in schema["features"]}
required = [k for k, f in fields.items() if f.get("required")]

errors = []
warnings = []

def err(msg):
    errors.append(msg)

def warn(msg):
    warnings.append(msg)

slugs_seen = {}
for rec in batch:
    rid = rec.get("slug") or rec.get("name") or "<no-slug>"

    # required fields present and non-empty
    for k in required:
        v = rec.get(k)
        if v is None or v == "" or v == []:
            err(f"{rid}: required field '{k}' missing/empty")

    for k, v in rec.items():
        fdef = fields.get(k)
        if fdef is None:
            warn(f"{rid}: field '{k}' not defined in schema")
            continue
        if v is None:
            continue
        t = fdef["type"]
        if t in ("string", "text"):
            if not isinstance(v, str):
                err(f"{rid}: '{k}' expected string, got {type(v).__name__}")
        elif t == "number":
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                err(f"{rid}: '{k}' expected number, got {type(v).__name__}")
        elif t == "boolean":
            if not isinstance(v, bool):
                err(f"{rid}: '{k}' expected boolean, got {type(v).__name__}")
        elif t in ("string[]",):
            if not isinstance(v, list):
                err(f"{rid}: '{k}' expected string[], got {type(v).__name__}")
            else:
                for el in v:
                    if not isinstance(el, str):
                        err(f"{rid}: '{k}' contains non-string element {el!r}")
                av = fdef.get("allowedValues")
                if av:
                    for el in v:
                        if el not in av:
                            err(f"{rid}: '{k}' value {el!r} not in allowedValues")
        if "allowedValues" in fdef and t not in ("string[]",):
            if v not in fdef["allowedValues"]:
                err(f"{rid}: '{k}' value {v!r} not in allowedValues")

    # slug format + uniqueness
    slug = rec.get("slug")
    if isinstance(slug, str):
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            err(f"{rid}: slug '{slug}' does not match lowercase-latin-dash pattern")
        if slug in slugs_seen:
            err(f"{rid}: duplicate slug '{slug}' (also in {slugs_seen[slug]})")
        slugs_seen[slug] = rid

    # openSource consistency
    if rec.get("openSource") is True:
        if not rec.get("license"):
            err(f"{rid}: openSource=true but license empty")
        if not rec.get("sourceUrl"):
            err(f"{rid}: openSource=true but sourceUrl empty")
    if rec.get("license") and rec.get("openSource") is not True:
        err(f"{rid}: license set but openSource is not true")
    if rec.get("sourceUrl") and rec.get("openSource") is not True:
        err(f"{rid}: sourceUrl set but openSource is not true")

    # platforms non-empty
    plats = rec.get("platforms")
    if plats is not None and plats == []:
        err(f"{rid}: platforms is empty array")

    # features subset of schema features
    feats = rec.get("features")
    if isinstance(feats, list):
        for el in feats:
            if el not in feature_keys:
                err(f"{rid}: features value {el!r} not in schema feature keys")

    # priceDetails must mention a currency if present
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and pd and not re.search(r"[$€£₽]|USD|EUR|GBP|RUB|руб|₹|contact", pd, re.I):
        warn(f"{rid}: priceDetails has no currency marker: {pd[:60]!r}")

    # languages: elements should look like language names, not sentences
    langs = rec.get("languages")
    if isinstance(langs, list):
        for el in langs:
            if isinstance(el, str) and (len(el) > 25 or el.count(" ") > 2):
                warn(f"{rid}: languages element looks like a note, not a language: {el!r}")

    # audience recommended set
    aud = rec.get("audience")
    rec_set = {"физлица", "фрилансеры", "малый бизнес", "средний бизнес", "крупный бизнес",
               "инвесторы", "бухгалтеры", "студенты", "пары и семьи"}
    if isinstance(aud, list):
        for el in aud:
            if el not in rec_set:
                warn(f"{rid}: audience value {el!r} outside recommended set")

    # year sanity
    for yk in ("yearCreated", "yearLatestRelease"):
        yv = rec.get(yk)
        if isinstance(yv, (int, float)) and not (1990 <= yv <= 2027):
            warn(f"{rid}: {yk}={yv} looks implausible")

print(f"records: {len(batch)}")
print(f"ERRORS: {len(errors)}")
for e in errors:
    print("  E:", e)
print(f"WARNINGS: {len(warnings)}")
for w in warnings:
    print("  W:", w)
sys.exit(1 if errors else 0)
