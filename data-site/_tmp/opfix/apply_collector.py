"""Apply collector additions to staged packages: pick RSS reviews, verify page presence,
add opinions. Also fix the invoicely short quote via arctic."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

STAGE = os.path.join(ROOT, "data-site", "_tmp", "opfix", "staged")
RSS = json.load(open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "rss_reviews.json"), encoding="utf-8"))


def rss_page_text(aid, page):
    u = f"https://itunes.apple.com/us/rss/customerreviews/page={page}/id={aid}/sortby=mostrecent/json"
    d = json.loads(http_get(u))
    es = d["feed"].get("entry")
    es = es if isinstance(es, list) else ([es] if es else [])
    out = {}
    for e in es:
        try:
            t = norm((e["title"]["label"] or "") + " . " + (e["content"]["label"] or ""))
            out[t] = {"title": e["title"]["label"], "content": e["content"]["label"],
                      "author": e["author"]["name"]["label"], "rating": e["im:rating"]["label"],
                      "date": e["updated"]["label"][:10]}
        except Exception:
            continue
    return out


def rss_url(aid, page):
    return f"https://itunes.apple.com/us/rss/customerreviews/page={page}/id={aid}/sortby=mostrecent/json"


PICKS = {
    # slug: aid -> list of (page, rating) desired; we pick concrete reviews after verification
    "copilot-money": ("1447330651", [("pos", 1)]),
    "delta": ("1288676542", [("pos", 1), ("pos", 2), ("neg", 1), ("neg", 1), ("neg", 2)]),
    "rocket-money": ("1130616675", [("pos", 1), ("neg", 1)]),
    "pocketguard": ("949414211", [("pos", 1)]),
    "oracle-fusion-cloud-erp": ("1361813677", [("pos", 1), ("pos", 2), ("neg", 1)]),
    "paypal": ("283646709", [("mix", 1)]),
}


def pick_and_verify():
    additions = {}
    for slug, (aid, wants) in PICKS.items():
        pages = {}
        for pg in (1, 2):
            try:
                pages[pg] = rss_page_text(aid, pg)
            except Exception as e:
                sys.stderr.write(f"rss {aid} p{pg}: {repr(e)[:60]}\n")
                pages[pg] = {}
        used_keys = set()
        got = []
        for kind, pg in wants:
            pool = pages.get(pg, {})
            cand = [(t, e) for t, e in pool.items()
                    if len(e["content"]) >= 60 and t not in used_keys
                    and ((kind == "pos" and e["rating"] in ("4", "5"))
                         or (kind == "neg" and e["rating"] in ("1", "2"))
                         or (kind == "mix" and e["rating"] == "3"))]
            if not cand and pg == 1:
                cand = [(t, e) for t, e in pages.get(2, {}).items()
                        if len(e["content"]) >= 60 and t not in used_keys
                        and ((kind == "pos" and e["rating"] in ("4", "5"))
                             or (kind == "neg" and e["rating"] in ("1", "2"))
                             or (kind == "mix" and e["rating"] == "3"))]
                if cand:
                    pg = 2
            if not cand:
                sys.stderr.write(f"{slug}: no candidate for {kind} p{pg}\n")
                continue
            # prefer reviews with some length and substance
            cand.sort(key=lambda kv: -min(len(kv[1]["content"]), 400))
            t, e = cand[0]
            used_keys.add(t)
            quote = f"{e['title'].strip()}. {e['content'].strip()}" if e["title"] else e["content"].strip()
            r = int(e["rating"])
            sent = "positive" if r >= 4 else ("negative" if r <= 2 else "mixed")
            got.append({
                "platform": "appstore",
                "url": rss_url(aid, pg),
                "author": e["author"],
                "date": e["date"],
                "quote": quote,
                "sentiment": sent,
                "topic": "",
            })
        additions[slug] = got
        print(slug, "+", len(got), [(g["sentiment"], g["url"][-40:]) for g in got])
    return additions


def fix_invoicely_short():
    pkg = json.load(open(os.path.join(STAGE, "invoicely.json"), encoding="utf-8"))
    for o in pkg["opinions"]:
        u = o.get("url") or ""
        if "1hg4bhv" in u and len((o.get("quote") or "").strip()) < 40:
            cs = arctic_comments("1hg4bhv")
            h = qhead(o["quote"], 20)
            match = None
            for c in cs:
                if h and h in norm(c.get("body") or ""):
                    match = c
                    break
            if match:
                body = re.sub(r"\s+", " ", (match.get("body") or "")).strip()
                o["quote"] = body[:400]
                cid = match.get("id")
                o["url"] = f"https://www.reddit.com/r/Carpentry/comments/1hg4bhv/whats_your_goto_invoicing_tool_for_carpentry/{cid}/"
                print("invoicely quote fixed:", cid, len(body))
            else:
                print("invoicely: comment not found in arctic")
            json.dump(pkg, open(os.path.join(STAGE, "invoicely.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            return


def main():
    fix_invoicely_short()
    additions = pick_and_verify()
    for slug, ops in additions.items():
        path = os.path.join(STAGE, slug + ".json")
        pkg = json.load(open(path, encoding="utf-8"))
        pkg["opinions"] = (pkg["opinions"] or []) + ops
        json.dump(pkg, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f"{slug}: now {len(pkg['opinions'])} ops")
    # hunter-vault: add the mixed play-store review (HAROLD) as mixed
    hv_path = os.path.join(STAGE, "hunter-vault.json")
    pkg = json.load(open(hv_path, encoding="utf-8"))
    hv = json.load(open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "candidates.json"), encoding="utf-8"))["hunter-vault"]
    harold = [c for c in hv if c.get("author") == "Harold Centeno"]
    if harold:
        c = harold[0]
        pkg["opinions"].append({
            "platform": "googleplay",
            "url": "https://play.google.com/store/apps/details?id=com.hunter.vault&hl=en_US&gl=US",
            "author": "Harold Centeno",
            "date": "",
            "quote": c["quote"],
            "sentiment": "mixed",
            "topic": "",
        })
        json.dump(pkg, open(hv_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print("hunter-vault: +1 mixed (Harold)")


if __name__ == "__main__":
    main()
