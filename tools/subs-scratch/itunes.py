import json, sys, io, urllib.request, urllib.parse

def search(term, country="us", limit=50):
    q = urllib.parse.urlencode({"term": term, "country": country, "entity": "software", "limit": limit})
    url = f"https://itunes.apple.com/search?{q}"
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)["results"]

terms = sys.argv[1:]
out = io.open(sys.argv[0].replace("itunes.py","itunes_out.txt"), "a", encoding="utf-8")
seen = set()
for t in terms:
    try:
        for a in search(t):
            name = a.get("trackName", "")
            seller = a.get("sellerName", "") or a.get("artistName", "")
            site = a.get("sellerUrl", "") or a.get("trackViewUrl", "")
            if name.lower() in seen: continue
            seen.add(name.lower())
            out.write(f"{name}\t{seller}\t{site}\t[{t}]\n")
    except Exception as e:
        out.write(f"ERR {t}: {e}\n")
out.close()
print("done")
