"""Resolve duplicate urls via specific permalinks. Handlers: reddit (arctic-shift)."""
import json, os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(ROOT, "data-site", "_tmp", "opfix", "url_plan.json")


def load_plan():
    if os.path.exists(OUT):
        return json.load(open(OUT, encoding="utf-8"))
    return {}


def save_plan(plan):
    json.dump(plan, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def resolve_reddit_group(slug, url, idxs, pkg):
    info = reddit_thread_id(url)
    tid = info["tid"]
    comments = arctic_comments(tid)
    post = arctic_post(tid)
    res = {}
    for i in idxs:
        q = pkg["opinions"][i]["quote"]
        c = match_comment(q, comments)
        if c:
            per = c.get("permalink") or ""
            cid = c.get("id")
            if per:
                new_url = "https://www.reddit.com" + per
                if not new_url.endswith("/"):
                    new_url += "/"
            else:
                new_url = f"https://www.reddit.com/r/{info['sub']}/comments/{tid}/-/{cid}/"
            res[i] = {"url": new_url, "how": "arctic-comment", "cid": cid,
                      "author": c.get("author"), "date": c.get("created_utc")}
            continue
        if post and match_post(q, post):
            per = post.get("permalink") or f"/r/{info['sub']}/comments/{tid}/"
            res[i] = {"url": "https://www.reddit.com" + per, "how": "arctic-post",
                      "author": post.get("author"), "date": post.get("created_utc")}
            continue
        res[i] = {"url": None, "how": "unmatched"}
    return res


def main():
    plan = load_plan()
    done_threads = set()
    for tag, d in plan.items():
        for i, r in d.items():
            if r.get("cid"):
                done_threads.add(str(r.get("cid")))
    log = []
    groups = []
    for slug in sorted(os.listdir(OPS_DIR)):
        if not slug.endswith(".json"):
            continue
        tag = slug[:-5]
        pkg = load_pkg(tag)
        for url, idxs in dup_groups(pkg).items():
            if "reddit.com" in url:
                groups.append((tag, url, idxs, pkg))
    for n, (tag, url, idxs, pkg) in enumerate(groups):
        res = resolve_reddit_group(tag, url, idxs, pkg)
        for i, r in res.items():
            plan.setdefault(tag, {})[str(i)] = r
        save_plan(plan)
        uns = [i for i, r in res.items() if not r["url"]]
        print(f"[{n+1}/{len(groups)}] {tag}: {url[:70]} ops={len(idxs)} unmatched={len(uns)}", flush=True)
    print("DONE")


if __name__ == "__main__":
    main()
