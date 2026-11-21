"""Trustpilot resolver v3: crawl live pages via browser cookies, match quote heads to
reviews, assign per-review permalinks https://www.trustpilot.com/reviews/<uuid>."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from tp_node_crawl import fetch_page, extract_reviews

PLAN = os.path.join(ROOT, "data-site", "_tmp", "opfix", "url_plan.json")


def plan():
    return json.load(open(PLAN, encoding="utf-8"))


def plan_save(p):
    json.dump(p, open(PLAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def main(max_pages=60):
    p = plan()
    todo = []
    for slug in sorted(os.listdir(OPS_DIR)):
        if not slug.endswith(".json"):
            continue
        tag = slug[:-5]
        pkg = load_pkg(tag)
        for url, idxs in dup_groups(pkg).items():
            pend = [i for i in idxs if not p.get(tag, {}).get(str(i), {}).get("url")]
            if pend and "trustpilot.com" in url:
                todo.append((tag, url, pend, pkg))
    leftovers = {}
    for n, (tag, url, pend, pkg) in enumerate(todo):
        m = re.search(r"trustpilot\.com/review/([^/?]+)", url)
        domain = m.group(1)
        base = f"https://www.trustpilot.com/review/{domain}"
        stars_param = ""
        if "?stars=" in url:
            stars_param = "?stars=" + url.split("?stars=")[1].split("&")[0]
        heads = {}
        for i in pend:
            heads[i] = qhead(pkg["opinions"][i]["quote"], 70)
        rem = set(pend)
        assigned = {}
        for page in range(1, max_pages + 1):
            if not rem:
                break
            u = base + (f"{stars_param}&page={page}" if stars_param else (f"?page={page}" if page > 1 else ""))
            try:
                html = fetch_page(u)
            except Exception as e:
                print(f"  fetch fail {u[:70]}: {repr(e)[:60]}", flush=True)
                continue
            revs = extract_reviews(html)
            if not revs:
                print(f"  no reviews at page {page} -> stop", flush=True)
                break
            for r in revs:
                txt = norm((r.get("title") or "") + " . " + (r.get("text") or ""))
                for i in list(rem):
                    if heads[i] and heads[i] in txt:
                        rid = r.get("id")
                        if rid and rid not in assigned.values():
                            assigned[i] = rid
                            rem.discard(i)
                            txt = txt.replace(heads[i], "#USED#", 1)
                            print(f"  [{tag}] quote {i} -> /reviews/{rid}", flush=True)
        for i, rid in assigned.items():
            p.setdefault(tag, {})[str(i)] = {"url": f"https://www.trustpilot.com/reviews/{rid}", "how": "tp-review-permalink"}
            plan_save(p)
        if rem:
            leftovers.setdefault(tag, []).extend(sorted(rem))
            print(f"  LEFTOVER {tag}: {sorted(rem)}", flush=True)
    json.dump(leftovers, open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "tp_leftovers3.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("DONE leftovers:", sum(len(v) for v in leftovers.values()))


if __name__ == "__main__":
    main()
