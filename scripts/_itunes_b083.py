import json, urllib.request, sys
sys.stdout.reconfigure(encoding='utf-8')

queries = [
    ("gopay", "id", "gopay"),
    ("ovo", "id", "ovo"),
    ("dana", "id", "dana"),
    ("linkaja", "id", "linkaja"),
    ("shopeepay", "id", "shopeepay"),
    ("momo", "vn", "momo"),
    ("zalopay", "vn", "zalopay"),
    ("merpay", "jp", "merpay"),
    ("kakaopay", "kr", "kakao pay"),
    ("naverpay", "kr", "naver pay"),
    ("toss", "kr", "toss"),
]

for slug, country, term in queries:
    url = f"https://itunes.apple.com/search?term={urllib.parse.quote(term)}&country={country}&entity=software&limit=5"
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            d = json.load(r)
    except Exception as e:
        print(f"=== {slug}: ERROR {e}")
        continue
    print(f"=== {slug} ({country}, term={term})")
    for x in d.get("results", []):
        print(json.dumps({
            "trackId": x.get("trackId"), "name": x.get("trackName"),
            "seller": x.get("sellerName"), "bundle": x.get("bundleId"),
            "version": x.get("version"), "rating": x.get("averageUserRating"),
            "count": x.get("userRatingCount"),
            "curRel": x.get("currentVersionReleaseDate"),
            "firstRel": x.get("releaseDate"),
            "minOs": x.get("minimumOsVersion"), "price": x.get("formattedPrice"),
            "devUrl": x.get("sellerUrl"), "langs": x.get("supportedDevices") and len(x.get("supportedDevices")),
        }, ensure_ascii=False))
    print()
