import json, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RAW = r"D:\Projects\finance-apps-directory\data-site\opinions-raw"

def load(p):
    return json.load(open(os.path.join(RAW, p), encoding="utf-8"))

def comment_body(path, cid):
    for c in load(path)["data"]:
        if c["id"] == cid:
            return c["body"], c["created_utc"], c["author"], c["permalink"]
    raise SystemExit(f"comment {cid} not found in {path}")

def post_body(path, pid):
    for s in load(path)["data"]:
        if s["id"] == pid:
            return s["selftext"], s["created_utc"], s["author"], s["permalink"]
    raise SystemExit(f"post {pid} not found in {path}")

def span(body, start, end):
    i = body.index(start)
    j = body.index(end, i) + len(end)
    return body[i:j].strip()

import datetime
def d(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%d")

records = []

def rec(platform, url, author, date, quote, sentiment, topic):
    records.append({
        "platform": platform,
        "url": url,
        "author": author,
        "date": date,
        "quote": quote,
        "sentiment": sentiment,
        "topic": topic,
    })

# --- Reddit comments (exact text pulled from Arctic-Shift archives) ---

b, ts, a, pl = comment_body("_fathom_c_1qq0m7e.json", "o2deb25")
q = span(b, "Love Fathom", "forecasting perspective.")
rec("reddit", "https://www.reddit.com" + pl, "u/" + a, d(ts), q, "positive",
    "loves Fathom for forecasting at a lower price point")

b, ts, a, pl = comment_body("_fathom_c_krfg07.json", "giah29c")
q = b.strip()
rec("reddit", "https://www.reddit.com" + pl, "u/" + a, d(ts), q, "positive",
    "big fan of Fathom; compares with Float for cashflow reports")

b, ts, a, pl = comment_body("_fathom_c_1v1lix3.json", "oyoxdye")
q = b.strip()
rec("reddit", "https://www.reddit.com" + pl, "u/" + a, d(ts), q, "positive",
    "uses Fathom for reporting and forecasting")

b, ts, a, pl = comment_body("_fathom_c_1kl23ra.json", "ms2ei4e")
q = span(b, "FathomHQ - pretty reporting", "without asking too many questions.")
rec("reddit", "https://www.reddit.com" + pl, "u/" + a, d(ts), q, "mixed",
    "pretty templated reports, but limited report customisability")

b, ts, a, pl = comment_body("_fathom_c_aijjw6.json", "eeospa7")
q = span(b, "Fathom is really easy", "month/quarter/year.")
rec("reddit", "https://www.reddit.com" + pl, "u/" + a, d(ts), q, "mixed",
    "easy with QBO/Xero imports, painful to maintain Excel templates")

b, ts, a, pl = comment_body("_fathom_c_1arlnhd.json", "kr7b7z5")
q = span(b, "I have used both", "cookie-cutter templates.")
rec("reddit", "https://www.reddit.com" + pl, "u/" + a, d(ts), q, "mixed",
    "left after hitting a wall with data performance and customization")

b, ts, a, pl = post_body("_fathom_posts_Accounting.json", "1wu5f7y")
q = span(b, "My firm is paying an arm and a leg", "conference meetings with clients.")
rec("reddit", "https://www.reddit.com" + pl, "u/" + a, d(ts), q, "negative",
    "Fathom too expensive; firm plans to replace it with Claude")

b, ts, a, pl = post_body("_fathom_posts_Bookkeeping.json", "1j6aywd")
q = span(b, "I’ve used Fathom HQ", "aren’t as expensive?")
rec("reddit", "https://www.reddit.com" + pl, "u/" + a, d(ts), q, "negative",
    "Fathom HQ a bit pricey for bookkeeping clients")

# --- Capterra (verbatim from https://www.capterra.com/p/136476/Fathom/reviews/) ---

rec("capterra", "https://www.capterra.com/p/136476/Fathom/reviews/", "Matt S.", "2023-09-14",
    "Fathom saves us hundreds (yes, hundreds) of hours per month in labor since we can build a template and copy it between entities.",
    "positive", "saves hundreds of hours monthly via reusable report templates")

rec("capterra", "https://www.capterra.com/p/136476/Fathom/reviews/", "Robin T.", "2023-08-03",
    "What i was looking for was an easy forecasting tool to help my business with cashflow. What i got was something even better which will help my business and that of my clients no end",
    "positive", "cashflow forecasting tool exceeded expectations")

rec("capterra", "https://www.capterra.com/p/136476/Fathom/reviews/", "Alexandra M.", "2023-03-30",
    "Fathom can sometimes be confusing to use. For example, Fathom doesn't include tax in the expenses exported to the software.",
    "negative", "confusing UX; tax not included in exported expenses")

# --- G2 (verbatim from https://www.g2.com/products/fathom/reviews) ---

rec("g2", "https://www.g2.com/products/fathom/reviews", "Kelly S.", "2018-05-18",
    "I like the ease it can pull financial data from Quickbooks Online and, after setting a few KPIs, can produce a repeatable report easy for business owners to read who don't want to stare at a sheet of numbers.",
    "positive", "repeatable KPI reports from QuickBooks Online, great for board reports")

rec("g2", "https://www.g2.com/products/fathom/reviews", "Neha P.", "2018-01-29",
    "I don’t like that you have to continually upload the date it does t refresh automatically quickly",
    "negative", "requires continual manual data upload; no fast auto-refresh")

out = os.path.join(RAW, "fathom.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

print("records:", len(records))
from collections import Counter
print(Counter(r["sentiment"] for r in records))
print(Counter(r["platform"] for r in records))
for r in records:
    print(f"- [{r['platform']}] {r['author']} {r['date']} {r['sentiment']} :: {r['quote'][:80]}... ({len(r['quote'])} chars)")
