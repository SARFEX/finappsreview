"""Collector: build candidate NEW opinions for packages short on counts/sentiment.
Sources: App Store RSS (cached rss_reviews.json), google play pages (parsed), wayback-free.
Writes candidates.json for manual review before apply."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from play_reviews3 import parse as parse_play

RSS = json.load(open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "rss_reviews.json"), encoding="utf-8"))


def rss_url(aid, page):
    return f"https://itunes.apple.com/us/rss/customerreviews/page={page}/id={aid}/sortby=mostrecent/json"


def from_rss(slug, aid, want, exclude_heads=()):
    """want = {'pos': n, 'neg': n}; returns list of candidate opinions."""
    cands = []
    for page, rows in RSS[slug].items():
        for e in rows:
            text = (e.get("content") or "").strip()
            if len(text) < 40:
                continue
            r = int(e.get("rating") or 3)
            sent = "positive" if r >= 4 else ("negative" if r <= 2 else "mixed")
            cands.append({
                "platform": "appstore",
                "url": rss_url(aid, int(page)),
                "author": e.get("author"),
                "date": e.get("date"),
                "quote": f"{e['title'].strip()}. {text}" if e.get("title") else text,
                "sentiment": sent,
                "rating": r,
                "page": int(page),
                "source": "itunes-rss",
            })
    return cands


def play_candidates(gid, slug):
    path = os.path.join(ROOT, "data-site", "_tmp", "opfix", f"play_{gid}.html")
    if not os.path.exists(path):
        return []
    rows = parse_play(path)
    out = []
    for r in rows:
        t = r["text"]
        if len(t) < 40:
            continue
        rt = int(r["rating"])
        sent = "positive" if rt >= 4 else ("negative" if rt <= 2 else "mixed")
        out.append({
            "platform": "googleplay",
            "url": f"https://play.google.com/store/apps/details?id={gid}&hl=en_US&gl=US",
            "author": r["author"],
            "date": None,
            "quote": t,
            "sentiment": sent,
            "rating": rt,
            "source": "play-page",
            "ts": r.get("ts"),
        })
    return out


NEED = {
    # slug: (aid, {pos, neg}, play gid or None)
    "copilot-money": ("1447330651", {"pos": 1, "neg": 0}, None),
    "delta": ("1288676542", {"pos": 2, "neg": 2}, None),
    "rocket-money": ("1130616675", {"pos": 1, "neg": 1}, None),
    "pocketguard": ("949414211", {"pos": 1, "neg": 0}, None),
    "oracle-fusion-cloud-erp": ("1361813677", {"pos": 2, "neg": 1}, None),
    "hunter-vault": (None, {"pos": 0, "neg": 1}, "com.hunter.vault"),
    "onbalance": (None, {"pos": 0, "neg": 2}, "digital.smarthead.onbalance.production"),
}


def main():
    out = {}
    for slug, (aid, want, gid) in NEED.items():
        cands = []
        if aid:
            cands += from_rss(slug, aid, want)
        if gid:
            cands += play_candidates(gid, slug)
        # rank: for pos take r=5 first then 4; for neg r=1 then 2
        out[slug] = cands
        print(slug, "candidates:", len(cands), "| pos:", sum(1 for c in cands if c["sentiment"] == "positive"),
              "neg:", sum(1 for c in cands if c["sentiment"] == "negative"))
    json.dump(out, open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "candidates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
