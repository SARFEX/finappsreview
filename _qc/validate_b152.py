import json, re, sys

BASE = r"D:\Projects\finance-apps-directory"
schema = json.load(open(BASE + r"\schema\criteria.json", encoding="utf-8"))
batch = json.load(open(BASE + r"\data\apps\batch-b152.json", encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
problems = []

def add(slug, msg):
    problems.append(f"[{slug}] {msg}")

for i, rec in enumerate(batch):
    slug = rec.get("slug", f"<record #{i} no-slug>")
    # 1. missing fields / extra fields
    for key, f in fields.items():
        if f["required"] and key not in rec:
            add(slug, f"missing REQUIRED field {key}")
    for key in rec:
        if key not in fields:
            add(slug, f"unknown field {key} not in schema")
    # 2. types
    for key, f in fields.items():
        if key not in rec or rec[key] is None:
            continue
        v = rec[key]
        t = f["type"]
        if t == "string" and not isinstance(v, str):
            add(slug, f"{key}: expected string, got {type(v).__name__}")
        elif t == "text" and not isinstance(v, str):
            add(slug, f"{key}: expected text(string), got {type(v).__name__}")
        elif t == "number" and not isinstance(v, (int, float)):
            add(slug, f"{key}: expected number, got {type(v).__name__}")
        elif t == "boolean" and not isinstance(v, bool):
            add(slug, f"{key}: expected boolean, got {type(v).__name__}")
        elif t == "enum":
            av = f.get("allowedValues", [])
            if v not in av:
                add(slug, f"{key}: value {v!r} not in allowedValues {av}")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                add(slug, f"{key}: expected string[], got {v!r}")
    # 3. slug format + uniqueness
    if "slug" in rec and rec["slug"] is not None:
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", rec["slug"]):
            add(slug, f"slug {rec['slug']!r} not lowercase-latin-hyphen")
    # 4. openSource contradiction
    if rec.get("openSource") is True and not rec.get("license"):
        add(slug, "openSource=true but no license")
    if rec.get("openSource") is True and not rec.get("sourceUrl"):
        add(slug, "openSource=true but no sourceUrl")
    if rec.get("openSource") is False and (rec.get("license") or rec.get("sourceUrl")):
        add(slug, "openSource=false but license/sourceUrl filled")
    # 5. empty platforms
    if "platforms" in rec and rec["platforms"] is not None and len(rec["platforms"]) == 0:
        add(slug, "platforms is empty array")
    # 6. features outside list
    for feat in rec.get("features") or []:
        if feat not in feature_keys:
            add(slug, f"features: {feat!r} not in schema features list")
    # 7. platforms / supportChannels allowedValues
    for plat in rec.get("platforms") or []:
        if plat not in fields["platforms"]["allowedValues"]:
            add(slug, f"platforms: {plat!r} not allowed")
    for ch in rec.get("supportChannels") or []:
        if ch not in fields["supportChannels"]["allowedValues"]:
            add(slug, f"supportChannels: {ch!r} not allowed")
    # 8. priceDetails without currency (heuristic: digits present but no currency symbol/code)
    pd = rec.get("priceDetails")
    if pd and re.search(r"\d", pd):
        if not re.search(r"(\$|€|₽|₴|₹|£|₩|¥|₺|COP|MXN|INR|AUD|USD|EUR|GBP|CLP|BRL|ARS|UF|NZD|contact|по запросу|бесплатно|Free)", pd, re.I):
            add(slug, f"priceDetails may lack currency: {pd!r}")
    # 9. status=active for long-dead product heuristic: yearLatestRelease <= current_year - 2
    ylr = rec.get("yearLatestRelease")
    if rec.get("status") == "active" and isinstance(ylr, int) and ylr <= 2024:
        add(slug, f"status=active but yearLatestRelease={ylr} (stale >2y?)")
    # 10. category unknown while description is clear -> just note
    if rec.get("category") == "unknown":
        add(slug, "category=unknown (needs research)")

slugs = [r.get("slug") for r in batch if r.get("slug")]
dups = {s for s in slugs if slugs.count(s) > 1}
if dups:
    problems.append(f"duplicate slugs: {dups}")

print(f"records: {len(batch)}")
print(f"problems: {len(problems)}")
for p in problems:
    print(" -", p)
