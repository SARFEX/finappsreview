import json, os, datetime, urllib.request, urllib.parse, time, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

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

def show_comments(tid):
    cpath = os.path.join(OUT, f"_fathom_c_{tid}.json")
    try:
        if not os.path.exists(cpath):
            get(f"{API}/comments/search?link_id={tid}&limit=100", cpath)
    except Exception as e:
        print(f"!! {tid}: {e}")
        return
    comments = json.load(open(cpath, encoding="utf-8")).get("data") or []
    print(f"===== {tid}: {len(comments)} comments")
    for c in comments:
        body = c.get("body") or ""
        dt = datetime.datetime.fromtimestamp(c["created_utc"], datetime.timezone.utc).strftime("%Y-%m-%d")
        print(f"--- u/{c.get('author')} | {dt} | score {c.get('score')} | https://www.reddit.com{c.get('permalink')}")
        print(body.replace("\n\n", " || ")[:1100])
        print()

for tid in sys.argv[1:]:
    show_comments(tid)
    time.sleep(3)
