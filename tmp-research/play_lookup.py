import json, re, urllib.request, time, ssl

terms = ["buxfer","boldin","parthean","exirio","vyzer","finary","wealthica","8figures","worthtracker"]
ctx = ssl.create_default_context()
hdr = {"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36","Accept-Language":"en-US,en;q=0.9"}

def get(url):
    req = urllib.request.Request(url, headers=hdr)
    with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
        return r.read().decode("utf-8","replace")

out = {}
for t in terms:
    entry = {"candidates": []}
    try:
        html = get(f"https://play.google.com/store/search?q={t}%20finance&c=apps&hl=en&gl=us")
        ids = re.findall(r'/store/apps/details\?id=([a-zA-Z0-9._]+)', html)
        seen = []
        for pid in ids:
            if pid not in seen:
                seen.append(pid)
        # keep candidates whose id or surrounding text hints at the term
        entry["id_candidates"] = seen[:12]
    except Exception as e:
        entry["error"] = str(e)
    out[t] = entry
    time.sleep(1)

with open(r"D:/Projects/finance-apps-directory/tmp-research/storedata/play_ids.json","w",encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(json.dumps(out, indent=1))
