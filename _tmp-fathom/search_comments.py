import json, os, datetime, urllib.request, urllib.parse, sys

OUT = r"D:\Projects\finance-apps-directory\data-site\opinions-raw"
API = "https://arctic-shift.photon-reddit.com/api"

def get(url, path):
    import time
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-script/0.1"})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
            with open(path, "wb") as f:
                f.write(data)
            return json.loads(data)
        except Exception as e:
            last = e
            print(f"   retry {attempt+1} after error: {e}")
            time.sleep(12)
    raise last

def dump_comments(tag, url):
    path = os.path.join(OUT, f"_fathom_q_{tag}.json")
    try:
        d = get(url, path)
    except Exception as e:
        print(f"!! {tag}: {e}")
        return
    data = d.get("data") or []
    print(f"===== {tag} : {len(data)} comments")
    for c in data:
        body = c.get("body") or ""
        dt = datetime.datetime.fromtimestamp(c["created_utc"], datetime.timezone.utc).strftime("%Y-%m-%d")
        print(f"--- u/{c.get('author')} | {dt} | r/{c.get('subreddit')} | score {c.get('score')} | https://www.reddit.com{c.get('permalink')}")
        print(body.replace("\n\n", " || ")[:900])
        print()

SR = sys.argv[1] if len(sys.argv) > 1 else "Accounting"
TERM = sys.argv[2] if len(sys.argv) > 2 else "fathom"
import time
time.sleep(3)
dump_comments(f"{SR}_{TERM}", f"{API}/comments/search?body={urllib.parse.quote(TERM)}&subreddit={SR}&limit=100")
