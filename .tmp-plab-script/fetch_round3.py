import json, time, urllib.request, urllib.parse, os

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

jobs = [
    # comments for newly found threads
    ("c_1samqpm", "/comments/search", {"link_id": "1samqpm", "limit": "100"}),   # PL or Boldin for newbie DIY (40)
    ("c_1o2jsi1", "/comments/search", {"link_id": "1o2jsi1", "limit": "100"}),   # lifetime cost $1200 worth it (28)
    ("c_1lbefgx", "/comments/search", {"link_id": "1lbefgx", "limit": "100"}),   # sucks with MFA (8)
    ("c_1s6210z", "/comments/search", {"link_id": "1s6210z", "limit": "100"}),   # model good enough (36)
    ("c_1ruqhb4", "/comments/search", {"link_id": "1ruqhb4", "limit": "100"}),   # PL vs Boldin (28)
    ("c_1lyptsj", "/comments/search", {"link_id": "1lyptsj", "limit": "100"}),   # Trying to compare Boldin and PL (20)
    ("c_1rcotqu", "/comments/search", {"link_id": "1rcotqu", "limit": "100"}),   # % success good enough (23)
    ("c_1nd4gl5", "/comments/search", {"link_id": "1nd4gl5", "limit": "100"}),   # Mint + Projection Labs (6)
    ("c_1ssr5bg", "/comments/search", {"link_id": "1ssr5bg", "limit": "100"}),   # PL Release better tools (14)
    # selftext of key posts via title search
    ("p_1o2jsi1", "/posts/search", {"title": "lifetime cost", "subreddit": "fire", "limit": "25"}),
    ("p_maze2", "/posts/search", {"title": "dumb", "subreddit": "projectionlab", "limit": "25"}),
    ("p_1samqpm", "/posts/search", {"title": "newbie DIY", "subreddit": "DIYRetirement", "limit": "25"}),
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
