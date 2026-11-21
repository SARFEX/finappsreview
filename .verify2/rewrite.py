import json, sys
slug = sys.argv[1]
BASE = "D:/Projects/finance-apps-directory/data-site/opinions"
V = json.load(open("verdicts.json", encoding="utf-8"))
d = json.load(open(f"{BASE}/{slug}.json", encoding="utf-8"))
kept = []
for i, op in enumerate(d["opinions"]):
    key = f"{slug}#{i}"
    if key in V and V[key][0] == "kept":
        kept.append(op)
d["opinions"] = kept
json.dump(d, open(f"{BASE}/{slug}.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
n_total = len(json.dumps([])) and sum(1 for k in V if k.startswith(slug+"#"))
dropped = sum(1 for k in V if k.startswith(slug+"#") and V[k][0]=="dropped")
print(f"{slug}.json rewritten: {len(kept)} kept, {dropped} dropped (of {len(kept)+dropped} verified)")
