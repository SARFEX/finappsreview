import json, urllib.request, urllib.parse, sys

QUERIES = [
    ("refinanceiq", "us", "en"),
    ("loan calculator debt planner chuchutrain", "us", "en"),
    ("домклик", "ru", "ru"),
    ("финуслуги", "ru", "ru"),
    ("сравни кредит осаго", "ru", "ru"),
    ("банки.ру кредит займы", "ru", "ru"),
    ("check24", "de", "de"),
    ("verivox", "de", "de"),
    ("smava", "de", "de"),
    ("auxmoney", "de", "de"),
    ("hesapkurdu", "tr", "tr"),
    ("rong360", "us", "en"),
    ("融360", "cn", "zh"),
]

out = {}
for term, country, lang in QUERIES:
    url = ("https://itunes.apple.com/search?term=" + urllib.parse.quote(term)
           + "&country=" + country + "&entity=software&limit=5&lang=" + lang + "_US" if lang != "ru" else
           "https://itunes.apple.com/search?term=" + urllib.parse.quote(term)
           + "&country=" + country + "&entity=software&limit=5&lang=ru")
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            data = json.load(r)
    except Exception as e:
        out[term + "@" + country] = {"error": str(e)}
        continue
    apps = []
    for it in data.get("results", []):
        apps.append({
            "trackName": it.get("trackName"),
            "sellerName": it.get("sellerName"),
            "artistName": it.get("artistName"),
            "bundleId": it.get("bundleId"),
            "averageUserRating": it.get("averageUserRating"),
            "userRatingCount": it.get("userRatingCount"),
            "version": it.get("version"),
            "releaseDate": it.get("releaseDate"),
            "currentVersionReleaseDate": it.get("currentVersionReleaseDate"),
            "minimumOsVersion": it.get("minimumOsVersion"),
            "price": it.get("price"),
            "formattedPrice": it.get("formattedPrice"),
            "genres": it.get("genres"),
            "languageCodesISO2A": it.get("languageCodesISO2A"),
            "trackId": it.get("trackId"),
        })
    out[term + "@" + country] = apps

with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("done")
