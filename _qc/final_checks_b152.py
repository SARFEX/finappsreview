import json, io, sys

p = r"D:\Projects\finance-apps-directory\data\apps\batch-b152.json"
raw = open(p, encoding="utf-8").read()
data = json.loads(raw)
out = io.StringIO()
w = out.write

stale = ["паймес", "2026.9", "Schemax", "23,95", '"verificationNotes": null']
for s in stale:
    w(f"stale {s!r}: {'FOUND' if s in raw else 'absent'}\n")

for r in data:
    if not r["verificationNotes"]:
        w(f"EMPTY notes: {r['slug']}\n")

g = next(r for r in data if r["slug"] == "giddh")
m = next(r for r in data if r["slug"] == "myob")
ro = next(r for r in data if r["slug"] == "rounded")
w(f"giddh: developer={g['developer']!r}, platforms={g['platforms']}, bankSync={g['bankSync']}, dataExport={g['dataExport']}, userScale={g['userScale']}, regions={g['regions']}\n")
w(f"myob: latest={m['latestVersion']!r}, dataStorage={m['dataStorage']}, priceDetails={m['priceDetails'][:60]!r}...\n")
w(f"rounded: developer={ro['developer']!r}, platforms={ro['platforms']}, multiUser={ro['multiUser']}, priceDetails={ro['priceDetails'][:60]!r}...\n")
w(f"records with notes: {sum(1 for r in data if r['verificationNotes'])}/{len(data)}\n")

sys.stdout.buffer.write(out.getvalue().encode("utf-8"))
