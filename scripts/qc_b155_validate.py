"""QC validator for batch-b155 against schema/criteria.json. Read-only; prints findings."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\Projects\finance-apps-directory")
schema = json.loads((ROOT / "schema" / "criteria.json").read_text(encoding="utf-8"))
records = json.loads((ROOT / "data" / "apps" / "batch-b155.json").read_text(encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
platform_values = set(fields["platforms"]["allowedValues"])
support_values = set(fields["supportChannels"]["allowedValues"])
audience_recommended = {"физлица", "фрилансеры", "малый бизнес", "средний бизнес",
                        "крупный бизнес", "инвесторы", "бухгалтеры", "студенты", "пары и семьи"}

problems = []

def check(rec, i):
    slug = rec.get("slug", f"<record#{i}>")
    # 1. required fields present
    for key, spec in fields.items():
        if spec.get("required") and (key not in rec or rec[key] is None):
            problems.append(f"{slug}: missing REQUIRED field '{key}'")
    # unknown keys
    for key in rec:
        if key not in fields:
            problems.append(f"{slug}: unknown field '{key}' not in schema")
    # 2. types
    for key, val in rec.items():
        if key not in fields or val is None:
            continue
        t = fields[key]["type"]
        if t in ("string", "text"):
            if not isinstance(val, str) or not val.strip():
                problems.append(f"{slug}: {key} must be non-empty string, got {val!r}")
        elif t == "enum":
            av = fields[key].get("allowedValues")
            if av and val not in av:
                problems.append(f"{slug}: {key}={val!r} not in allowedValues {av}")
        elif t == "boolean":
            if not isinstance(val, bool):
                problems.append(f"{slug}: {key} must be boolean, got {val!r}")
        elif t == "number":
            if not isinstance(val, (int, float)) or isinstance(val, bool):
                problems.append(f"{slug}: {key} must be number, got {val!r}")
            elif key == "appStoreRating" and not (1 <= val <= 5):
                problems.append(f"{slug}: appStoreRating {val} out of 1..5")
            elif key == "googlePlayRating" and not (1 <= val <= 5):
                problems.append(f"{slug}: googlePlayRating {val} out of 1..5")
        elif t == "string[]":
            if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
                problems.append(f"{slug}: {key} must be string[], got {val!r}")
            elif len(val) == 0 and key in ("platforms", "audience"):
                problems.append(f"{slug}: {key} is EMPTY array")
    # 3. domain checks
    if rec.get("slug") and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", rec["slug"]):
        problems.append(f"{slug}: slug not lowercase-latin-hyphen")
    if rec.get("website") and not re.match(r"^https?://", rec["website"]):
        problems.append(f"{slug}: website not a URL: {rec['website']!r}")
    # features in list
    for f in rec.get("features") or []:
        if f not in feature_keys:
            problems.append(f"{slug}: feature {f!r} NOT in schema features list")
    # platforms in allowedValues (already type-checked but re-list explicitly)
    for p in rec.get("platforms") or []:
        if p not in platform_values:
            problems.append(f"{slug}: platform {p!r} not allowed")
    for c in rec.get("supportChannels") or []:
        if c not in support_values:
            problems.append(f"{slug}: supportChannel {c!r} not allowed")
    for a in rec.get("audience") or []:
        if a not in audience_recommended:
            problems.append(f"{slug}: audience {a!r} outside recommended set")
    # 4. contradictions
    if rec.get("openSource") is True:
        if not rec.get("license") and not rec.get("sourceUrl"):
            problems.append(f"{slug}: openSource=true without license AND sourceUrl")
        if rec.get("license") and rec.get("sourceUrl") is None:
            problems.append(f"{slug}: openSource=true with license but sourceUrl=null")
    if rec.get("openSource") is False and (rec.get("license") or rec.get("sourceUrl")):
        problems.append(f"{slug}: openSource=false but license/sourceUrl set")
    # price without currency
    pd = rec.get("priceDetails")
    if pd and isinstance(pd, str):
        has_currency = re.search(r"[$€£₽¥]\s?\d|\d+\s?[$€£₽¥]|\b(USD|EUR|GBP|руб|₽)\b|\b\d+\s?(руб|₽)|%|процент|экономии", pd)
        mentions_free = re.search(r"[Бб]есплат|[Ff]ree|не публик[уо]ет|Request a demo|contact sales", pd)
        if not has_currency and not mentions_free:
            problems.append(f"{slug}: priceDetails has no currency/free marker: {pd!r}")
    # status vs release year
    if rec.get("status") == "active" and isinstance(rec.get("yearLatestRelease"), int) and rec["yearLatestRelease"] <= 2023:
        problems.append(f"{slug}: status=active but yearLatestRelease={rec['yearLatestRelease']}")
    # license filled but closed
    if rec.get("openSource") is False and rec.get("license"):
        problems.append(f"{slug}: license set for closed product")
    # ratings count consistency
    if rec.get("ratingsCount") is not None and rec.get("appStoreRating") is None and rec.get("googlePlayRating") is None:
        problems.append(f"{slug}: ratingsCount set but no rating value")

slugs = set()
for i, rec in enumerate(records):
    if rec.get("slug") in slugs:
        problems.append(f"duplicate slug: {rec.get('slug')}")
    slugs.add(rec.get("slug"))
    check(rec, i)

print(f"records: {len(records)}")
if problems:
    print("PROBLEMS:")
    for p in problems:
        print(" -", p)
else:
    print("no schema problems found")
