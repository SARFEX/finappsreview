#!/usr/bin/env python3
# Контролёрская проверка батча b162 по schema/criteria.json
import json, re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

schema_path, batch_path = sys.argv[1], sys.argv[2]
schema = json.load(open(schema_path, encoding="utf-8"))
batch = json.load(open(batch_path, encoding="utf-8"))

fields = {f["key"]: f for f in schema["fields"]}
feature_keys = {f["key"] for f in schema["features"]}
problems = []

def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)

for i, rec in enumerate(batch):
    rid = rec.get("slug") or rec.get("name") or f"#{i}"
    def bad(msg):
        problems.append(f"[{rid}] {msg}")

    # 1. Поля схемы
    for key in fields:
        if key not in rec:
            bad(f"нет обязательного поля схемы: {key}")
    extra = set(rec) - set(fields)
    if extra:
        bad(f"поля вне схемы: {sorted(extra)}")

    # 2. Типы и required
    for key, spec in fields.items():
        if key not in rec:
            continue
        v = rec[key]
        t = spec["type"]
        if v is None:
            if spec["required"]:
                bad(f"{key}: required, но null")
            continue
        if t == "string":
            if not isinstance(v, str) or not v.strip():
                bad(f"{key}: ожидалась непустая строка, получено {v!r}")
        elif t == "text":
            if not isinstance(v, str) or not v.strip():
                bad(f"{key}: ожидался непустой текст, получено {v!r}")
        elif t == "number":
            if not is_num(v):
                bad(f"{key}: ожидалось число, получено {v!r}")
        elif t == "boolean":
            if not isinstance(v, bool):
                bad(f"{key}: ожидался boolean, получено {v!r}")
        elif t == "enum":
            av = spec.get("allowedValues", [])
            if v not in av:
                bad(f"{key}: значение {v!r} вне allowedValues {av}")
        elif t == "string[]":
            if not isinstance(v, list) or not all(isinstance(x, str) and x.strip() for x in v):
                bad(f"{key}: ожидался массив непустых строк, получено {v!r}")

    # 3. allowedValues для полей-строк с фиксированным набором
    for key in ("supportChannels", "platforms", "features"):
        v = rec.get(key)
        if v is None:
            continue
        av = fields[key].get("allowedValues")
        pool = feature_keys if key == "features" else set(av)
        unknown = [x for x in v if x not in pool]
        if unknown:
            bad(f"{key}: вне списка {sorted(pool)}: {unknown}")

    # 4. Конвенции согласованности
    if rec.get("openSource") is True:
        if not rec.get("license"):
            bad("openSource=true, но license пуст")
        if not rec.get("sourceUrl"):
            bad("openSource=true, но sourceUrl пуст")
    if rec.get("openSource") is False and (rec.get("license") or rec.get("sourceUrl")):
        bad("openSource=false, но заполнены license/sourceUrl")
    if rec.get("openSource") is None:
        bad("openSource: required boolean, но null")
    pl = rec.get("platforms")
    if pl is not None and pl == []:
        bad("platforms: пустой массив")
    if rec.get("status") == "discontinued" and rec.get("yearLatestRelease") is None:
        bad("status=discontinued, но yearLatestRelease null")
    pd = rec.get("priceDetails")
    if isinstance(pd, str) and pd.strip() and re.search(r"\d", pd):
        if not re.search(r"[$€₽£]|руб|долл|\bUSD\b|\bEUR\b", pd):
            bad(f"priceDetails содержит цифры без валюты: {pd!r}")
    if isinstance(rec.get("website"), str) and rec.get("website") and not re.match(r"^https?://", rec["website"]):
        bad(f"website не URL: {rec['website']!r}")
    slug = rec.get("slug", "")
    if slug and not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", slug):
        bad(f"slug не по конвенции: {slug!r}")
    # marketing-copy маркеры в описаниях
    for key in ("descriptionShort", "descriptionLong"):
        v = rec.get(key)
        if isinstance(v, str) and re.search(r"(?i)#1|leading|best-|лучший|самый передовой|безупречный", v):
            bad(f"{key}: похоже на маркетинговое превосходство")

# уникальность slug
slugs = [r.get("slug") for r in batch if r.get("slug")]
dup = {s for s in slugs if slugs.count(s) > 1}
if dup:
    problems.append(f"ДУБЛИ slug в батче: {dup}")

print(f"Записей: {len(batch)}")
if problems:
    print(f"Проблем: {len(problems)}")
    for p in problems:
        print(" -", p)
else:
    print("Проблем: 0")
