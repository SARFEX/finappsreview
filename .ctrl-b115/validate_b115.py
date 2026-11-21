import json, re

SCHEMA = r"D:\Projects\finance-apps-directory\schema\criteria.json"
BATCH  = r"D:\Projects\finance-apps-directory\data\apps\batch-b115.json"
with open(SCHEMA, encoding="utf-8") as f: schema = json.load(f)
with open(BATCH, encoding="utf-8") as f: batch = json.load(f)

fields = {fd["key"]: fd for fd in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
required = [k for k, fd in fields.items() if fd.get("required")]
ENUMS = {k: fd.get("allowedValues") for k, fd in fields.items() if fd.get("allowedValues")}
audience_rec = {"физлица","фрилансеры","малый бизнес","средний бизнес","крупный бизнес","инвесторы","бухгалтеры","студенты","пары и семьи"}
CURRENCY = re.compile(r"(\$|₽|€|£|R\$|S/|USD|BRL|ARS|PEN|COP|EUR|GBP|руб)", re.I)
mixed = re.compile(r"(?=.*[a-z])(?=.*[а-яё])[\w«»%()\.\-,]+", re.I | re.UNICODE)

problems, warnings = [], []
slugs = {}
for i, rec in enumerate(batch):
    rid = rec.get("name") or f"record#{i}"
    missing = [k for k in fields if k not in rec]
    extra   = [k for k in rec if k not in fields]
    if missing: problems.append(f"{rid}: MISSING {missing}")
    if extra:   problems.append(f"{rid}: EXTRA {extra}")
    for k in required:
        if rec.get(k) is None or rec.get(k) == "" or rec.get(k) == []:
            (warnings if k == "platforms" and rec.get("status") == "discontinued"
             else problems).append(f"{rid}: required '{k}' empty (status={rec.get('status')})")
    for k, fd in fields.items():
        v = rec.get(k)
        if v is None: continue
        t = fd["type"]
        if t in ("string","text","enum") and not isinstance(v, str):
            problems.append(f"{rid}: '{k}' not string: {v!r}")
        elif t == "number" and (isinstance(v,bool) or not isinstance(v,(int,float))):
            problems.append(f"{rid}: '{k}' not number: {v!r}")
        elif t == "boolean" and not isinstance(v, bool):
            problems.append(f"{rid}: '{k}' not boolean: {v!r}")
        elif t == "string[]" and (not isinstance(v,list) or not all(isinstance(x,str) for x in v)):
            problems.append(f"{rid}: '{k}' not string[]: {v!r}")
    for k, allowed in ENUMS.items():
        v = rec.get(k)
        if v is None: continue
        if isinstance(v, str) and v not in allowed: problems.append(f"{rid}: '{k}'={v!r} not allowed")
        if isinstance(v, list) and not all(x in allowed for x in v):
            problems.append(f"{rid}: '{k}' has values not allowed: {[x for x in v if x not in allowed]}")
    s = rec.get("slug")
    if isinstance(s, str):
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", s): problems.append(f"{rid}: bad slug {s!r}")
        if s in slugs: problems.append(f"{rid}: duplicate slug {s!r}")
        slugs[s] = rid
    if rec.get("openSource") is True:
        if not rec.get("license"): problems.append(f"{rid}: openSource=true, no license")
        if not rec.get("sourceUrl"): problems.append(f"{rid}: openSource=true, no sourceUrl")
    else:
        for k in ("license","sourceUrl"):
            if rec.get(k): problems.append(f"{rid}: openSource=false but '{k}'={rec[k]!r}")
    if rec.get("status") == "active":
        ylr = rec.get("yearLatestRelease")
        if ylr is not None and ylr <= 2024: problems.append(f"{rid}: active but yearLatestRelease={ylr}")
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d", pd) and not CURRENCY.search(pd):
        warnings.append(f"{rid}: priceDetails digits w/o currency marker")
    for fk in rec.get("features") or []:
        if fk not in feature_keys: problems.append(f"{rid}: unknown feature {fk!r}")
    for a in rec.get("audience") or []:
        if a not in audience_rec: warnings.append(f"{rid}: audience '{a}' outside recommended set")
    for yk in ("yearCreated","yearLatestRelease"):
        y = rec.get(yk)
        if y is not None and not (1990 <= y <= 2026): problems.append(f"{rid}: {yk}={y}")
    for rk in ("appStoreRating","googlePlayRating"):
        r = rec.get(rk)
        if r is not None and not (1.0 <= r <= 5.0): problems.append(f"{rid}: {rk}={r}")
    for k, fd in fields.items():
        v = rec.get(k)
        vals = [v] if isinstance(v, str) else (v if isinstance(v, list) else [])
        for s2 in vals:
            if isinstance(s2, str):
                for m in mixed.findall(s2):
                    warnings.append(f"{rid}: '{k}' mixed-script token: {m!r}")

print("=== PROBLEMS ==="); print("\n".join(problems) if problems else "none")
print("=== WARNINGS ==="); print("\n".join(sorted(set(warnings))) if warnings else "none")
