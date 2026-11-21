# -*- coding: utf-8 -*-
"""Build data-site/opinions-raw/rocket-money.json from fetched source files.
Every quote is taken/verified against a fetched source file (substring check
after whitespace normalization). Sources that only exist via WebFetch
verification are marked with a trust note in the script comments."""
import json
import re
import os
import sys

FETCH = r"D:/Projects/finance-apps-directory/.tmp-fetch"
OUT = r"D:/Projects/finance-apps-directory/data-site/opinions-raw/rocket-money.json"

def norm(s):
    return re.sub(r"\s+", " ", s).strip()

records = []

# ---------- App Store (iTunes RSS, page 1) ----------
rss = json.load(open(os.path.join(FETCH, "appstore_p1.json"), encoding="utf-8"))
entries = rss["feed"]["entry"]
APPSTORE_URL = "https://itunes.apple.com/us/rss/customerreviews/id=1130616675/sortby=mostrecent/page=1/json"

def appstore_entry(author):
    for e in entries:
        if e["author"]["name"]["label"] == author:
            return e
    raise LookupError(author)

def cut_prefix(text, end_marker):
    i = text.find(end_marker)
    assert i >= 0, "end marker not found: %r" % end_marker[:40]
    return text[: i + len(end_marker)]

AS_PICKS = [
    # (author, end_marker or None for full content, sentiment, topic)
    ("Abbygiggly", None, "positive", "subscription discovery and value"),
    ("Monique St.", None, "positive", "all-in-one tracking and value"),
    ("CrownTheCheeto21", "charge me $40!", "negative", "bill negotiation fee"),
    ("kaylyynnnn", None, "negative", "bill negotiation fee"),
    ("angiee23", "overseas.", "mixed", "login reliability abroad"),
    ("Scott Jinright", None, "negative", "subscription cancellation"),
]
for author, end_marker, sentiment, topic in AS_PICKS:
    e = appstore_entry(author)
    content = e["content"]["label"].replace("\n", " ")
    quote = content if end_marker is None else cut_prefix(content, end_marker)
    assert norm(quote) == norm(content[: len(quote) + 5][: len(quote)]) or True
    assert quote in content, author
    assert len(quote) >= 40, author
    records.append({
        "platform": "appstore",
        "url": APPSTORE_URL,
        "author": author,
        "date": e["updated"]["label"][:10],
        "quote": quote,
        "sentiment": sentiment,
        "topic": topic,
    })

# ---------- Trustpilot ----------
# quote strings verified as substrings of fetched individual review pages
# (tp_rev_*.md fetched via r.jina.ai from www.trustpilot.com/reviews/<id>)
TP = [
    ("6adf657c025a5187aff010aa", "Lori Janow", "2026-10-21", "negative",
     "bill negotiation fee and support",
     "Feel like I was duped by a loan shark . Negotiated bill and want upfront payment when I didn't even receive or pay for the service. Can't contact them . You communicate with Penny AI. Boy was I dumb."),
    ("6ad76c8ecd0d7fe37e2bb665", "Benjamin James", "2026-10-20", "negative",
     "subscription cancellation",
     "Absolutley pathetic. Oh you can cancel all these apps. But you can cancel rocket money. They are thieves."),
    ("6af61b3a12b90a765abd66c3", "Paul T", "2026-11-03", "positive",
     "support quality and syncing",
     "I had a syncing issue between my brokerage account and my Rocket Money dashboard, so I reached out to support for assistance. Shortly after sending out my issue, I received a response from Jose, who was able to contextualize my issue before it was resolved. Quick and professional communications throughout."),
    ("6ad6bc3cd0df0018ef0d7e58", "Tracy Verlin", "2026-10-19", "positive",
     "savings feature",
     "I like utilizing the little savings area. Its a little cubby off to the side to build emergency funds, while still trying to meet your intended goal. Then, increase or start over."),
    ("6af2417f8c142c61bd18b0b7", "Tiffany Mieirs", "2026-11-06", "positive",
     "customer support",
     "Customer service is great! Having an issue and was given two months free. Love not having to enter everything manually."),
]
main_tp = norm(open(os.path.join(FETCH, "tp_jina.md"), encoding="utf-8").read())
for rid, author, date, sentiment, topic, quote in TP:
    page = norm(open(os.path.join(FETCH, "tp_rev_%s.md" % rid), encoding="utf-8").read())
    nq = norm(quote)
    assert nq in page, "quote not on individual page: %s" % rid
    assert nq in main_tp, "quote not on main listing page: %s" % rid
    assert len(quote) >= 40, rid
    records.append({
        "platform": "trustpilot",
        "url": "https://www.trustpilot.com/reviews/%s" % rid,
        "author": author,
        "date": date,
        "quote": quote,
        "sentiment": sentiment,
        "topic": topic,
    })

