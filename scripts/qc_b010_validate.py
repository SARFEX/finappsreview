"""QC validation for batch-b010 against schema/criteria.json.

Usage: python -I qc_b010_validate.py <criteria.json> <batch.json>
Checks: required fields, types, enums/allowedValues, feature keys,
allowed arrays, slug format, openSource/license consistency, slug uniqueness.
"""
import json
import re
import sys


def main():
    criteria_path, batch_path = sys.argv[1], sys.argv[2]
    with open(criteria_path, encoding="utf-8") as f:
        criteria = json.load(f)
    with open(batch_path, encoding="utf-8") as f:
        batch = json.load(f)

    fields = {f["key"]: f for f in criteria["fields"]}
    feature_keys = {x["key"] for x in criteria["features"]}
    audience_rec = {"физлица", "фрилансеры", "малый бизнес", "средний бизнес",
                    "крупный бизнес", "инвесторы", "бухгалтеры", "студенты",
                    "пары и семьи"}
    support_ok = {"email", "chat", "phone", "help-center", "community", "social-media"}

    problems = []
    slugs = {}

    def add(idx, key, msg):
        problems.append(f"record[{idx}] ({batch[idx].get('slug')}): {key}: {msg}")

    for i, rec in enumerate(batch):
        if not isinstance(rec, dict):
            add(i, "", "not an object")
            continue
        # required
        for key, spec in fields.items():
            if spec.get("required") and (key not in rec or rec[key] is None):
                add(i, key, "required field missing/null")
        # unknown extra/missing keys (vs schema field list)
        for key in rec:
            if key not in fields:
                add(i, key, "key not in schema")
        for key, spec in fields.items():
            if key not in rec:
                add(i, key, "field absent from record")
                continue
            v = rec[key]
            if v is None:
                continue
            t = spec["type"]
            if t in ("string", "text"):
                if not isinstance(v, str):
                    add(i, key, f"type: expected string, got {type(v).__name__}")
            elif t == "boolean":
                if not isinstance(v, bool):
                    add(i, key, f"type: expected boolean, got {type(v).__name__}")
            elif t == "number":
                if isinstance(v, bool) or not isinstance(v, (int, float)):
                    add(i, key, f"type: expected number, got {type(v).__name__}")
            elif t == "enum":
                if not isinstance(v, str):
                    add(i, key, f"enum: expected string, got {type(v).__name__}")
                elif "allowedValues" in spec and v not in spec["allowedValues"]:
                    add(i, key, f"enum: '{v}' not in allowedValues")
            elif t == "string[]":
                if not isinstance(v, list):
                    add(i, key, f"type: expected array, got {type(v).__name__}")
                elif not all(isinstance(x, str) for x in v):
                    add(i, key, "array contains non-string")
                elif len(v) == 0:
                    add(i, key, "empty array (use null or values)")
        # specific checks
        slug = rec.get("slug")
        if isinstance(slug, str) and slug:
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
                add(i, "slug", f"bad slug format: '{slug}'")
            slugs.setdefault(slug, []).append(i)
        feat = rec.get("features")
        if isinstance(feat, list):
            for x in feat:
                if isinstance(x, str) and x not in feature_keys:
                    add(i, "features", f"'{x}' not in schema feature keys")
        supp = rec.get("supportChannels")
        if isinstance(supp, list):
            for x in supp:
                if isinstance(x, str) and x not in support_ok:
                    add(i, "supportChannels", f"'{x}' not allowed")
        aud = rec.get("audience")
        if isinstance(aud, list):
            for x in aud:
                if isinstance(x, str) and x not in audience_rec:
                    add(i, "audience", f"'{x}' outside recommended set (warn)")
        if rec.get("openSource") is True:
            if not rec.get("license"):
                add(i, "license", "openSource=true but license is null/empty (warn)")
            if not rec.get("sourceUrl"):
                add(i, "sourceUrl", "openSource=true but sourceUrl is null/empty")
        if rec.get("openSource") is False:
            if rec.get("license"):
                add(i, "license", "openSource=false but license filled")
            if rec.get("sourceUrl"):
                add(i, "sourceUrl", "openSource=false but sourceUrl filled")
        if rec.get("license") and not rec.get("openSource"):
            pass  # covered above
        plats = rec.get("platforms")
        if isinstance(plats, list) and "allowedValues" in fields["platforms"]:
            for x in plats:
                if isinstance(x, str) and x not in fields["platforms"]["allowedValues"]:
                    add(i, "platforms", f"'{x}' not in allowedValues")
        if rec.get("yearCreated") is not None and not isinstance(rec.get("yearCreated"), (int, float)):
            pass  # covered by type check
        yr = rec.get("yearLatestRelease")
        yc = rec.get("yearCreated")
        if isinstance(yr, (int, float)) and isinstance(yc, (int, float)) and yr < yc:
            add(i, "yearLatestRelease", f"{yr} < yearCreated {yc}")
        # description language heuristic: must contain cyrillic
        for dkey in ("descriptionShort", "descriptionLong"):
            dv = rec.get(dkey)
            if isinstance(dv, str) and not re.search(r"[а-яА-ЯёЁ]", dv):
                add(i, dkey, "no cyrillic — possibly not Russian / copied marketing (warn)")

    for slug, idxs in slugs.items():
        if len(idxs) > 1:
            problems.append(f"duplicate slug '{slug}' in records {idxs}")

    if problems:
        print(f"PROBLEMS ({len(problems)}):")
        for p in problems:
            print(" -", p)
    else:
        print("OK: no schema problems")
    print(f"records: {len(batch)}")


if __name__ == "__main__":
    main()
