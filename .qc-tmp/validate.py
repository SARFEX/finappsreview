import json, re, sys

schema_path = r"D:\Projects\finance-apps-directory\schema\criteria.json"
batch_path = r"D:\Projects\finance-apps-directory\data\apps\extra-new-batch-x05.json"

with open(schema_path, encoding="utf-8") as f:
    schema = json.load(f)
with open(batch_path, encoding="utf-8") as f:
    batch = json.load(f)

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
issues = []

CURR = re.compile(r"[$€£₽₺¥]|USD|EUR|RUB|TRY|GBP|UAH|KZT")

for i, rec in enumerate(batch):
    rid = rec.get("slug", f"#{i}")
    for k, f in fields.items():
        if f.get("required") and rec.get(k) is None:
            issues.append(f"{rid}: missing required field {k}")
    for k in rec:
        if k not in fields:
            issues.append(f"{rid}: unknown field {k}")
    for k, f in fields.items():
        v = rec.get(k)
        if v is None:
            continue
        t = f["type"]
        if t in ("string", "text"):
            if not isinstance(v, str):
                issues.append(f"{rid}: {k} not string")
        elif t == "number":
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                issues.append(f"{rid}: {k} not number")
        elif t == "boolean":
            if not isinstance(v, bool):
                issues.append(f"{rid}: {k} not boolean")
        elif t == "enum":
            av = f.get("allowedValues")
            if av and v not in av:
                issues.append(f"{rid}: {k}={v!r} not in allowedValues")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                issues.append(f"{rid}: {k} not string[]")
            elif not v and k == "platforms":
                issues.append(f"{rid}: platforms is empty")
    if not re.fullmatch(r"[a-z0-9-]+", rec.get("slug", "")):
        issues.append(f"{rid}: slug not [a-z0-9-]")
    if rec.get("openSource") is True:
        if not rec.get("license"):
            issues.append(f"{rid}: openSource=true without license")
        if not rec.get("sourceUrl"):
            issues.append(f"{rid}: openSource=true without sourceUrl")
    else:
        if rec.get("license") is not None:
            issues.append(f"{rid}: license set but openSource=false")
        if rec.get("sourceUrl") is not None:
            issues.append(f"{rid}: sourceUrl set but openSource=false")
    for x in rec.get("features") or []:
        if x not in feature_keys:
            issues.append(f"{rid}: feature {x!r} not in schema features")
    for x in rec.get("supportChannels") or []:
        av = fields["supportChannels"].get("allowedValues", [])
        if av and x not in av:
            issues.append(f"{rid}: supportChannel {x!r} not allowed")
    for x in rec.get("platforms") or []:
        av = fields["platforms"].get("allowedValues", [])
        if av and x not in av:
            issues.append(f"{rid}: platform {x!r} not allowed")
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d", pd) and not CURR.search(pd):
        issues.append(f"{rid}: priceDetails has digits but no currency")
    for k in ("descriptionShort", "descriptionLong"):
        v = rec.get(k)
        if isinstance(v, str) and not re.search(r"[а-яА-ЯёЁ]", v):
            issues.append(f"{rid}: {k} has no Cyrillic (not Russian?)")
    ar = rec.get("appStoreRating")
    if isinstance(ar, (int, float)) and not (1 <= ar <= 5):
        issues.append(f"{rid}: appStoreRating out of 1-5")
    gp = rec.get("googlePlayRating")
    if isinstance(gp, (int, float)) and not (1 <= gp <= 5):
        issues.append(f"{rid}: googlePlayRating out of 1-5")

slugs = [r.get("slug") for r in batch]
dupes = sorted({s for s in slugs if slugs.count(s) > 1})
if dupes:
    issues.append(f"duplicate slugs within batch: {dupes}")

print(f"records: {len(batch)}")
if issues:
    print(f"issues: {len(issues)}")
    for x in issues:
        print(" -", x)
else:
    print("issues: 0")
