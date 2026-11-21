import json, urllib.request, time
terms = {"buxfer":"buxfer","boldin":"boldin retirement","exirio":"exirio","vyzer":"vyzer","finary":"finary","wealthica":"wealthica","8figures":"8figures","worthtracker":"worthtracker"}
out={}
for k,t in terms.items():
    url=f"https://itunes.apple.com/search?term={urllib.parse.quote(t)}&entity=software&country=us&limit=3"
    with urllib.request.urlopen(url, timeout=30) as r:
        data=json.load(r)
    rows=[]
    for it in data.get("results",[]):
        rows.append({kk: it.get(kk) for kk in ("trackName","sellerName","minimumOsVersion","version","releaseNotes","currentVersionReleaseDate","releaseDate","averageUserRating","userRatingCount","trackViewUrl","genres","languageCodesISO2A","currency","formattedPrice")})
        rows[-1]["description"]= (it.get("description") or "")
    out[k]=rows
    time.sleep(1)
with open(r"D:/Projects/finance-apps-directory/tmp-research/storedata/itunes_deep.json","w",encoding="utf-8") as f:
    json.dump(out,f,ensure_ascii=False,indent=1)
print("saved")
