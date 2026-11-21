"""Wayback snapshot resolver for remaining dup groups (googleplay, apps.apple.com,
itunes RSS, empower archive). Matches quote heads against archived page copies."""
import json, os, re, sys, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from tp_node_crawl import extract_reviews
from resolve_as_rss import lcs_ratio

PLAN = os.path.join(ROOT, "data-site", "_tmp", "opfix", "url_plan.json")
WB_CACHE = os.path.join(CACHE, "wb")
os.makedirs(WB_CACHE, exist_ok=True)


def plan():
    return json.load(open(PLAN, encoding="utf-8"))


def plan_save(p):
    json.dump(p, open(PLAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def strip_archive(url):
    m = re.match(r"https?://web\.archive\.org/web/\d+[a-z_]*/(https?://.*)$", url)
    return m.group(1) if m else url


def cdx(original, from_y, to_y, limit=60):
    enc = urllib.parse.quote(original, safe="")
    url = (f"https://web.archive.org/cdx/search/cdx?url={enc}&output=json"
           f"&from={from_y}&to={to_y}&filter=statuscode:200&collapse=timestamp:6&limit={limit}")
    try:
        d = json.loads(http_get(url))
        return [(r[1], int(r[6])) for r in d[1:]]
    except Exception:
        return []


def snap_text(ts, original):
    key = re.sub(r"[^a-z0-9]", "", ts + original)[:80]
    path = os.path.join(WB_CACHE, key + ".txt")
    if os.path.exists(path):
        return open(path, encoding="utf-8", errors="replace").read()
    u = f"https://web.archive.org/web/{ts}id_/{original}"
    try:
        h = http_get(u, timeout=60)
    except Exception:
        return ""
    open(path, "w", encoding="utf-8", errors="replace").write(h)
    return h


def page_texts(original, years, need):
    """Yield (ts, review-ish normalized text) for snapshots of original."""
    from_y = min(years)
    to_y = max(years)
    snaps = cdx(original, from_y, to_y)
    snaps.sort(key=lambda x: -x[1])  # largest pages first (more likely full content)
    for ts, ln in snaps:
        if not need:
            return
        t = snap_text(ts, original)
        if not t or len(t) < 10000:
            continue
        yield ts, t


def main():
    p = plan()
    todo = []
    for slug in sorted(os.listdir(OPS_DIR)):
        if not slug.endswith(".json"):
            continue
        tag = slug[:-5]
        pkg = load_pkg(tag)
        for url, idxs in dup_groups(pkg).items():
            pend = [i for i in idxs if not p.get(tag, {}).get(str(i), {}).get("url")]
            if pend and ("play.google.com" in url or "apps.apple.com" in url):
                todo.append((tag, url, pend, pkg))
    print("GROUPS:", len(todo), flush=True)
    leftovers = {}
    for n, (tag, url, pend, pkg) in enumerate(todo):
        orig = strip_archive(url)
        if "play.google.com" in orig:
            m = re.match(r"(https://play\.google\.com/store/apps/details\?id=[^&]+)", orig)
            if not m:
                continue
            orig_base = m.group(1) + "&hl=en_US&gl=US"
        else:
            m = re.match(r"(https://apps\.apple\.com/[a-z]{2}/app/[^?]*?id\d+)", orig)
            if not m:
                continue
            orig_base = m.group(1)
        years = []
        for i in pend:
            mm = re.search(r"(20\d\d)", pkg["opinions"][i].get("date") or "")
            if mm:
                years.append(int(mm.group(1)))
        if not years:
            years = [2020]
        heads = {i: qhead(pkg["opinions"][i]["quote"], 60) for i in pend}
        rem = list(pend)
        print(f"[{n+1}/{len(todo)}] {tag} {orig_base[:70]} pend={rem} years={min(years)}-{max(years)}", flush=True)
        for ts, raw in page_texts(orig_base, years, rem):
            hh = h_trim_quotes(raw)
            if "play.google.com" in orig_base:
                revs = extract_reviews(raw)
                texts = [norm((r.get("title") or "") + " . " + (r.get("text") or "")) for r in revs]
            else:
                texts = [hh]
            still = []
            for i in rem:
                h = heads[i]
                placed = False
                for t in texts:
                    if h and (h in t or lcs_ratio(h, t) >= 0.72):
                        u = f"https://web.archive.org/web/{ts}/{orig_base}"
                        p.setdefault(tag, {})[str(i)] = {"url": u, "how": f"wb-snap-{ts}"}
                        plan_save(p)
                        rem.remove(i)
                        placed = True
                        print(f"    quote {i} -> wb {ts}", flush=True)
                        break
                if not placed:
                    still.append(i)
            rem = still
            if not rem:
                break
        if rem:
            leftovers.setdefault(tag, []).extend(rem)
            print(f"    still pending: {rem}", flush=True)
    json.dump(leftovers, open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "wb_leftovers.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("DONE leftovers:", sum(len(v) for v in leftovers.values()))


if __name__ == "__main__":
    main()
