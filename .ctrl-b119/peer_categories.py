import json, glob, os, collections

ROOT = "D:/Projects/finance-apps-directory"
targets = {"mindbody", "fresha", "servicetitan", "toast", "procore", "sq-spa-booking", "glossgenius", "boulevard", "vagaro"}
cats = collections.Counter()
peers = []
for path in glob.glob(os.path.join(ROOT, "data", "apps", "batch-*.json")):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        continue
    if not isinstance(data, list):
        continue
    for r in data:
        slug = r.get("slug", "")
        name = (r.get("name") or "").lower()
        if slug in targets or name in {"fresha", "servicetitan", "toast", "vagaro", "boulevard", "glossgenius"}:
            peers.append((os.path.basename(path), r.get("name"), r.get("category")))
        cats[r.get("category")] += 1

print("PEER RECORDS (vertical SaaS):")
for p in peers:
    print(" -", *p)
print("\nCATEGORY DISTRIBUTION ACROSS CATALOG:")
for k, v in cats.most_common():
    print(f" {k}: {v}")
