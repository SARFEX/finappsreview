"""Shared helpers for opinions fix pipeline."""
import json, os, re, sys, time, hashlib, urllib.request

ROOT = r"D:/Projects/finance-apps-directory"
OPS_DIR = os.path.join(ROOT, "data-site", "opinions")
CACHE = os.path.join(ROOT, "data-site", "_tmp", "opfix", "cache")
os.makedirs(CACHE, exist_ok=True)

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"


def norm(s: str) -> str:
    s = (s or "").replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("&amp;", "&").replace("&#x27;", "'").replace("&#39;", "'").replace("&quot;", '"')
    s = re.sub(r"\s+", " ", s)
    return s.lower().strip()


def qhead(quote: str, n: int = 45) -> str:
    return norm(quote)[:n].rstrip(" .,!?-'\"")


def h_trim_quotes(h: str) -> str:
    import html as _html
    return norm(_html.unescape(h))


def http_get(url: str, binary=False, retries=2, timeout=30):
    """GET with disk cache."""
    key = hashlib.md5(url.encode()).hexdigest()[:16]
    ext = ".bin" if binary else ".txt"
    path = os.path.join(CACHE, key + ext)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        data = open(path, "rb").read()
        return data if binary else data.decode("utf-8", errors="replace")
    last_err = None
    for i in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
            open(path, "wb").write(data)
            return data if binary else data.decode("utf-8", errors="replace")
        except Exception as e:
            last_err = e
            time.sleep(1.5 * (i + 1))
    raise last_err


def load_pkg(slug):
    return json.load(open(os.path.join(OPS_DIR, slug + ".json"), encoding="utf-8"))


def save_pkg(slug, pkg, out_dir=None):
    d = out_dir or OPS_DIR
    with open(os.path.join(d, slug + ".json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(pkg, f, ensure_ascii=False, indent=2)
        f.write("\n")


def dup_groups(pkg):
    by = {}
    for i, o in enumerate(pkg["opinions"]):
        by.setdefault(o.get("url"), []).append(i)
    return {u: idxs for u, idxs in by.items() if len(idxs) > 1}


REDDIT_RE = re.compile(r"reddit\.com/r/([^/]+)/comments/([a-z0-9]+)(?:/([^/]+))?")


def reddit_thread_id(url):
    m = REDDIT_RE.search(url or "")
    if not m:
        return None
    return {"sub": m.group(1), "tid": m.group(2), "slug": m.group(3) or ""}


def arctic_comments(tid):
    out = []
    seen_ids = set()
    after = None
    for _ in range(6):
        url = f"https://arctic-shift.photon-reddit.com/api/comments/search?link_id={tid}&limit=100&sort=asc" + (f"&after={after}" if after else "")
        try:
            d = json.loads(http_get(url))
        except Exception as e:
            sys.stderr.write(f"arctic error {tid}: {e}\n")
            return out
        rows = d.get("data") or []
        if not rows:
            break
        new = [r for r in rows if r.get("id") not in seen_ids]
        if not new:
            break
        for r in new:
            seen_ids.add(r.get("id"))
        out.extend(new)
        if len(rows) < 100:
            break
        after = rows[-1].get("created_utc")
    return out


def arctic_post(tid):
    url = f"https://arctic-shift.photon-reddit.com/api/posts/ids?ids={tid}"
    try:
        d = json.loads(http_get(url))
        rows = d.get("data") or []
        return rows[0] if rows else None
    except Exception as e:
        sys.stderr.write(f"arctic post error {tid}: {e}\n")
        return None


def match_comment(quote, comments):
    """Return comment whose body contains the quote head."""
    h = qhead(quote, 60)
    if not h:
        return None
    for c in comments:
        body = norm(c.get("body") or "")
        if h and h in body:
            return c
    # fuzzy: startswith of first 30 chars
    h2 = qhead(quote, 30)
    for c in comments:
        body = norm(c.get("body") or "")
        if h2 and h2 in body:
            return c
    return None


def match_post(quote, post):
    if not post:
        return None
    body = norm(post.get("selftext") or "")
    h = qhead(quote, 60)
    if h and h in body:
        return post
    return None
