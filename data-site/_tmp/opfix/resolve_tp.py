"""Resolve trustpilot dup groups via wayback CDX snapshots (curl-accessible, no WAF).
Each quote assigned to a snapshot url where the quote is verifiably present.
Leftovers written to leftovers.json for live-page (web_reader) fallback.
"""
import json, os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

PLAN = os.path.join(ROOT, "data-site", "_tmp", "opfix", "url_plan.json")
TP_CACHE = os.path.join(CACHE, "tpsnap")
os.makedirs(TP_CACHE, exist_ok=True)


def plan():
    return json.load(open(PLAN, encoding="utf-8"))


def plan_save(p):
    json.dump(p, open(PLAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def cdx_snapshots(original_url, from_y, to_y):
    import urllib.parse
    enc = urllib.parse.quote(original_url, safe="")
    url = (f"https://web.archive.org/cdx/search/cdx?url={enc}&output=json"
           f"&from={from_y}&to={to_y}&filter=statuscode:200&collapse=timestamp:6&limit=60")
    try:
        d = json.loads(http_get(url))
        return [(r[1], r[2]) for r in d[1:]]
    except Exception:
        return []


def snap_text(ts, original_url):
    key = re.sub(r"[^a-z0-9]", "", ts + original_url)[:80]
    path = os.path.join(TP_CACHE, key + ".txt")
    if os.path.exists(path):
        return open(path, encoding="utf-8", errors="replace").read()
    u = f"https://web.archive.org/web/{ts}id_/{original_url}"
    try:
        h = http_get(u, timeout=60)
    except Exception as e:
        return ""
    open(path, "w", encoding="utf-8", errors="replace").write(h)
    return h


def strip_archive(url):
    m = re.match(r"https?://web\.archive\.org/web/\d+[a-z_]*/(https?://.*)$", url)
    return m.group(1) if m else url


def used_guard(text, h):
    return text.replace(h, "#USED#", 1)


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
        # era: min year of quotes' dates
        years = []
        for i in pend:
            d = pkg["opinions"][i].get("date") or ""
            m = re.search(r"(20\d\d)", d)
            if m:
                years.append(int(m.group(1)))
        from_y = min(years) if years else 2020
        to_y = max(years) if years else 2026
        snaps = cdx_snapshots(orig, from_y, to_y)
        print(f"[{n+1}/{len(todo)}] {tag} {orig[:60]} snaps={len(snaps)} pend={pend}", flush=True)
        if not snaps:
            leftovers.setdefault(tag, []).extend([(i, url) for i in pend])
            continue
        texts = {}
        rem = list(pend)
        for ts, _ in snaps:
            if not rem:
                break
            t = h_trim_quotes(snap_text(ts, orig))
            if not t:
                continue
            still = []
            for i in rem:
                h = qhead(pkg["opinions"][i]["quote"], 60)
                if h and h in t:
                    u = f"https://web.archive.org/web/{ts}/{orig}"
                    put_plan(p, tag, i, u, f"tp-snap-{ts}")
                    t = used_guard(t, h)
                else:
                    still.append(i)
            rem = still
        if rem:
            leftovers.setdefault(tag, []).extend([(i, url) for i in rem])
    json.dump(leftovers, open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "tp_leftovers.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    total_left = sum(len(v) for v in leftovers.values())
    print("DONE leftovers:", total_left)


def put_plan(p, tag, i, u, how):
    p.setdefault(tag, {})[str(i)] = {"url": u, "how": how}
    plan_save(p)


if __name__ == "__main__":
    main()
