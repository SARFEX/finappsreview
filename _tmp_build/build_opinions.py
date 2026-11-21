# Build data-site/opinions-raw/hunter-vault.json from verified sources:
#  - App Store reviews: _tmp_fetch/hv_reviews_ph.json (iTunes RSS, verified against live PH page HTML)
#  - Reddit comments:   _tmp_fetch/as_*.json, asc_*.json (Arctic Shift archive of Reddit API bodies)
import json, os, io, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

FETCH = "D:/Projects/finance-apps-directory/_tmp_fetch"
OUT = "D:/Projects/finance-apps-directory/data-site/opinions-raw/hunter-vault.json"
AS_URL = "https://apps.apple.com/ph/app/hunter-vault-gamified-budget/id6761086056"

records = []

# ---------- App Store (PH storefront; texts verified present on the page HTML) ----------
d = json.load(open(FETCH + "/hv_reviews_ph.json", encoding="utf-8"))
entries = d["feed"]["entry"]

as_meta = {
    "14725386622": ("mixed", "widget bug"),
    "14660646115": ("mixed", "flexibility of expense editing"),
    "14652718009": ("negative", "monthly-only budgeting"),
    "14630377021": ("positive", "gamification motivation"),
    "14317213069": ("neutral", "credit card payment not linked to debt tracker"),
    "14287289656": ("neutral", "shared/partner tracking request"),
    "14268353216": ("positive", "goals feature vs real bank balances"),
    "14240278636": ("positive", "RPG structure, XP, UI"),
    "14123145311": ("positive", "consistency via gamification"),
    "14070255368": ("positive", "leveling up in real life"),
    "14001199080": ("positive", "simpler than Excel; bank transfers UX"),
}

for e in entries:
    rid = e["id"]["label"]
    body = e["content"]["label"]
    title = e["title"]["label"]
    quote = body if len(body) >= 40 else title + " — " + body
    sent, topic = as_meta[rid]
    records.append({
        "platform": "appstore",
        "url": AS_URL,
        "author": e["author"]["name"]["label"],
        "date": e["updated"]["label"][:10],
        "quote": quote,
        "sentiment": sent,
        "topic": topic,
    })

# ---------- Reddit (verbatim comment bodies from Arctic Shift; developer account excluded) ----------
# thread id -> (subreddit, dev-author confirmed via Arctic Shift post search)
subs = {
    "1tgpr6y": "SideProject",
    "1tueffd": "indiehackersindia",
    "1tundua": "ProductivityApps",
    "1tr507d": "adultingph",
    "1suqbey": "AppStoreOptimization",
    "1t3bah6": "buhaydigital",
}

# comment id -> (file, sentiment, topic, quote-from:'full' or char count)
def get_body(fname, cid):
    data = json.load(open(FETCH + "/" + fname, encoding="utf-8"))["data"]
    for c in data:
        if c["id"] == cid:
            return c["author"], c["created_utc"], c["body"]
    raise SystemExit("comment not found: " + cid)

from datetime import datetime, timezone

def iso(ts):
    return datetime.fromtimestamp(ts, timezone.utc).date().isoformat()

def permalink(tid, cid):
    return "https://www.reddit.com/r/%s/comments/%s/comment/%s/" % (subs[tid], tid, cid)

reddit_picks = [
    # (thread, comment id, file, sentiment, topic, quote builder)
    ("1tgpr6y", "omi7rh7", "as_1tgpr6y.json", "mixed", "onboarding friction, data privacy", "full"),
    ("1tueffd", "opucw6q", "as_1tueffd.json", "positive", "first-install impression; local/no signup", "full"),
    ("1tueffd", "opaxli9", "as_1tueffd.json", "positive", "gamified money motivation", "full"),
    ("1tundua", "owrca39", "as_1tundua.json", "mixed", "partner/family shared tracking request", "full"),
    ("1tundua", "opamp6m", "as_1tundua.json", "positive", "hype for saving goals", "full"),
    ("1tundua", "opip8od", "as_1tundua.json", "negative", "retention after novelty wears off", "full"),
    ("1tr507d", "ooogehx", "asc_1tr507d.json", "negative", "undeclared self-promotion (trust)", "first-two-sentences"),
    ("1tr507d", "oonv1bb", "asc_1tr507d.json", "positive", "early impression; bi-weekly salary custom date", "full"),
    ("1suqbey", "oi80wqk", "as_aso.json", "mixed", "ASO/listing critique, positioning vs competitors", "first-para"),
    ("1t3bah6", "ojtv8dm", "asc_1t3bah6.json", "mixed", "gamification abuse (fake logging)", "first-two-lines"),
]

import re

for tid, cid, fname, sent, topic, mode in reddit_picks:
    author, ts, body = get_body(fname, cid)
    if mode == "full":
        quote = body
    elif mode == "first-two-sentences":
        quote = body.split("\n")[0].strip()
    elif mode == "first-para":
        quote = body.split("\n\n")[0].strip()
    elif mode == "first-two-lines":
        parts = body.split("\n\n")
        quote = parts[0] + "\n\n" + parts[1]
    assert len(quote) >= 40, (cid, len(quote))
    records.append({
        "platform": "reddit",
        "url": permalink(tid, cid),
        "author": author,
        "date": iso(ts),
        "quote": quote,
        "sentiment": sent,
        "topic": topic,
    })

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

# ---------- self-check ----------
from collections import Counter
print("written:", len(records))
print("by platform:", Counter(r["platform"] for r in records))
print("by sentiment:", Counter(r["sentiment"] for r in records))
print("min quote length:", min(len(r["quote"]) for r in records))
for r in records:
    if len(r["quote"]) < 40:
        print("TOO SHORT:", r["author"])
print("saved to", OUT)
