"""Resolve remaining dup groups via curl-verifiable handlers:
itunes RSS pages, xero/appsumo pages, googleplay locale pages, forums (discourse/phpBB/xenforo/vb/btc),
apps.apple.com locale pages. Writes into url_plan.json (key "2").
"""
import json, os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

PLAN = os.path.join(ROOT, "data-site", "_tmp", "opfix", "url_plan.json")


def plan():
    return json.load(open(PLAN, encoding="utf-8"))


def plan_save(p):
    json.dump(p, open(PLAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def pending(tag, idxs):
    p = plan()
    return [i for i in idxs if not p.get(tag, {}).get(str(i), {}).get("url")]


def put(tag, i, new_url, how):
    p = plan()
    p.setdefault(tag, {})[str(i)] = {"url": new_url, "how": how}
    plan_save(p)


GP_LOCALES = ["en_US", "en_GB", "en_AU", "en_CA", "en_IN", "en_ZA", "en_SG", "en_NZ", "en_PH", "en_IE", "en_MY"]
AS_LOCALES = ["us", "gb", "au", "ca", "in", "sg", "nz", "za", "ie", "ph", "vn", "ru", "kz", "ae", "mx", "br", "jp", "ng"]
RSS_PAGES = 8


def h_trim_quotes(h):
    return norm(html.unescape(h))


# ---------------- itunes RSS ----------------

def rss_feed_pages(base_url, max_pages=RSS_PAGES):
    """base_url like https://itunes.apple.com/us/rss/customerreviews/id=X/sortby=mostrecent/json
    return {page_num: combined text} and page urls."""
    m = re.match(r"(https://itunes\.apple\.com/[a-z]{2}/rss/customerreviews/)(id=[^/]+)(/sortby=[^/]+/json)$", base_url)
    if not m:
        # try capital variant
        m = re.match(r"(https://itunes\.apple\.com/[a-z]{2}/rss/customerreviews/)(id=[^/]+)(/sortBy=[^/]+/json)$", base_url)
    if not m:
        return None
    pre, idpart, sort = m.groups()
    sort_l = sort.lower()
    out = {}
    for p in range(1, max_pages + 1):
        url = f"{pre}page={p}/{idpart}{sort_l}"
        try:
            d = json.loads(http_get(url))
            es = d["feed"].get("entry")
            es = es if isinstance(es, list) else ([es] if es else [])
            txt = " || ".join(norm((e.get("title", {}).get("label", "") or "") + " . " + (e.get("content", {}).get("label", "") or "")) for e in es)
            out[p] = txt
        except Exception:
            out[p] = ""
    return out


def handle_rss(tag, url, idxs, pkg):
    pages = rss_feed_pages(url)
    if not pages:
        return False
    remaining = []
    res = {}
    for i in idxs:
        h = qhead(pkg["opinions"][i]["quote"], 60)
        placed = False
        for p in sorted(pages):
            if h and h in pages[p]:
                res[i] = {"url": url.replace("/customerreviews/", f"/customerreviews/page={p}/"), "how": f"rss-page{p}"}
                pages[p] = pages[p].replace(h, "#USED#", 1)  # ensure distinct pages
                placed = True
                break
        if not placed:
            remaining.append(i)
    for i, r in res.items():
        put(tag, i, r["url"], r["how"])
    return not remaining


# ---------------- xero appstore / appsumo ----------------

def handle_xero(tag, url, idxs, pkg):
    base = url.split("?")[0]
    got = {}
    for p in range(1, 6):
        u = base + (f"?page={p}" if p > 1 else "")
        try:
            h = h_trim_quotes(http_get(u))
            got[p] = (u, h)
        except Exception:
            got[p] = (u, "")
    remaining = []
    for i in idxs:
        h = qhead(pkg["opinions"][i]["quote"], 60)
        placed = False
        for p, (u, text) in sorted(got.items()):
            if h and h in text:
                put(tag, i, u, f"xero-page{p}")
                got[p] = (u, text.replace(h, "#USED#", 1))
                placed = True
                break
        if not placed:
            remaining.append(i)
    return not remaining


def handle_appsumo(tag, url, idxs, pkg):
    base = url.split("?")[0]
    variants = [base, base + "?page=2", base + "?reviews-page=2", base + "?sort=recent"]
    got = {}
    for u in variants:
        try:
            got[u] = h_trim_quotes(http_get(u))
        except Exception:
            got[u] = ""
    remaining = []
    for i in idxs:
        h = qhead(pkg["opinions"][i]["quote"], 60)
        placed = False
        for u, text in got.items():
            if h and h in text:
                put(tag, i, u, "appsumo-variant")
                got[u] = text.replace(h, "#USED#", 1)
                placed = True
                break
        if not placed:
            remaining.append(i)
    return not remaining


# ---------------- google play ----------------

def handle_googleplay(tag, url, idxs, pkg):
    m = re.match(r"https://play\.google\.com/store/apps/details\?id=([^&]+)", url)
    if not m:
        return False
    gid = m.group(1)
    got = {}
    for loc in GP_LOCALES:
        u = f"https://play.google.com/store/apps/details?id={gid}&hl={loc}&gl=US"
        try:
            got[u] = h_trim_quotes(http_get(u))
        except Exception:
            got[u] = ""
    remaining = []
    used_urls = set()
    for i in idxs:
        h = qhead(pkg["opinions"][i]["quote"], 60)
        placed = False
        for u, text in got.items():
            if u in used_urls:
                continue
            if h and h in text:
                put(tag, i, u, "gp-locale")
                used_urls.add(u)
                got[u] = text.replace(h, "#USED#", 1)
                placed = True
                break
        if not placed:
            remaining.append(i)
    return not remaining


# ---------------- forums ----------------

def handle_discourse(tag, url, idxs, pkg):
    # url like https://talk.macpowerusers.com/t/slug/15698 or .../15698?page=2
    m = re.match(r"(https://[^/]+)/t/([^/]+)/(\d+)", url)
    if not m:
        return False
    host, slug, tid = m.groups()
    try:
        d = json.loads(http_get(f"{host}/t/{tid}.json"))
    except Exception:
        return False
    posts = d.get("post_stream", {}).get("posts", [])
    stream = d.get("post_stream", {}).get("stream") or []
    tslug = d.get("slug") or slug
    have = {post.get("id") for post in posts}
    # fetch remaining posts in batches of 20 via posts.json?post_ids[]=
    extra = [pid for pid in stream if pid not in have]
    for k in range(0, min(len(extra), 200), 20):
        chunk = extra[k:k + 20]
        q = "&".join(f"post_ids%5B%5D={pid}" for pid in chunk)
        try:
            dd = json.loads(http_get(f"{host}/t/{tid}/posts.json?{q}"))
            posts = posts + (dd.get("post_stream", {}).get("posts") or [])
        except Exception:
            break
    remaining = []
    for i in idxs:
        h = qhead(pkg["opinions"][i]["quote"], 60)
        placed = False
        for post in posts:
            cooked = norm(re.sub(r"<[^>]+>", " ", html.unescape(post.get("cooked") or "")))
            if h and h in cooked:
                pn = post.get("post_number")
                put(tag, i, f"{host}/t/{tslug}/{tid}/{pn}", "discourse-post")
                placed = True
                break
        if not placed:
            remaining.append(i)
    return not remaining


def handle_phpb(u_tag, url, idxs, pkg):
    # bogleheads: viewtopic.php?t=X (may have &start=)
    host = "https://www.bogleheads.org"
    m = re.search(r"viewtopic\.php\?t=(\d+)", url)
    if not m:
        return False
    tid = m.group(1)
    remaining = list(idxs)
    start = 0
    seen_urls = {}
    for round_ in range(12):
        if not remaining:
            break
        u = f"{host}/forum/viewtopic.php?t={tid}&start={start}" if start else f"{host}/forum/viewtopic.php?t={tid}"
        try:
            h = http_get(u)
        except Exception:
            break
        hh = h_trim_quotes(h)
        still = []
        for i in remaining:
            h60 = qhead(pkg["opinions"][i]["quote"], 60)
            if h60 and h60 in hh:
                # find post id
                # search position of quote, then look backwards for id="pNNNN"
                pos = hh.find(h60)
                ids = re.findall(r'id="p(\d+)"', h[:pos])
                if ids:
                    pid = ids[-1]
                    put(u_tag, i, f"{host}/forum/viewtopic.php?t={tid}&p={pid}#p{pid}", "phpbb-post")
                else:
                    still.append(i)
            else:
                still.append(i)
        remaining = still
        start += 10
        if start > 200:
            break
    return not remaining


def handle_xenforo(tag, url, idxs, pkg):
    # xdaforums thread
    m = re.match(r"(https://xdaforums\.com/t/[^/]+\.(\d+))/?", url)
    if not m:
        return False
    base, tid = m.groups()
    remaining = list(idxs)
    page = 1
    for round_ in range(6):
        if not remaining:
            break
        u = base if page == 1 else f"{base}/page-{page}"
        try:
            h = http_get(u)
        except Exception:
            break
        hh = h_trim_quotes(h)
        still = []
        for i in remaining:
            h60 = qhead(pkg["opinions"][i]["quote"], 60)
            if h60 and h60 in hh:
                pos = hh.find(h60)
                # find data-content="post-<id>" before pos
                ids = re.findall(r'data-content="post-(\d+)"', h[:pos])
                if ids:
                    pid = ids[-1]
                    put(tag, i, f"https://xdaforums.com/posts/{pid}/", "xenforo-post")
                else:
                    still.append(i)
            else:
                still.append(i)
        remaining = still
        page += 1
    return not remaining


def handle_bitcointalk(tag, url, idxs, pkg):
    m = re.search(r"topic=(\d+)\.", url)
    if not m:
        return False
    tid = m.group(1)
    remaining = list(idxs)
    used_ids = set()
    for page in range(0, 6):
        if not remaining:
            break
        u = f"https://bitcointalk.org/index.php?topic={tid}.{page * 20}"
        try:
            h = http_get(u)
        except Exception:
            break
        # anchors of post permalinks; segment between consecutive anchors = post body
        anchors = [(mm.start(), mm.group(1)) for mm in re.finditer(r"topic=\d+\.msg(\d+)#msg\1", h)]
        still = []
        for i in remaining:
            h60 = qhead(pkg["opinions"][i]["quote"], 60)
            assigned = False
            if h60:
                for k in range(len(anchors)):
                    a_start = anchors[k][0]
                    a_end = anchors[k + 1][0] if k + 1 < len(anchors) else min(len(h), a_start + 20000)
                    seg = h_trim_quotes(h[a_start:a_end])
                    if h60 in seg:
                        mid = anchors[k][1]
                        if mid in used_ids:
                            continue
                        used_ids.add(mid)
                        put(tag, i, f"https://bitcointalk.org/index.php?topic={tid}.msg{mid}#msg{mid}", "bitcointalk-post")
                        assigned = True
                        break
            if not assigned:
                still.append(i)
        remaining = still
    return not remaining


def handle_hn(tag, url, idxs, pkg):
    m = re.search(r"item\?id=(\d+)", url)
    if not m:
        return False
    iid = m.group(1)
    try:
        d = json.loads(http_get(f"https://hn.algolia.com/api/v1/items/{iid}"))
    except Exception:
        return False
    flat = []

    def walk(n):
        for c in n.get("children", []):
            flat.append(c)
            walk(c)
    walk(d)
    remaining = []
    for i in idxs:
        h = qhead(pkg["opinions"][i]["quote"], 60)
        placed = False
        for c in flat:
            txt = norm(re.sub(r"<[^>]+>", " ", html.unescape(c.get("text") or "")))
            if h and h in txt:
                put(tag, i, f"https://news.ycombinator.com/item?id={c['id']}", "hn-comment")
                placed = True
                break
        if not placed:
            remaining.append(i)
    return not remaining


# ---------------- apps.apple.com ----------------

def handle_appstore(tag, url, idxs, pkg):
    m = re.match(r"https://apps\.apple\.com/([a-z]{2})/app/([^/]+/)?(id\d+)", url)
    if not m:
        return False
    base_loc, slug, appid = m.groups()
    name_slug = slug or ""
    got = {}
    for loc in AS_LOCALES:
        u = f"https://apps.apple.com/{loc}/app/{name_slug}{appid}"
        try:
            got[u] = h_trim_quotes(http_get(u))
        except Exception:
            got[u] = ""
    remaining = []
    used_urls = set()
    for i in idxs:
        h = qhead(pkg["opinions"][i]["quote"], 60)
        placed = False
        for u, text in got.items():
            if u in used_urls:
                continue
            if h and h in text:
                put(tag, i, u, "as-locale")
                used_urls.add(u)
                got[u] = text.replace(h, "#USED#", 1)
                placed = True
                break
        if not placed:
            remaining.append(i)
    return not remaining


HANDLERS = [
    ("itunes.apple.com", handle_rss),
    ("apps.xero.com", handle_xero),
    ("appsumo.com", handle_appsumo),
    ("play.google.com", handle_googleplay),
    ("talk.macpowerusers.com", handle_discourse),
    ("forum.manager.io", handle_discourse),
    ("bogleheads.org", handle_phpb),
    ("xdaforums.com", handle_xenforo),
    ("bitcointalk.org", handle_bitcointalk),
    ("news.ycombinator.com", handle_hn),
    ("apps.apple.com", handle_appstore),
]


def main():
    todo = []
    for slug in sorted(os.listdir(OPS_DIR)):
        if not slug.endswith(".json"):
            continue
        tag = slug[:-5]
        pkg = load_pkg(tag)
        for url, idxs in dup_groups(pkg).items():
            pend = pending(tag, idxs)
            if not pend:
                continue
            for host, fn in HANDLERS:
                if host in url:
                    todo.append((fn, tag, url, pend, pkg))
                    break
    for n, (fn, tag, url, idxs, pkg) in enumerate(todo):
        try:
            ok = fn(tag, url, idxs, pkg)
        except Exception as e:
            print(f"[{n+1}/{len(todo)}] {tag} {url[:60]} ERROR {repr(e)[:80]}", flush=True)
            continue
        print(f"[{n+1}/{len(todo)}] {tag} {url[:60]} -> {'OK' if ok else 'PENDING'}", flush=True)
    print("DONE")


if __name__ == "__main__":
    main()
