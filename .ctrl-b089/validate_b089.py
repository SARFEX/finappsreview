# Validator for batch-b089 against schema/criteria.json
# Run with: python -I .ctrl-b089/validate_b089.py
import json, re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = r"D:\Projects\finance-apps-directory"
with open(BASE + r"\schema\criteria.json", encoding="utf-8") as f:
    schema = json.load(f)
with open(BASE + r"\data\apps\batch-b089.json", encoding="utf-8") as f:
    batch = json.load(f)

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
platform_allowed = set(fields["platforms"]["allowedValues"])
support_allowed = set(fields["supportChannels"]["allowedValues"])

issues = []
slug_seen = {}

def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)

for i, rec in enumerate(batch):
    rid = rec.get("name", f"#{i}")
    # 1. missing fields
    for k, spec in fields.items():
        if k not in rec:
            issues.append(f"[{rid}] missing field: {k}")
        else:
            v = rec[k]
            if v is None:
                if spec.get("required"):
                    issues.append(f"[{rid}] required field is null: {k}")
                continue
            t = spec["type"]
            if t == "string" and not isinstance(v, str):
                issues.append(f"[{rid}] {k}: expected string, got {type(v).__name__} ({v!r})")
            elif t == "text" and not isinstance(v, str):
                issues.append(f"[{rid}] {k}: expected text(string), got {type(v).__name__}")
            elif t == "number" and not is_num(v):
                issues.append(f"[{rid}] {k}: expected number, got {type(v).__name__} ({v!r})")
            elif t == "boolean" and not isinstance(v, bool):
                issues.append(f"[{rid}] {k}: expected boolean, got {type(v).__name__} ({v!r})")
            elif t == "enum" and v not in spec["allowedValues"]:
                issues.append(f"[{rid}] {k}: value {v!r} not in allowedValues")
            elif t in ("string[]",):
                if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                    issues.append(f"[{rid}] {k}: expected string[], got {v!r}")
            # extra keys check
    extra = set(rec) - set(fields)
    for k in extra:
        issues.append(f"[{rid}] extra field not in schema: {k}")

    # 2. slug format
    slug = rec.get("slug")
    if isinstance(slug, str):
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
            issues.append(f"[{rid}] slug {slug!r} violates format a-z0-9 with hyphens")
        if slug in slug_seen:
            issues.append(f"[{rid}] duplicate slug {slug!r} (also in {slug_seen[slug]})")
        slug_seen[slug] = rid

    # 3. openSource consistency
    os_ = rec.get("openSource")
    if os_ is True:
        if not rec.get("license"):
            issues.append(f"[{rid}] openSource=true without license")
        if not rec.get("sourceUrl"):
            issues.append(f"[{rid}] openSource=true without sourceUrl")
    else:
        for k in ("license", "sourceUrl"):
            if rec.get(k) is not None:
                issues.append(f"[{rid}] {k} filled but openSource={os_}")

    # 4. platforms
    pl = rec.get("platforms")
    if pl == []:
        issues.append(f"[{rid}] platforms is empty")
    if isinstance(pl, list):
        bad = [p for p in pl if p not in platform_allowed]
        if bad:
            issues.append(f"[{rid}] platforms outside allowedValues: {bad}")

    # 5. features subset
    ft = rec.get("features")
    if isinstance(ft, list):
        bad = [x for x in ft if x not in feature_keys]
        if bad:
            issues.append(f"[{rid}] features outside schema list: {bad}")

    # 6. supportChannels subset
    sc = rec.get("supportChannels")
    if isinstance(sc, list):
        bad = [x for x in sc if x not in support_allowed]
        if bad:
            issues.append(f"[{rid}] supportChannels outside allowedValues: {bad}")

    # 7. priceDetails currency presence
    pd_ = rec.get("priceDetails")
    if isinstance(pd_, str) and pd_ and not re.search(r"[\$€£₽¥]\s?|USD|EUR|RUB|руб|₽|\b(USD|EUR)\b|\$|€", pd_):
        issues.append(f"[{rid}] priceDetails without visible currency: {pd_[:80]!r}")

    # 8. status vs yearLatestRelease (heuristic flag only)
    if rec.get("status") == "active" and is_num(rec.get("yearLatestRelease")) and rec["yearLatestRelease"] < 2024:
        issues.append(f"[{rid}] status=active but yearLatestRelease={rec['yearLatestRelease']} (<2024)")

    # 9. ratings ranges
    for k in ("appStoreRating", "googlePlayRating"):
        v = rec.get(k)
        if is_num(v) and not (1 <= v <= 5):
            issues.append(f"[{rid}] {k}={v} out of 1-5")
    # 10. years sanity
    for k in ("yearCreated", "yearLatestRelease"):
        v = rec.get(k)
        if is_num(v) and not (1990 <= v <= 2026):
            issues.append(f"[{rid}] {k}={v} out of plausible range 1990-2026")
    # 11. verificationNotes currently set (should be null before controller pass)
    # no check needed, informational

print(f"Records in batch: {len(batch)}")
print(f"Issues found: {len(issues)}")
for x in issues:
    print(" -", x)
