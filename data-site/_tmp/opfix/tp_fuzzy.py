"""Fuzzy-diagnose trustpilot leftovers: find best matching review per leftover quote."""
import json, os, re, sys, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from tp_node_crawl import fetch_page, extract_reviews

left = json.load(open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "tp_leftovers3.json"), encoding="utf-8"))
DOMAINS = {
    "brex": "brex.com", "clearscore": "clearscore.com", "coinledger": "coinledger.io?stars=1",
    "freetaxusa": "www.freetaxusa.com", "ledger-live-2": "www.ledger.com", "moomoo": "moomoo.com",
    "paypal": "www.paypal.com", "tangem-wallet": "tangem.com", "turbotax": "turbotax.intuit.com",
}
MAXP = 40
results = {}
for tag, idxs in left.items():
    domain = DOMAINS[tag]
    base = f"https://www.trustpilot.com/review/{domain}"
    stars_param = ""
    if "?stars=" in domain:
        base = base.split("?")[0]
        stars_param = "?stars=" + domain.split("?stars=")[1]
    pkg = load_pkg(tag)
    pool = []  # (review id, normtext)
    for page in range(1, MAXP + 1):
        u = base + (f"{stars_param}&page={page}" if stars_param else (f"?page={page}" if page > 1 else ""))
        try:
            revs = extract_reviews(fetch_page(u))
        except Exception:
            revs = []
        if not revs:
            break
        for r in revs:
            pool.append((r.get("id"), norm((r.get("title") or "") + " . " + (r.get("text") or ""))))
    print(f"{tag}: pool={len(pool)}", flush=True)
    for i in idxs:
        q = pkg["opinions"][i]["quote"]
        h = qhead(q, 70)
        best, br = None, 0.0
        for rid, txt in pool:
            r = difflib.SequenceMatcher(None, h, txt[:len(h) + 40]).ratio()
            # also check substring containment in reverse direction
            r2 = difflib.SequenceMatcher(None, h[:45], txt).find_longest_match(0, len(h[:45]), 0, len(txt)).size / max(1, 45)
            score = max(r, r2)
            if score > br:
                br, best = score, rid
        print(f"  [{i}] head={h[:50]!r} best={best} score={br:.2f}", flush=True)
        results.setdefault(tag, {})[i] = {"best": best, "score": round(br, 2)}
json.dump(results, open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "tp_fuzzy.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("DONE")
