"""QC validator for finance-apps batch files against schema/criteria.json.
Usage: python -I x09_validate.py <schema.json> <batch.json> [catalog_dir]
"""
import json, re, sys, glob, os
from pathlib import Path

schema_path, batch_path = sys.argv[1], sys.argv[2]
catalog_dir = sys.argv[3] if len(sys.argv) > 3 else None

schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
batch = json.loads(Path(batch_path).read_text(encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
platform_keys = set(fields["platforms"]["allowedValues"])
support_keys = set(fields["supportChannels"]["allowedValues"])
user_scale = set(fields["userScale"]["allowedValues"])

type_ok = {
    "string": str, "text": str,
    "enum": str, "boolean": bool, "number": (int, float),
    "string[]": list,
}

issues = []
def add(rec, key, msg):
    issues.append(f"[{rec.get('slug','?')}] {key}: {msg}")

def check_price_currency(rec):
    pd = rec.get("priceDetails")
    if not isinstance(pd, str) or not pd.strip():
        return
    low = pd.lower()
    if any(w in low for w in ("contact sales", "свяжитесь", "не публикуются", "цена в магазинах")):
        return
    # find numeric fragments like 2,99 / 29.99 / 100
    if re.search(r"\d", pd):
        has_cur = bool(re.search(r"(\$|usd|₽|rub|€|eur|£|gbp|¥|₴|uah|₸|kzt|₺|try|₹|inr|chf|r\$|руб|грн|тенге|р\.)", low))
        if not has_cur:
            add(rec, "priceDetails", f"есть цифры, но не найдена валюта: {pd[:80]!r}")

# 1) per-record structural checks
slugs_local = {}
names_local = {}
for rec in batch:
    slug = rec.get("slug", "?")
    slugs_local.setdefault(slug, 0)
    slugs_local[slug] += 1
    names_local.setdefault(rec.get("name"), 0)
    names_local[rec.get("name")] += 1

    missing = [k for k, f in fields.items() if f.get("required") and k not in rec]
    if missing:
        add(rec, "*", f"отсутствуют обязательные поля: {missing}")
    extra = [k for k in rec if k not in fields]
    if extra:
        add(rec, "*", f"поля вне схемы: {extra}")

    for k, v in rec.items():
        f = fields.get(k)
        if not f:
            continue
        t = f["type"]
        if v is None:
            continue  # null allowed for unknown
        if t in ("string", "text"):
            if not isinstance(v, str):
                add(rec, k, f"тип: ожидался string, получен {type(v).__name__}")
        elif t == "boolean":
            if not isinstance(v, bool):
                add(rec, k, f"тип: ожидался boolean, получен {type(v).__name__}")
        elif t == "number":
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                add(rec, k, f"тип: ожидался number, получен {type(v).__name__}")
        elif t == "enum":
            if not isinstance(v, str):
                add(rec, k, f"тип: ожидался string (enum), получен {type(v).__name__}")
            elif v not in f["allowedValues"]:
                add(rec, k, f"значение {v!r} вне allowedValues")
        elif t == "string[]":
            if not isinstance(v, list):
                add(rec, k, f"тип: ожидался string[], получен {type(v).__name__}")
            elif not all(isinstance(x, str) for x in v):
                add(rec, k, "тип: не все элементы строки")
    # domain-specific checks
    if "slug" in rec and not re.fullmatch(r"[a-z0-9-]+", rec["slug"]):
        add(rec, "slug", f"не соответствует ^[a-z0-9-]+$: {rec['slug']!r}")
    plat = rec.get("platforms")
    if isinstance(plat, list):
        if len(plat) == 0:
            add(rec, "platforms", "пустой массив")
        bad = [p for p in plat if p not in platform_keys]
        if bad:
            add(rec, "platforms", f"значения вне allowedValues: {bad}")
    feats = rec.get("features")
    if isinstance(feats, list):
        bad = [x for x in feats if x not in feature_keys]
        if bad:
            add(rec, "features", f"ключи вне списка features схемы: {bad}")
        dup = {x for x in feats if feats.count(x) > 1}
        if dup:
            add(rec, "features", f"дубли ключей: {dup}")
    sc = rec.get("supportChannels")
    if isinstance(sc, list):
        bad = [x for x in sc if x not in support_keys]
        if bad:
            add(rec, "supportChannels", f"значения вне allowedValues: {bad}")
    if rec.get("userScale") is not None and rec["userScale"] not in user_scale:
        add(rec, "userScale", f"вне allowedValues: {rec['userScale']!r}")
    if rec.get("openSource") is True:
        if not rec.get("license") and not rec.get("sourceUrl"):
            add(rec, "openSource", "true, но нет ни license, ни sourceUrl")
    if rec.get("license") is not None and rec.get("openSource") is not True:
        add(rec, "license", "заполнена при openSource!=true (по схеме — только для открытых)")
    if rec.get("sourceUrl") is not None and rec.get("openSource") is not True:
        add(rec, "sourceUrl", "заполнен при openSource!=true (по схеме — только для открытых)")
    if rec.get("openSource") is False:
        if rec.get("license") is not None:
            add(rec, "license", "должна быть null для закрытого продукта")
        if rec.get("sourceUrl") is not None:
            add(rec, "sourceUrl", "должен быть null для закрытого продукта")
    check_price_currency(rec)
    yr = rec.get("yearLatestRelease")
    if yr is not None and isinstance(yr, (int, float)) and (yr < 1990 or yr > 2026):
        add(rec, "yearLatestRelease", f"подозрительный год: {yr}")
    yc = rec.get("yearCreated")
    if yc is not None and isinstance(yc, (int, float)) and (yc < 1990 or yc > 2026):
        add(rec, "yearCreated", f"подозрительный год: {yc}")
    if yc is not None and yr is not None and yr < yc:
        add(rec, "*", f"yearLatestRelease ({yr}) раньше yearCreated ({yc})")
    asr = rec.get("appStoreRating")
    if asr is not None and not (1 <= asr <= 5):
        add(rec, "appStoreRating", f"вне шкалы 1-5: {asr}")
    gpr = rec.get("googlePlayRating")
    if gpr is not None and not (1 <= gpr <= 5):
        add(rec, "googlePlayRating", f"вне шкалы 1-5: {gpr}")
    if isinstance(rec.get("appStoreRating"), (int, float)) and rec.get("ratingsCount") is None:
        add(rec, "ratingsCount", "есть рейтинг App Store, но ratingsCount null (проверить)")
    for lang_field in ("languages", "regions", "audience", "integrations", "certifications", "importFormats"):
        v = rec.get(lang_field)
        if isinstance(v, list) and len(v) == 0:
            add(rec, lang_field, "пустой массив — если данных нет, используй null")

# 2) duplicates inside batch
for s, n in slugs_local.items():
    if n > 1:
        issues.append(f"[batch] slug '{s}' повторяется {n} раз")
for s, n in names_local.items():
    if n > 1:
        issues.append(f"[batch] name '{s}' повторяется {n} раз")

# 3) slug/name collisions across the whole catalog
if catalog_dir:
    files = sorted(glob.glob(os.path.join(catalog_dir, "*.json")))
    seen_slugs, seen_names = {}, {}
    for fp in files:
        if os.path.abspath(fp) == os.path.abspath(batch_path):
            continue
        try:
            data = json.loads(Path(fp).read_text(encoding="utf-8"))
        except Exception as e:
            issues.append(f"[catalog] не удалось прочитать {os.path.basename(fp)}: {e}")
            continue
        recs = data if isinstance(data, list) else [data]
        for r in recs:
            if not isinstance(r, dict):
                continue
            s, nm = r.get("slug"), r.get("name")
            if s:
                seen_slugs.setdefault(s, []).append(os.path.basename(fp))
            if nm:
                seen_names.setdefault(nm, []).append(os.path.basename(fp))
    for s, fl in seen_slugs.items():
        if s in slugs_local:
            issues.append(f"[catalog] slug '{s}' из батча уже есть в: {fl}")
    for nm, fl in seen_names.items():
        if nm in names_local:
            issues.append(f"[catalog] name '{nm}' из батча уже есть в: {fl}")

print(f"records: {len(batch)}")
print(f"issues: {len(issues)}")
for i in issues:
    print(" -", i)
