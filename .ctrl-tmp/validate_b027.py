import json, re, sys

SCHEMA = r"D:\Projects\finance-apps-directory\schema\criteria.json"
BATCH  = r"D:\Projects\finance-apps-directory\data\apps\batch-b027.json"

schema = json.load(open(SCHEMA, encoding="utf-8"))
batch  = json.load(open(BATCH, encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feat_keys = {f["key"] for f in schema["features"]}
plat_vals = next(f for f in schema["fields"] if f["key"] == "platforms")["allowedValues"]
sup_vals  = next(f for f in schema["fields"] if f["key"] == "supportChannels")["allowedValues"]

def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)

problems = []
for i, rec in enumerate(batch):
    rid = rec.get("slug", f"#{i}")
    # 1) all schema fields present
    missing = [k for k in fields if k not in rec]
    extra   = [k for k in rec if k not in fields]
    if missing: problems.append(f"[{rid}] ОТСУТСТВУЮТ ПОЛЯ: {missing}")
    if extra:   problems.append(f"[{rid}] ЛИШНИЕ ПОЛЯ: {extra}")
    # 2) types + allowedValues
    for k, f in fields.items():
        if k not in rec: continue
        v = rec[k]
        if v is None: continue
        t = f["type"]
        if t in ("string", "text"):
            if not isinstance(v, str): problems.append(f"[{rid}] {k}: не string: {v!r}")
        elif t == "boolean":
            if not isinstance(v, bool): problems.append(f"[{rid}] {k}: не boolean: {v!r}")
        elif t == "number":
            if not is_num(v): problems.append(f"[{rid}] {k}: не number: {v!r}")
        elif t == "enum":
            if not isinstance(v, str): problems.append(f"[{rid}] {k}: enum не string: {v!r}")
            elif "allowedValues" in f and v not in f["allowedValues"]:
                problems.append(f"[{rid}] {k}: вне allowedValues: {v!r}")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                problems.append(f"[{rid}] {k}: не string[]: {v!r}")
    # 3) required non-null
    for k, f in fields.items():
        if f.get("required") and (k not in rec or rec[k] in (None, "")):
            problems.append(f"[{rid}] REQUIRED пусто: {k}")
    # 4) slug format
    s = rec.get("slug", "")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", s):
        problems.append(f"[{rid}] slug не по формату: {s!r}")
    # 5) features from list
    for feat in rec.get("features") or []:
        if feat not in feat_keys:
            problems.append(f"[{rid}] features вне списка схемы: {feat!r}")
    # 6) platforms from allowedValues + non-empty
    pl = rec.get("platforms")
    if isinstance(pl, list):
        if not pl: problems.append(f"[{rid}] platforms ПУСТОЙ")
        for p in pl:
            if p not in plat_vals: problems.append(f"[{rid}] platforms вне allowedValues: {p!r}")
    # 7) supportChannels allowed
    for c in rec.get("supportChannels") or []:
        if c not in sup_vals: problems.append(f"[{rid}] supportChannels вне allowedValues: {c!r}")
    # 8) contradictions openSource
    if rec.get("openSource") is True and not rec.get("sourceUrl"):
        problems.append(f"[{rid}] openSource=true без sourceUrl")
    if rec.get("openSource") is False and (rec.get("license") or rec.get("sourceUrl")):
        problems.append(f"[{rid}] openSource=false, но license/sourceUrl заполнены")
    # 9) prices without currency: number followed by non-currency context (rough)
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and pd.strip():
        has_num = re.search(r"\d", pd)
        cur = re.search(r"[$€£¥₽₹₴₸]|USD|EUR|GBP|руб|₪|R\$|крор|lakh|рупи|долл|цент", pd, re.I)
        if has_num and not cur:
            problems.append(f"[{rid}] priceDetails содержит числа без валюты: {pd!r}")
    # 10) status=active + yearLatestRelease old (>=2 года назад)
    if rec.get("status") == "active" and isinstance(rec.get("yearLatestRelease"), int) and rec["yearLatestRelease"] <= 2024:
        problems.append(f"[{rid}] status=active при последнем релизе {rec['yearLatestRelease']} (давно)")
    # 11) rating ranges
    for k in ("appStoreRating", "googlePlayRating"):
        v = rec.get(k)
        if is_num(v) and not (1 <= v <= 5): problems.append(f"[{rid}] {k} вне 1..5: {v}")
    # 12) year sanity
    for k in ("yearCreated", "yearLatestRelease"):
        v = rec.get(k)
        if is_num(v) and not (1990 <= v <= 2026): problems.append(f"[{rid}] {k} подозрительный: {v}")

# slug uniqueness
slugs = [r.get("slug") for r in batch]
dups = {s for s in slugs if slugs.count(s) > 1}
if dups: problems.append(f"ДУБЛИ SLUG: {dups}")
# names in latin/cyrillic check for descriptions
for r in batch:
    for k in ("descriptionShort", "descriptionLong"):
        v = r.get(k)
        if isinstance(v, str) and v.strip() and not re.search(r"[а-яА-ЯёЁ]", v):
            problems.append(f"[{r['slug']}] {k}: нет кириллицы (не по-русски?)")

print(f"ЗАПИСЕЙ: {len(batch)}")
if problems:
    print(f"ПРОБЛЕМ: {len(problems)}")
    for p in problems: print(" -", p)
else:
    print("ПРОБЛЕМ: 0")
