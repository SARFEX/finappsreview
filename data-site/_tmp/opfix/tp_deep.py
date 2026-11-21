"""Deep crawl for trustpilot leftover quotes (up to 80 pages/domain)."""
import json, os, re, sys, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from tp_node_crawl import fetch_page, extract_reviews

left = json.load(open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "tp_leftovers3.json"), encoding="utf-8"))
DOMAINS = {
    "brex": ("brex.com", ""), "clearscore": ("clearscore.com", ""), "coinledger": ("coinledger.io", "1"),
    "freetaxusa": ("www.freetaxusa.com", ""), "ledger-live-2": ("www.ledger.com", ""), "moomoo": ("moomoo.com", ""),
    "paypal": ("www.paypal.com", ""), "tangem-wallet": ("tangem.com", ""), "turbotax": ("turbotax.intuit.com", ""),
}
PLAN = os.path.join(ROOT, "data-site", "_tmp", "opfix", "url_plan.json")
MAXP = 80

p = json.load(open(PLAN, encoding="utf-8"))

def plan_save():
    json.dump(p, open(PLAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

assigned = {}
for tag, idxs in left.items():
    domain, stars = DOMAINS[tag]
    base = f"https://www.trustpilot.com/review/{domain}"
    pkg = load_pkg(tag)
    heads = {i: qhead(pkg["opinions"][i]["quote"], 70) for i in idxs}
    rem = set(idxs)
    pool = []
    for page in range(1, MAXP + 1):
        if not rem:
            break
        u = base + (f"?stars={stars}&page={page}" if stars else (f"?page={page}" if page > 1 else ""))
        try:
            revs = extract_reviews(fetch_page(u))
        except Exception as e:
            print(f"  {tag} fetch fail p{page}: {repr(e)[:50]}", flush=True)
            continue
        if not revs:
            print(f"  {tag}: page {page} empty -> stop at {page-1} pages", flush=True)
            break
        for r in revs:
            rid, txt = r.get("id"), norm((r.get("title") or "") + " . " + (r.get("text") or ""))
            pool.append(rid)
            for i in list(rem):
                if heads[i] and heads[i] in txt and rid not in assigned.values():
                    assigned[(tag, i)] = rid
                    rem.discard(i)
                    print(f"  [{tag}] quote {i} -> /reviews/{rid} (page {page})", flush=True)
                    txt = txt.replace(heads[i], "#USED#", 1)
        time.sleep(0.2)
    for (t, i), rid in assigned.items():
        if t == tag:
            p.setdefault(tag, {})[str(i)] = {"url": f"https://www.trustpilot.com/reviews/{rid}", "how": "tp-review-permalink"}
    plan_save()
    if rem:
        print(f"  STILL LEFT {tag}: {sorted(rem)} (pool {len(pool)})", flush=True)
json.dump({str(k): v for k, v in assigned.items()}, open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "tp_deep_assigned.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("DONE")
