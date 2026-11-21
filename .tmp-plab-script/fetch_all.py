import json, time, urllib.request, os

BASE = "https://arctic-shift.photon-reddit.com/api"
DATA = "D:/Projects/finance-apps-directory/.tmp-plab/data"
os.makedirs(DATA, exist_ok=True)

def fetch(path, params):
    url = BASE + path + "?" + "&".join(f"{k}={v}" for k, v in params.items())
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                d = json.loads(r.read().decode("utf-8"))
            if d.get("error"):
                print("ERR", path, params, d.get("error"))
                time.sleep(20)
                continue
            return d
        except Exception as e:
            print("EXC", path, params, e)
            time.sleep(20)
    return None

jobs = [
    # searches for threads
    ("posts_search_boldin", "/posts/search", {"title": "projection", "subreddit": "Boldin", "limit": "25"}),
    ("posts_search_diy", "/posts/search", {"title": "projectionlab", "subreddit": "DIYRetirement", "limit": "25"}),
    ("posts_search_maze", "/posts/search", {"title": "maze", "subreddit": "projectionlab", "limit": "25"}),
    ("posts_search_fire", "/posts/search", {"title": "projection", "subreddit": "fire", "limit": "50"}),
    ("posts_search_bogleheads_c", "/comments/search", {"body": "projectionlab", "subreddit": "Bogleheads", "limit": "50"}),
    ("posts_search_mmm", "/comments/search", {"body": "projectionlab", "subreddit": "MrMoneyMustache", "limit": "50"}),
    ("posts_search_fi_comments", "/comments/search", {"body": "projectionlab", "subreddit": "financialindependence", "limit": "50"}),
    # comments for known threads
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
    # post selftext for known threads
    ("p_1owbyb6", "/posts/search", {"ids": "1owbyb6"}),
    ("p_1xcpj0o", "/posts/search", {"ids": "1xcpj0o"}),
    ("p_1qdz0m3", "/posts/search", {"ids": "1qdz0m3"}),
]

for name, path, params in jobs:
    out = f"{DATA}/{name}.json"
    if os.path.exists(out):
        print("skip", name)
        continue
    d = fetch(path, params)
    if d:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)
        n = len(d.get("data") or [])
        print("OK", name, n)
    time.sleep(12)
print("DONE")
