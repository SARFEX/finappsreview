import json, io, sys

p = r"D:\Projects\finance-apps-directory\data\apps\batch-b152.json"
data = json.load(open(p, encoding="utf-8"))
stale = ["паймес", "2026.9", "Schemax", "23,95", "29,95", "210 AUD"]
out = io.StringIO()
w = out.write
bad = 0
for r in data:
    for k, v in r.items():
        if k == "verificationNotes":
            continue
        text = json.dumps(v, ensure_ascii=False)
        for s in stale:
            if s in text:
                w(f"STALE in {r['slug']}.{k}: {s!r}\n")
                bad += 1
w(f"stale values outside verificationNotes: {bad}\n")
sys.stdout.buffer.write(out.getvalue().encode("utf-8"))
