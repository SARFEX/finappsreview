import json, os, datetime, urllib.request, urllib.parse, time, sys

OUT = r"D:\Projects\finance-apps-directory\data-site\opinions-raw"
API = "https://arctic-shift.photon-reddit.com/api"

def get(url, path):
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-script/0.1"})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
            with open(path, "wb") as f:
                f.write(data)
            return json.loads(data)
        except Exception as e:
            last = e
            time.sleep(10)
    raise last

SR = sys.argv[1]
url = f"{API}/posts/search?title={urllib.parse.quote('fathom')}&subreddit={SR}&limit=100"
path = os.path.join(OUT, f"_fathom_posts_{SR}.json")
d = get(url, path)
rows = d.get("data") or []
print(f"===== r/{SR}: {len(rows)} posts with 'fathom' in title")
for s in rows:
    dt = datetime.datetime.fromtimestamp(s["created_utc"], datetime.timezone.utc).strftime("%Y-%m-%d")
    print(f"--- {s['id']} | {dt} | u/{s.get('author')} | {s.get('num_comments')}c | {s.get('title')}")
    print(f"    https://www.reddit.com{s.get('permalink')}")
    st = (s.get("selftext") or "").replace("\n\n", " || ")
    if st and "fathom" in st.lower():
        print(f"    SELFTEXT: {st[:600]}")
