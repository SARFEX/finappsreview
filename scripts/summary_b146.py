import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
p = r"D:\Projects\finance-apps-directory\data\apps\batch-b146.json"
batch = json.load(open(p, encoding="utf-8"))
print("records:", len(batch))
for r in batch:
    vn = r.get("verificationNotes")
    flag = "YES" if vn else "no "
    line = "- {}: notes={} | pricingModel={} | cashflow={} | yearLatest={} | multiUser={}".format(
        r["slug"], flag, r["pricingModel"], r["cashflowForecast"], r["yearLatestRelease"], r["multiUser"])
    print(line)
