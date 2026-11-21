import json, os, datetime, urllib.request, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = r"D:\Projects\finance-apps-directory\data-site\opinions-raw"
API = "https://arctic-shift.photon-reddit.com/api"

THREADS = {
    "1nlnslh": "Bookkeeping/syft-fathomhq-experience",
    "1kl23ra": "Accounting/fathom-syft-or-liveflow-for-xero-reporting",
    "1arlnhd": "FPandA/causal-or-fathom-hq-for-xero-integration",
    "1jd6vhf": "Accounting/finance-tool-similar-to-fathom",
    "1qq0m7e": "CFO/what-scenario-planning-software-actually-works",
    "1rzfzzs": "CFO/how-are-you-actually-using-ai-in-your",
    "18f0phm": "Bookkeeping/qb-connects-w-fathom",
    "xqq2w9":  "FPandA/fpa-software-recommendations",
}

def get(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": "research-script/0.1"})
    with urllib.request.urlopen(req, timeout=40) as r:
        data = r.read()
    with open(path, "wb") as f:
        f.write(data)
    return json.loads(data)

for tid, label in THREADS.items():
    cpath = os.path.join(OUT, f"_fathom_c_{tid}.json")
    spath = os.path.join(OUT, f"_fathom_s_{tid}.json")
    try:
        if not os.path.exists(cpath):
            get(f"{API}/comments/search?link_id={tid}&limit=100", cpath)
        if not os.path.exists(spath):
            get(f"{API}/posts/ids?ids={tid}", spath)
    except Exception as e:
        print(f"!! {tid} fetch error: {e}")
        continue

    subs = json.load(open(spath, encoding="utf-8")).get("data") or []
    if subs:
        s = subs[0]
        dt = datetime.datetime.utcfromtimestamp(s["created_utc"]).strftime("%Y-%m-%d")
        print(f"=== THREAD {tid} r/{s.get('subreddit')} '{s.get('title')}' by u/{s.get('author')} {dt}")

    comments = json.load(open(cpath, encoding="utf-8")).get("data") or []
    print(f"    ({len(comments)} comments fetched)")
    for c in comments:
        body = c.get("body") or ""
        if "fathom" in body.lower():
            dt = datetime.datetime.utcfromtimestamp(c["created_utc"]).strftime("%Y-%m-%d")
            print(f"--- u/{c.get('author')} | {dt} | score {c.get('score')} | {c.get('permalink')}")
            print(body.replace("\n\n", " || ")[:1500])
            print()
