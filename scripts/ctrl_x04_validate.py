# -*- coding: utf-8 -*-
"""Controller schema validation for data/apps/extra-new-batch-x04.json against schema/criteria.json."""
import json, re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\Projects\finance-apps-directory"
SCHEMA = BASE + r"\schema\criteria.json"
BATCH = BASE + r"\data\apps\extra-new-batch-x04.json"

with open(SCHEMA, encoding="utf-8") as f:
    schema = json.load(f)
with open(BATCH, encoding="utf-8") as f:
    batch = json.load(f)

fields = {fd["key"]: fd for fd in schema["fields"]}
feature_keys = {x["key"] for x in schema["features"]}

ENUM_KEYS = {k for k, v in fields.items() if v["type"] == "enum"}
ARRAY_KEYS = {k for k, v in fields.items() if v["type"] == "string[]"}
REQUIRED = {k for k, v in fields.items() if v.get("required")}
CURRENCY_RE = re.compile(r"(\$|€|£|₹|₽|¥|₩|R\$|A\$|C\$|NZ\$|MX\$|US\$|USD|EUR|GBP|INR|RUB|UAH|KZT|BRL|contact sales|по запросу)", re.IGNORECASE)
CYR_RE = re.compile(r"[а-яё]", re.IGNORECASE)

errors, warnings = [], []
for i, rec in enumerate(batch):
    rid = f"[{i}] {rec.get('name', '?')}"
    # 1. extra / missing fields
    for k in rec:
        if k not in fields:
            errors.append(f"{rid}: unknown extra field '{k}'")
    for k in fields:
        if k not in rec:
            sev = errors if k in REQUIRED else warnings
            sev.append(f"{rid}: missing field '{k}' ({'REQUIRED' if k in REQUIRED else 'optional'})")
    # 2. types
    for k, fd in fields.items():
        if k not in rec:
            continue
        v = rec[k]
        t = fd["type"]
        if v is None:
            continue
        if t in ("string", "text") and not isinstance(v, str):
            errors.append(f"{rid}: field '{k}' must be string, got {type(v).__name__}")
        if t == "number" and (isinstance(v, bool) or not isinstance(v, (int, float))):
            errors.append(f"{rid}: field '{k}' must be number, got {type(v).__name__}")
        if t == "boolean" and not isinstance(v, bool):
            errors.append(f"{rid}: field '{k}' must be boolean, got {type(v).__name__}")
        if t == "enum" and v not in fd["allowedValues"]:
            errors.append(f"{rid}: field '{k}' = {v!r} not in allowedValues")
        if t == "string[]":
            if not isinstance(v, list):
                errors.append(f"{rid}: field '{k}' must be array, got {type(v).__name__}")
            elif any(not isinstance(x, str) for x in v):
                errors.append(f"{rid}: field '{k}' has non-string items")
    # 3. enum subsetting (platforms/features/supportChannels) + emptiness
    for k in ARRAY_KEYS:
        if k not in rec or rec[k] is None:
            continue
        vals = rec[k]
        if k == "platforms":
            bad = [x for x in vals if x not in fields[k]["allowedValues"]]
            if bad:
                errors.append(f"{rid}: platforms outside allowedValues: {bad}")
            if not vals:
                errors.append(f"{rid}: platforms is empty")
        if k == "features":
            bad = [x for x in vals if x not in feature_keys]
            if bad:
                errors.append(f"{rid}: features outside schema features list: {bad}")
        if k == "supportChannels":
            bad = [x for x in vals if x not in fields[k]["allowedValues"]]
            if bad:
                errors.append(f"{rid}: supportChannels outside allowedValues: {bad}")
        if k == "audience":
            rec_set = {"физлица", "фрилансеры", "малый бизнес", "средний бизнес", "крупный бизнес",
                       "инвесторы", "бухгалтеры", "студенты", "пары и семьи"}
            bad = [x for x in vals if x not in rec_set]
            if bad:
                warnings.append(f"{rid}: audience outside recommended set: {bad}")
    # 4. openSource consistency
    os_ = rec.get("openSource")
    if os_ is True:
        if not rec.get("license"):
            errors.append(f"{rid}: openSource=true but license empty")
        if not rec.get("sourceUrl"):
            errors.append(f"{rid}: openSource=true but sourceUrl empty")
    if os_ is False:
        if rec.get("license") is not None:
            warnings.append(f"{rid}: openSource=false but license={rec.get('license')!r} (schema: null for closed products)")
        if rec.get("sourceUrl") is not None:
            warnings.append(f"{rid}: openSource=false but sourceUrl={rec.get('sourceUrl')!r} (schema: null for closed products)")
    # 5. priceDetails currency
    pd = rec.get("priceDetails")
    pm = rec.get("pricingModel")
    if isinstance(pd, str) and pd.strip() and pm not in ("free", "unknown") and not CURRENCY_RE.search(pd):
        errors.append(f"{rid}: priceDetails without currency: {pd!r}")
    # 6. slug format
    slug = rec.get("slug")
    if isinstance(slug, str) and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        errors.append(f"{rid}: slug malformed: {slug!r}")
    # 7. status=active vs stale release
    yl = rec.get("yearLatestRelease")
    if rec.get("status") == "active" and isinstance(yl, (int, float)) and yl <= 2024:
        errors.append(f"{rid}: status=active but yearLatestRelease={yl} (older than ~2 years)")
    # 8. ratings range
    for k in ("appStoreRating", "googlePlayRating"):
        v = rec.get(k)
        if isinstance(v, (int, float)) and not (1 <= v <= 5):
            errors.append(f"{rid}: {k}={v} outside 1-5")
    rc = rec.get("ratingsCount")
    if isinstance(rc, (int, float)) and rc < 0:
        errors.append(f"{rid}: ratingsCount negative")
    # 9. descriptions must be Russian (Cyrillic present), non-marketing superlatives check (soft)
    for k in ("descriptionShort", "descriptionLong"):
        v = rec.get(k)
        if isinstance(v, str) and v.strip() and not CYR_RE.search(v):
            warnings.append(f"{rid}: {k} has no Cyrillic — not Russian?")
    # 10. required non-empty (empty string = missing)
    for k in REQUIRED:
        v = rec.get(k)
        if isinstance(v, str) and not v.strip():
            errors.append(f"{rid}: required field '{k}' is empty string")

slugs = [r.get("slug") for r in batch]
dup = {s for s in slugs if slugs.count(s) > 1}
if dup:
    errors.append(f"duplicate slugs in batch: {dup}")

print(f"records: {len(batch)}")
print(f"errors: {len(errors)}")
for e in errors:
    print("  E:", e)
print(f"warnings: {len(warnings)}")
for w in warnings:
    print("  W:", w)
