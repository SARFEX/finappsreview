# Apply fact-checker corrections to the ramp card in database/apps.json
import json, sys

sys.stdout.reconfigure(encoding="utf-8")
P = r"D:\Projects\finance-apps-directory\database\apps.json"

with open(P, encoding="utf-8") as f:
    raw = f.read()
apps = json.loads(raw)

ramp = next(a for a in apps if a.get("slug") == "ramp")

# --- correction 1: regions ---
old_regions = ramp["regions"]
assert old_regions == ["USA"], f"unexpected regions: {old_regions}"
ramp["regions"] = ["USA", "Canada", "United Kingdom", "EEA"]

# --- correction 2: descriptionShort tail ---
tail = " For US businesses."
assert ramp["descriptionShort"].endswith(tail), repr(ramp["descriptionShort"][-60:])
ramp["descriptionShort"] = ramp["descriptionShort"][: -len(tail)] + " For businesses in the US, Canada, the UK and the EEA."

# --- correction 3: descriptionLong tail ---
old_tail = " It works only for US businesses and is not intended for personal finance."
assert ramp["descriptionLong"].endswith(old_tail), repr(ramp["descriptionLong"][-90:])
new_tail = (" Ramp serves businesses in the US, Canada, the UK and the EEA "
            "(local cards in 30+ countries, platform available in 190+ countries); "
            "it is not intended for personal finance.")
ramp["descriptionLong"] = ramp["descriptionLong"][: -len(old_tail)] + new_tail

out = json.dumps(apps, indent=1, ensure_ascii=False) + "\n"

# safety: everything except the ramp entry must be untouched
before = json.loads(raw)
after = json.loads(out)
assert len(before) == len(after)
diffs = []
for b, a in zip(before, after):
    if b != a:
        assert b["slug"] == "ramp", f"unexpected change in {b['slug']}"
        diffs.append(b["slug"])
print("changed entries:", diffs)

with open(P, "w", encoding="utf-8", newline="") as f:
    f.write(out)
print("patched database/apps.json OK")
