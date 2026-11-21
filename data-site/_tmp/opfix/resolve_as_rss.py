"""Resolve appstore dup groups via itunes RSS (json+xml) per store, pages 1..10,
assigning per-reviewer author URIs (Apple's canonical reviewer page) or RSS page urls."""
import json, os, re, sys, time
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

PLAN = os.path.join(ROOT, "data-site", "_tmp", "opfix", "url_plan.json")
NS = {"a": "http://www.w3.org/2005/Atom", "im": "http://itunes.apple.com/rss"}


def plan():
    return json.load(open(PLAN, encoding="utf-8"))


def plan_save(p):
    json.dump(p, open(PLAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def fetch_store_entries(cc, appid, max_pages=10):
    """Return list of entries: {title, content, rating, updated, author, uri, page}."""
    out = []
    for page in range(1, max_pages + 1):
        got = False
        for attempt in range(3):
            try:
                h = http_get(f"https://itunes.apple.com/{cc}/rss/customerreviews/page={page}/id={appid}/sortby=mostrecent/xml")
                root = ET.fromstring(h)
                entries = root.findall("a:entry", NS)
                if not entries and attempt < 2:
                    # apple serves an empty feed when throttling; retry after a pause
                    time.sleep(6)
                    continue
                for e in entries:
                    title = (e.findtext("a:title", namespaces=NS) or "").strip()
                    content = (e.findtext("a:content", namespaces=NS) or "").strip()
                    rating = (e.findtext("im:rating", namespaces=NS) or "").strip()
                    updated = (e.findtext("a:updated", namespaces=NS) or "").strip()
                    au = e.find("a:author", NS)
                    aname = au.findtext("a:name", namespaces=NS) if au is not None else None
                    auri = au.findtext("a:uri", namespaces=NS) if au is not None else None
                    out.append({"title": title, "content": content, "rating": rating, "updated": updated,
                                "author": aname, "uri": auri, "page": page})
                    got = True
                break
            except Exception as ex:
                sys.stderr.write(f"rss xml fail {cc}/{appid} p{page}: {repr(ex)[:80]}\n")
                time.sleep(4)
        time.sleep(1.0)
        if not got:
            break
    return out


def lcs_ratio(a, b):
    m = 0
    dp = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        prev = 0
        for j in range(1, len(b) + 1):
            tmp = dp[j]
            dp[j] = prev + 1 if a[i - 1] == b[j - 1] else 0
            prev = tmp
            if dp[j] > m:
                m = dp[j]
    return m / max(1, len(a))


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
            if pend and "apps.apple.com" in url:
                todo.append((tag, url, pend, pkg))
    print("TODO GROUPS:", len(todo), flush=True)
    for n, (tag, url, pend, pkg) in enumerate(todo):
        m = re.match(r"https://apps\.apple\.com/([a-z]{2})/app/(?:[^/]+/)?(id\d+)", url)
        if not m:
            continue
        cc, appid = m.group(1), m.group(2)[2:]
        entries = fetch_store_entries(cc, appid)
        print(f"[{n+1}/{len(todo)}] {tag} {cc}/{appid} entries={len(entries)} pend={pend}", flush=True)
        if not entries:
            continue
        heads = {i: qhead(pkg["opinions"][i]["quote"], 60) for i in pend}
        used_uris = set()
        rem = list(pend)
        for e in entries:
            t = h_trim_quotes((e["title"] or "") + " . " + (e["content"] or ""))
            for i in list(rem):
                h = heads[i]
                if not h:
                    continue
                ok = h in t or lcs_ratio(h, t) >= 0.72
                if ok:
                    uri = e.get("uri")
                    if uri:
                        u = uri if uri.endswith("/") else uri + "/"
                        if u in used_uris:
                            continue
                        used_uris.add(u)
                    else:
                        u = f"https://itunes.apple.com/{cc}/rss/customerreviews/page={e['page']}/id={appid}/sortby=mostrecent/xml"
                    p.setdefault(tag, {})[str(i)] = {"url": u, "how": f"as-rss-uri cc={cc} page={e['page']}"}
                    plan_save(p)
                    rem.remove(i)
                    t = t.replace(h, "#USED#", 1)
                    print(f"    quote {i} -> {u[:90]} ({'uri' if e.get('uri') else 'rss-page'})", flush=True)
                    break
        if rem:
            print(f"    still pending: {rem}", flush=True)
    print("DONE")


if __name__ == "__main__":
    main()
