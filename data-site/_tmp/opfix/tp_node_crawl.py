"""Node crawler for trustpilot pages using browser cookies (aws-waf-token)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

COOKIES = json.load(open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "tp", "browser_cookies.json"), encoding="utf-8"))
COOKIE = COOKIES["cookie"]
UA = COOKIES["ua"]

import urllib.request

def fetch_page(url, timeout=25):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Cookie": COOKIE,
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")

def extract_reviews(html):
    m = re.search(r'<script id="__NEXT_DATA__" type="application/json"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        return []
    try:
        j = json.loads(m.group(1))
    except Exception:
        return []
    return (j.get("props", {}).get("pageProps", {}) or {}).get("reviews") or []

if __name__ == "__main__":
    h = fetch_page("https://www.trustpilot.com/review/brex.com?page=2")
    revs = extract_reviews(h)
    print("page2 reviews:", len(revs))
    for r in revs[:3]:
        print("-", r["id"], (r.get("consumer") or {}).get("displayName"), "|", (r.get("text") or "")[:80])
