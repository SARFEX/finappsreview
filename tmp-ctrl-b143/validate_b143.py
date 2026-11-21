# -*- coding: utf-8 -*-
"""Structural validator for batch-b143.json against schema/criteria.json.
Usage: python -I validate_b143.py <criteria.json> <batch.json>
"""
import json
import re
import sys


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    criteria_path, batch_path = sys.argv[1], sys.argv[2]
    criteria = load(criteria_path)
    records = load(batch_path)

    schema_fields = {f["key"]: f for f in criteria["fields"]}
    feature_keys = {f["key"] for f in criteria["features"]}
    enum_fields = {
        k: set(v) for k, v in {
            "category": schema_fields["category"]["allowedValues"],
            "pricingModel": schema_fields["pricingModel"]["allowedValues"],
            "status": schema_fields["status"]["allowedValues"],
            "cashflowForecast": schema_fields["cashflowForecast"]["allowedValues"],
            "e2eEncryption": schema_fields["e2eEncryption"]["allowedValues"],
            "deviceSync": schema_fields["deviceSync"]["allowedValues"],
            "multiUser": schema_fields["multiUser"]["allowedValues"],
            "bankSync": schema_fields["bankSync"]["allowedValues"],
            "dataExport": schema_fields["dataExport"]["allowedValues"],
            "api": schema_fields["api"]["allowedValues"],
            "userScale": schema_fields["userScale"]["allowedValues"],
            "dataMonetization": schema_fields["dataMonetization"]["allowedValues"],
            "dataStorage": schema_fields["dataStorage"]["allowedValues"],
        }.items()
    }
    platforms_allowed = set(schema_fields["platforms"]["allowedValues"])
    support_allowed = set(schema_fields["supportChannels"]["allowedValues"])
    audience_recommended = {"физлица", "фрилансеры", "малый бизнес", "средний бизнес",
                            "крупный бизнес", "инвесторы", "бухгалтеры", "студенты",
                            "пары и семьи"}
    slug_re = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

    problems = []
    for i, rec in enumerate(records):
        rid = rec.get("name") or rec.get("slug") or f"#{i}"

        # missing / extra fields
        missing = [k for k in schema_fields if k not in rec]
        extra = [k for k in rec if k not in schema_fields]
        if missing:
            problems.append(f"{rid}: ОТСУТСТВУЮТ ПОЛЯ: {missing}")
        if extra:
            problems.append(f"{rid}: ЛИШНИЕ ПОЛЯ: {extra}")

        # required present and non-null
        for k, f in schema_fields.items():
            if f.get("required") and (k not in rec or rec[k] in (None, "")):
                problems.append(f"{rid}: required-поле '{k}' пусто/отсутствует")

        # type checks
        for k, f in schema_fields.items():
            if k not in rec or rec[k] is None:
                continue
            v = rec[k]
            t = f["type"]
            if t in ("string", "text", "enum"):
                if not isinstance(v, str):
                    problems.append(f"{rid}: '{k}' должен быть string, получен {type(v).__name__}: {v!r}")
            elif t == "boolean":
                if not isinstance(v, bool):
                    problems.append(f"{rid}: '{k}' должен быть boolean, получен {v!r}")
            elif t == "number":
                if not isinstance(v, (int, float)) or isinstance(v, bool):
                    problems.append(f"{rid}: '{k}' должен быть number, получен {v!r}")
            elif t == "string[]":
                if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                    problems.append(f"{rid}: '{k}' должен быть string[], получен {v!r}")

        # enum values
        for k, allowed in enum_fields.items():
            if k in rec and rec[k] is not None and rec[k] not in allowed:
                problems.append(f"{rid}: '{k}'={rec[k]!r} вне allowedValues {sorted(allowed)}")

        # platforms
        if "platforms" in rec and rec["platforms"] is not None:
            if len(rec["platforms"]) == 0:
                problems.append(f"{rid}: platforms ПУСТОЙ массив")
            for p in rec["platforms"]:
                if p not in platforms_allowed:
                    problems.append(f"{rid}: platform {p!r} вне allowedValues")

        # features subset
        if "features" in rec and rec["features"] is not None:
            for ft in rec["features"]:
                if ft not in feature_keys:
                    problems.append(f"{rid}: feature {ft!r} вне списка схемы")

        # supportChannels
        if "supportChannels" in rec and rec["supportChannels"] is not None:
            for ch in rec["supportChannels"]:
                if ch not in support_allowed:
                    problems.append(f"{rid}: supportChannel {ch!r} вне allowedValues")

        # audience recommended set (warn only)
        if "audience" in rec and rec["audience"] is not None:
            for a in rec["audience"]:
                if a not in audience_recommended:
                    problems.append(f"{rid}: audience {a!r} вне рекомендованного набора (warn)")

        # slug
        if "slug" in rec and rec["slug"] is not None and not slug_re.match(rec["slug"]):
            problems.append(f"{rid}: slug '{rec['slug']}' не соответствует шаблону")

        # website URL
        if "website" in rec and rec["website"] is not None and not rec["website"].startswith("http"):
            problems.append(f"{rid}: website '{rec['website']}' не похож на URL")

        # openSource consistency
        if rec.get("openSource") is True and not rec.get("license") and not rec.get("sourceUrl"):
            problems.append(f"{rid}: openSource=true без license и без sourceUrl")
        if rec.get("openSource") is False and (rec.get("license") is not None or rec.get("sourceUrl") is not None):
            problems.append(f"{rid}: openSource=false, но license/sourceUrl заполнены (должно быть null)")

    # slug uniqueness
    slugs = [r.get("slug") for r in records]
    dupes = {s for s in slugs if slugs.count(s) > 1}
    if dupes:
        problems.append(f"КАТАЛОГ: дубликаты slug: {sorted(dupes)}")

    print(f"Записей: {len(records)}")
    if problems:
        print(f"НАЙДЕНО ПРОБЛЕМ: {len(problems)}")
        for p in problems:
            print(" -", p)
    else:
        print("Проблем не найдено (структура и значения в норме).")


if __name__ == "__main__":
    main()
