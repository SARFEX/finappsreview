"""Structural validation of batch-b144.json against schema/criteria.json.
Run with: python -I validate_b144.py
"""
import json, re, sys

BASE = r"D:\Projects\finance-apps-directory"
schema = json.load(open(BASE + r"\schema\criteria.json", encoding="utf-8"))
batch = json.load(open(BASE + r"\data\apps\batch-b144.json", encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
problems = []

def check(rec, idx):
    slug = rec.get("slug", f"<index {idx}>")
    # 1. missing schema fields
    for key, spec in fields.items():
        if key not in rec:
            if spec.get("required"):
                problems.append(f"{slug}: ОТСУТСТВУЕТ обязательное поле {key}")
            else:
                problems.append(f"{slug}: отсутствует необязательное поле {key} (ok, если null)")
    # 2. types
    for key, val in rec.items():
        if key not in fields:
            problems.append(f"{slug}: поле {key} НЕ из схемы")
            continue
        t = fields[key]["type"]
        if val is None:
            if fields[key].get("required"):
                problems.append(f"{slug}: {key} обязателен, но null")
            continue
        if t in ("string", "text"):
            if not isinstance(val, str):
                problems.append(f"{slug}: {key} должен быть string, получен {type(val).__name__}")
        elif t == "enum":
            allowed = fields[key].get("allowedValues")
            if not isinstance(val, str):
                problems.append(f"{slug}: {key} должен быть string-enum, получен {type(val).__name__}")
            elif allowed and val not in allowed:
                problems.append(f"{slug}: {key}={val!r} не из allowedValues {allowed}")
        elif t == "number":
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                problems.append(f"{slug}: {key} должен быть number, получен {type(val).__name__}")
        elif t == "boolean":
            if not isinstance(val, bool):
                problems.append(f"{slug}: {key} должен быть boolean, получен {type(val).__name__}")
        elif t == "string[]":
            if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
                problems.append(f"{slug}: {key} должен быть string[], получен {type(val).__name__}")
            elif val and any(x.strip() == "" for x in val):
                problems.append(f"{slug}: {key} содержит пустую строку")
    # 3. features subset
    feats = rec.get("features")
    if isinstance(feats, list):
        for fkey in feats:
            if fkey not in feature_keys:
                problems.append(f"{slug}: feature {fkey!r} вне списка схемы")
    # 4. platforms subset + non-empty
    plats = rec.get("platforms")
    allowed_pl = fields["platforms"]["allowedValues"]
    if plats == []:
        problems.append(f"{slug}: platforms пустой массив")
    if isinstance(plats, list):
        for p in plats:
            if p not in allowed_pl:
                problems.append(f"{slug}: platform {p!r} не из allowedValues")
    # 5. openSource consistency
    if rec.get("openSource") is True:
        if not rec.get("license"):
            problems.append(f"{slug}: openSource=true без license")
        if not rec.get("sourceUrl"):
            problems.append(f"{slug}: openSource=true без sourceUrl")
    # 6. license/sourceUrl при закрытом коде
    if rec.get("openSource") is False:
        if rec.get("license"):
            problems.append(f"{slug}: license заполнена при openSource=false")
        if rec.get("sourceUrl"):
            problems.append(f"{slug}: sourceUrl заполнен при openSource=false")
    # 7. status=active и давно не обновлялся
    ylr = rec.get("yearLatestRelease")
    if rec.get("status") == "active" and isinstance(ylr, (int, float)) and ylr <= 2024:
        problems.append(f"{slug}: status=active, но yearLatestRelease={ylr} (<=2024)")
    # 8. slug формат
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", rec.get("slug", "")):
        problems.append(f"{slug}: slug не соответствует [a-z0-9-]")
    # 9. цена без валюты
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and re.search(r"\d", pd):
        if not re.search(r"[₽$€£₸]|USD|EUR|RUB|KZT|руб|долл", pd):
            problems.append(f"{slug}: в priceDetails есть числа, но нет валюты")
    # 10. аудитории вне рекомендованного набора — только предупреждение
    allowed_aud = {"физлица", "фрилансеры", "малый бизнес", "средний бизнес",
                   "крупный бизнес", "инвесторы", "бухгалтеры", "студенты", "пары и семьи"}
    aud = rec.get("audience")
    if isinstance(aud, list):
        for a in aud:
            if a not in allowed_aud:
                problems.append(f"{slug}: audience {a!r} вне рекомендованного набора")
    # 11. supportChannels subset
    allowed_sc = {"email", "chat", "phone", "help-center", "community", "social-media"}
    sc = rec.get("supportChannels")
    if isinstance(sc, list):
        for c in sc:
            if c not in allowed_sc:
                problems.append(f"{slug}: supportChannel {c!r} вне allowedValues")

for i, rec in enumerate(batch):
    check(rec, i)

# slug uniqueness inside batch
slugs = [r.get("slug") for r in batch]
dups = {s for s in slugs if slugs.count(s) > 1}
if dups:
    problems.append(f"дубликаты slug в батче: {dups}")

# feature keys referenced vs schema
print(f"records: {len(batch)}; slugs: {slugs}")
if problems:
    print(f"PROBLEMS ({len(problems)}):")
    for p in problems:
        print(" -", p)
else:
    print("OK: структурных проблем не найдено")
