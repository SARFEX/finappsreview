import json, re
BATCH = r"D:\Projects\finance-apps-directory\data\apps\batch-b115.json"
with open(BATCH, encoding="utf-8") as f: batch = json.load(f)
SCHEMA = r"D:\Projects\finance-apps-directory\schema\criteria.json"
with open(SCHEMA, encoding="utf-8") as f: schema = json.load(f)
keys = [fd["key"] for fd in schema["fields"]]
lat = re.compile(r"[A-Za-z]"); cyr = re.compile(r"[А-Яа-яЁё]")
out = []
for rec in batch:
    for k in keys:
        v = rec.get(k)
        vals = [v] if isinstance(v, str) else (v if isinstance(v, list) else [])
        for s in vals:
            if not isinstance(s, str): continue
            for tok in re.split(r"[\s«»(),;:!?\.]+", s):
                if lat.search(tok) and cyr.search(tok):
                    out.append(f"{rec['name']}: '{k}' MIXED token: {ascii(tok)}")
open(r"D:\Projects\finance-apps-directory\.ctrl-b115\mixed.txt","w",encoding="utf-8").write("\n".join(out) if out else "no truly mixed tokens")
print(len(out), "mixed tokens")
