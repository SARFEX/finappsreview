import json, sys, urllib.request, time

terms = ["buxfer","boldin","projectionlab","ontrajectory","exirio","vyzer","parthean","finary","utluna","wealthica","8figures","worthtracker"]
out = {}
for t in terms:
    url = f"https://itunes.apple.com/search?term={t}&entity=software&country=us&limit=4"
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            data = json.load(r)
        rows = []
        for it in data.get("results", []):
            rows.append({
                "trackName": it.get("trackName"),
                "sellerName": it.get("sellerName"),
                "bundleId": it.get("bundleId"),
                "price": it.get("price"),
                "averageUserRating": it.get("averageUserRating"),
                "userRatingCount": it.get("userRatingCount"),
                "version": it.get("version"),
                "releaseDate": it.get("releaseDate"),
                "currentVersionReleaseDate": it.get("currentVersionReleaseDate"),
                "trackViewUrl": it.get("trackViewUrl"),
                "genres": it.get("genres"),
                "languages": (it.get("languageCodesISO2A") or [])[:20],
                "desc_start": (it.get("description") or "")[:700],
            })
        out[t] = rows
    except Exception as e:
        out[t] = f"ERROR: {e}"
    time.sleep(1)

with open(r"D:/Projects/finance-apps-directory/tmp-research/storedata/itunes_us.json","w",encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("done", {k: (len(v) if isinstance(v,list) else v) for k,v in out.items()})
