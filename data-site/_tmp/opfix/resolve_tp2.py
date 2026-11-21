"""Trustpilot resolver v2: scan ALL wayback snapshots per domain, use ones whose HTML
contains reviews (has 'Date of experience'). Assign quotes to distinct snapshots."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from resolve_tp import strip_archive, snap_text, plan, plan_save


def cdx_all(original_url, from_y=2018, to_y=2027):
    import urllib.parse
    enc = urllib.parse.quote(original_url, safe="")
    url = (f"https://web.archive.org/cdx/search/cdx?url={enc}&output=json"
           f"&from={from_y}&to={to_y}&filter=statuscode:200&collapse=timestamp:6&limit=200")
    try:
        d = json.loads(http_get(url))
        return [(r[1], int(r[6])) for r in d[1:]]
    except Exception:
        return []


def main():
    p = plan()
    leftovers = {}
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
    for n, (tag, url, pend, pkg) in enumerate(todo):
        orig = strip_archive(url)
        if "?" in orig:
            orig_base = orig.split("?")[0]
        else:
            orig_base = orig
        snaps = cdx_all(orig_base)
        # prefer larger pages (more likely to contain rendered reviews)
        snaps.sort(key=lambda x: -x[1])
        snaps = snaps[:40]
        rem = list(pend)
        print(f"[{n+1}/{len(todo)}] {tag} {orig_base[:55]} snaps={len(snaps)} pend={len(pend)}", flush=True)
        for ts, ln in snaps:
            if not rem:
                break
            t = h_trim_quotes(snap_text(ts, orig_base))
            if not t or t.count("date of experience") < 1:
                continue
            still = []
            for i in rem:
                h = qhead(pkg["opinions"][i]["quote"], 60)
                if h and h in t:
                    u = f"https://web.archive.org/web/{ts}/{orig_base}"
                    p.setdefault(tag, {})[str(i)] = {"url": u, "how": f"tp-snap-{ts}"}
                    plan_save(p)
                    t = t.replace(h, "#USED#", 1)
                else:
                    still.append(i)
            rem = still
        if rem:
            leftovers.setdefault(tag, []).extend([(i, url) for i in rem])
            print(f"    leftover: {rem}", flush=True)
    json.dump(leftovers, open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "tp_leftovers2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("DONE leftovers:", sum(len(v) for v in leftovers.values()))


if __name__ == "__main__":
    main()
