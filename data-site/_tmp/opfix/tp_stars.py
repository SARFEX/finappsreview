"""Crawl trustpilot star-filtered views for leftover quotes; exact head match."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from tp_node_crawl import fetch_page, extract_reviews

left = json.load(open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "tp_leftovers3.json"), encoding="utf-8"))
DOMAINS = {
    "brex": "brex.com", "clearscore": "clearscore.com", "coinledger": "coinledger.io",
    "freetaxusa": "www.freetaxusa.com", "ledger-live-2": "www.ledger.com", "moomoo": "moomoo.com",
    "paypal": "www.paypal.com", "tangem-wallet": "tangem.com", "turbotax": "turbotax.intuit.com",
}
PLAN = os.path.join(ROOT, "data-site", "_tmp", "opfix", "url_plan.json")
p = json.load(open(PLAN, encoding="utf-8"))

NEG = {"brex": [3], "clearscore": [14, 15, 17], "coinledger": [10], "freetaxusa": [],
       "ledger-live-2": [15, 16], "moomoo": [10], "paypal": [2, 3], "tangem-wallet": [9, 10], "turbotax": [6, 7]}
POS = {"brex": [], "clearscore": [16], "coinledger": [], "freetaxusa": [0],
       "ledger-live-2": [13, 14], "moomoo": [8], "paypal": [], "tangem-wallet": [], "turbotax": []}

assigned = {}
for tag, idxs in left.items():
    domain = DOMAINS[tag]
    base = f"https://www.trustpilot.com/review/{domain}"
    pkg = load_pkg(tag)
    rem = set(idxs)
    stars_for = {i: ([1, 2, 3] if i in NEG[tag] else [4, 5]) for i in idxs}
    filters = sorted({s for i in idxs for s in stars_for[i]})
    for star in filters:
        if not rem:
            break
        for page in range(1, 11):
            if not rem:
                break
            u = f"{base}?stars={star}&page={page}"
            try:
                revs = extract_reviews(fetch_page(u))
            except Exception as e:
                print(f"  {tag} s{star} p{page} fail: {repr(e)[:50]}", flush=True)
                continue
            if not revs:
                break
            for r in revs:
                rid, txt = r.get("id"), norm((r.get("title") or "") + " . " + (r.get("text") or ""))
                for i in list(rem):
                    h = qhead(pkg["opinions"][i]["quote"], 70)
                    if star in stars_for[i] and h in txt:
                        assigned[(tag, i)] = rid
                        rem.discard(i)
                        print(f"  [{tag}] quote {i} -> /reviews/{rid} (stars={star} p{page})", flush=True)
                        break
            time.sleep(0.15)
    for (t, i), rid in assigned.items():
        if t == tag:
            p.setdefault(tag, {})[str(i)] = {"url": f"https://www.trustpilot.com/reviews/{rid}", "how": "tp-review-permalink"}
    json.dump(p, open(PLAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if rem:
        print(f"  STILL LEFT {tag}: {sorted(rem)}", flush=True)
print("DONE", json.dumps({str(k): v for k, v in assigned.items()}, ensure_ascii=False))
