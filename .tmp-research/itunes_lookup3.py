import json, urllib.request, urllib.parse, sys

LOOKUPS = [
    ("search", "финуслуги вклады займы", "ru"),
    ("lookup", "ru.finuslugi.app", "ru"),
    ("lookup", "ru.moex.finuslugi", "ru"),
    ("search", "домклик сбербанк", "ru"),
    ("lookup", "ru.domclick.app", "ru"),
]

out = {}
for kind, q, country in LOOKUPS:
    if kind == "search":
        url = ("https://itunes.apple.com/search?term=" + urllib.parse.quote(q)
               + "&country=" + country + "&entity=software&limit=8")
    else:
        url = "https://itunes.apple.com/lookup?bundleId=" + urllib.parse.quote(q) + "&country=" + country
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            data = json.load(r)
    except Exception as e:
        out[q] = {"error": str(e)}
        continue
    apps = []
    for it in data.get("results", []):
        apps.append({
            "trackName": it.get("trackName"),
            "sellerName": it.get("sellerName"),
            "bundleId": it.get("bundleId"),
            "averageUserRating": it.get("averageUserRating"),
            "userRatingCount": it.get("userRatingCount"),
            "version": it.get("version"),
            "releaseDate": (it.get("releaseDate") or "")[:10],
            "currentVersionReleaseDate": (it.get("currentVersionReleaseDate") or "")[:10],
            "minimumOsVersion": it.get("minimumOsVersion"),
            "languageCodesISO2A": it.get("languageCodesISO2A"),
        })
    out[q] = apps

with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("done")