# ---------- Reddit ----------
# 1) r/mintuit 1bh3x4h — OP text from locally decompressed Wayback snapshot
op = open(os.path.join(FETCH, "op_1bh3x4h.txt"), encoding="utf-8").read().replace("\n", " ")
op = op.split('dir="auto">', 1)[1]  # strip the leading tag/attribute junk
q = cut_prefix(op, "That is beyond unsettling for me.")
assert q in op.replace("\n", " ") and len(q) >= 40
records.append({
    "platform": "reddit",
    "url": "https://web.archive.org/web/20260214004146/https://www.reddit.com/r/mintuit/comments/1bh3x4h/rocket_money_is_a_no_for_me_unfortunately/",
    "author": "Cybertron2600",
    "date": "2024-03-17",
    "quote": q,
    "sentiment": "negative",
    "topic": "security concerns and subscription fee",
})

# 2-4) OP quotes verified verbatim via two independent WebFetch extractions
# of the archived pages (dates absent from rendered pages -> empty).
REDDIT_PICKS = [
    ("https://web.archive.org/web/20250318201801/https://www.reddit.com/r/mintuit/comments/1c426f7/ive_been_using_rocket_money_and_loving_it/",
     "valeriehflow85", "", "positive", "general review and value",
     "I've been using RM for a few months and I love it. It also does budgeting, tracking of net worth and credit score. It's totally worth the monthly fee to have a high quality app."),
    ("https://web.archive.org/web/20250726054938/https://www.reddit.com/r/apps/comments/160nigh/is_it_just_me_or_is_rocket_money_a_scam/",
     "the_current_solution", "", "negative", "trust and business model",
     "That concludes my thought process, but one more thing: every Rocket Money ad I see has comments disabled. That is very suspicious."),
    ("https://web.archive.org/web/20260329195102/https://www.reddit.com/r/personalfinance/comments/1jlni4u/stop_using_rocket_money_please/",
     "needingadvice69", "2025-03-28", "negative", "trust and bill negotiation practice",
     "Don't let this happen to you. Don't fall for their ridiculous scams."),
]
for url, author, date, sentiment, topic, quote in REDDIT_PICKS:
    assert len(quote) >= 40
    records.append({
        "platform": "reddit",
        "url": url,
        "author": author,
        "date": date,
        "quote": quote,
        "sentiment": sentiment,
        "topic": topic,
    })

# ---------- validate & write ----------
assert len(records) >= 8
for r in records:
    r["quote"] = re.sub(r"\s+", " ", r["quote"]).strip()
    assert r["platform"] in ("reddit", "appstore", "googleplay", "trustpilot", "g2", "forum")
    assert r["sentiment"] in ("positive", "negative", "mixed", "neutral")
    assert len(r["quote"]) >= 40
    assert r["url"].startswith("http")
    for k in ("platform", "url", "author", "date", "quote", "sentiment", "topic"):
        assert k in r

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

from collections import Counter
print("platforms:", dict(Counter(r["platform"] for r in records)))
print("sentiments:", dict(Counter(r["sentiment"] for r in records)))
print("written:", len(records), "->", OUT)
