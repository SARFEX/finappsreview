import json, time, urllib.request, os

BASE = "https://arctic-shift.photon-reddit.com/api"
DATA = "D:/Projects/finance-apps-directory/.tmp-plab/data2"
os.makedirs(DATA, exist_ok=True)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

def fetch(path, params):
    url = BASE + path + "?" + "&".join(f"{k}={urllib.parse.quote(str(v))}" for k, v in params.items())
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.loads(r.read().decode("utf-8"))
            if d.get("error"):
                print("ERR", path, params, d.get("error"), flush=True)
                time.sleep(15)
                continue
            return d
        except Exception as e:
            print("EXC", path, params, e, flush=True)
            time.sleep(15)
    return None

import urllib.parse

jobs = [
    ("p_boldin", "/posts/search", {"title": "projection", "subreddit": "Boldin", "limit": "25"}),
    ("p_diy", "/posts/search", {"title": "projection", "subreddit": "DIYRetirement", "limit": "25"}),
    ("p_maze", "/posts/search", {"title": "maze", "subreddit": "projectionlab", "limit": "25"}),
    ("p_fire", "/posts/search", {"title": "projection", "subreddit": "fire", "limit": "50"}),
    ("p_rplab_old", "/posts/search", {"title": "projectionlab", "subreddit": "projectionlab", "limit": "100", "after": "1700000000"}),
    ("c_bogleheads", "/comments/search", {"body": "projectionlab", "subreddit": "Bogleheads", "limit": "50"}),
    ("c_mmm", "/comments/search", {"body": "projectionlab", "subreddit": "MrMoneyMustache", "limit": "50"}),
    ("c_finindep", "/comments/search", {"body": "projectionlab", "subreddit": "financialindependence", "limit": "50"}),
    ("c_1owbyb6", "/comments/search", {"link_id": "1owbyb6", "limit": "100"}),
    ("c_1x8pmto", "/comments/search", {"link_id": "1x8pmto", "limit": "100"}),
    ("c_1xcpj0o", "/comments/search", {"link_id": "1xcpj0o", "limit": "100"}),
    ("c_1lh4rl6", "/comments/search", {"link_id": "1lh4rl6", "limit": "100"}),
    ("c_1sy6diz", "/comments/search", {"link_id": "1sy6diz", "limit": "100"}),
    ("c_1qdz0m3", "/comments/search", {"link_id": "1qdz0m3", "limit": "100"}),
    ("c_1vrxtl5", "/comments/search", {"link_id": "1vrxtl5", "limit": "100"}),
    ("c_1vpostj", "/comments/search", {"link_id": "1vpostj", "limit": "100"}),
    ("c_1xo2vlj", "/comments/search", {"link_id": "1xo2vlj", "limit": "100"}),
    ("c_1xnwftz", "/comments/search", {"link_id": "1xnwftz", "limit": "100"}),
]

for name, path, params in jobs:
    out = f"{DATA}/{name}.json"
    if os.path.exists(out):
        print("skip", name, flush=True)
        continue
    d = fetch(path, params)
    if d:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)
        n = len(d.get("data") or [])
        print("OK", name, n, flush=True)
    time.sleep(10)
print("DONE", flush=True)
