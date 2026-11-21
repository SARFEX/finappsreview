# Verify data-site/opinions/bigcapital.json against its raw source and the ask's constraints.
import json
import sys

raw_path, out_path = sys.argv[1], sys.argv[2]

with open(raw_path, encoding="utf-8") as f:
    raw = json.load(f)
with open(out_path, encoding="utf-8") as f:
    out = json.load(f)

failures = []

# 1. slug/name
if out.get("slug") != "bigcapital":
    failures.append(f"slug mismatch: {out.get('slug')!r}")
if out.get("name") != "Bigcapital":
    failures.append(f"name mismatch: {out.get('name')!r}")

# 2. opinions copied verbatim, same order, full deep equality
if out.get("opinions") == raw:
    print(f"CHECK opinions verbatim copy (deep equality, order preserved): PASS ({len(raw)} items)")
else:
    failures.append("opinions differ from raw")

# 3. per-field verbatim check on every quote/url/platform/author/date/sentiment/topic
for i, (r, o) in enumerate(zip(raw, out["opinions"])):
    for k in ("platform", "url", "author", "date", "quote", "sentiment", "topic"):
        if r[k] != o[k]:
            failures.append(f"opinion[{i}].{k} differs from raw")

# 4. pros/cons constraints
for key in ("pros", "cons"):
    items = out[key]
    if not (3 <= len(items) <= 6):
        failures.append(f"{key}: count {len(items)} outside 3-6")
    for j, it in enumerate(items):
        if len(it["text"]) < 15:
            failures.append(f"{key}[{j}]: text shorter than 15 chars")
        if not isinstance(it["support"], int) or not (1 <= it["support"] <= len(raw)):
            failures.append(f"{key}[{j}]: bad support {it['support']!r}")
    print(f"CHECK {key}: count={len(items)} (3-6 ok), min text len={min(len(i['text']) for i in items)} chars, supports={[i['support'] for i in items]}")

# 5. verdict length
v = out["verdict"]
print(f"CHECK verdict: {len(v)} chars (>=120)")
if len(v) < 120:
    failures.append("verdict shorter than 120 chars")

# 6. grounding spot-checks: phrases claimed in pros/cons/verdict must exist in raw quotes
corpus = json.dumps(raw, ensure_ascii=False).lower()
needles = [
    "only truly self-hosted option", "glad to see a new open-source alternative",
    "software looks amazing", "really robust platform", "feels good, in general",
    "35 minutes", "docker guide", "wave", "xero",
    "mongo", "mysql", "redis", "docker-compose", "upgrades and migrations",
    "mature enough", "needs of typical quickbooks organization", "glaring holes",
    "postman", "can't call api", "accountant", "unusable toy", "bank transactions",
    "abandoned", "contact us", "smtp", "glitches", "releases are once again coming regularly",
]
missing = [n for n in needles if n not in corpus]
if missing:
    failures.append(f"grounding: phrases not found in raw quotes: {missing}")
else:
    print(f"CHECK grounding: all {len(needles)} spot-checked phrases found in raw quotes: PASS")

# 7. sentiment tally for the report
tally = {}
for r in raw:
    tally[r["sentiment"]] = tally.get(r["sentiment"], 0) + 1
print("sentiment tally:", tally)

if failures:
    print("FAILURES:")
    for x in failures:
        print(" -", x)
    sys.exit(1)
print("ALL CHECKS PASSED")
