import json, collections
p = r"D:\Projects\finance-apps-directory\data\apps\batch-b044.json"
dups = []
def hook(pairs):
    for k, c in collections.Counter(k for k, _ in pairs).items():
        if c > 1: dups.append(k)
    return dict(pairs)
data = json.load(open(p, encoding="utf-8"), object_pairs_hook=hook)
out = []
out.append("records: %d" % len(data))
out.append("duplicate keys: %s" % (dups if dups else "none"))
out.append("with verificationNotes: %d" % sum(1 for r in data if r.get("verificationNotes")))
out.append("leap dataMonetization: %s" % [r["dataMonetization"] for r in data if r["slug"] == "leap"])
out.append("emoh dataExport: %s" % [r["dataExport"] for r in data if r["slug"] == "emoh-pay"])
out.append("emoh multiCurrency in features: %s" % [("multiCurrency" in r["features"]) for r in data if r["slug"] == "emoh-pay"])
out.append("spriggy gpRating/count: %s" % [(r["googlePlayRating"], r["ratingsCount"]) for r in data if r["slug"] == "spriggy"])
out.append("null notes left: %s" % [r["slug"] for r in data if r.get("verificationNotes") is None])
open(r"D:\Projects\finance-apps-directory\_tmp\ctrl_b044_final_out.txt", "w", encoding="utf-8").write("\n".join(out))
print("done")
