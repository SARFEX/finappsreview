"""Verify quotes against fetched page text. Anti-hallucination check.

Levels:
  L1 = casefold + whitespace collapse (the ask's normalization; + HTML entity unescape on page text)
  L2 = L1 + typographic punctuation mapped to ASCII (diagnostic fallback)
  L3 = alnum-only comparison (diagnostic fallback)
Sources: visible = page with script/style stripped; soup = whole HTML incl. script/JSON blobs.
"""
import json, re, html as htmlmod, subprocess, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = pathlib.Path(r"D:\Projects\finance-apps-directory\.tmp-quote-verify")
sel = json.loads((BASE / "selected.json").read_text(encoding="utf-8"))

UA_CHROME = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
             "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
UA_GOOGLEBOT = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"

def fetch(url, ua):
    cmd = ["curl", "-sS", "-L", "--compressed", "--max-time", "45", "-A", ua,
           "-H", "Accept-Language: en-US,en;q=0.9,ru;q=0.8",
           "-w", "\n@@META@@%{http_code}|%{url_effective}", "--", url]
    p = subprocess.run(cmd, capture_output=True)
    data = p.stdout
    i = data.rfind(b"@@META@@")
    if i < 0:
        return None, "ERR", p.stderr.decode(errors="replace")[:200]
    body, meta = data[:i], data[i + 8:].decode()
    code, final = meta.split("|", 1)
    return body, code, final

def html_to_visible(raw):
    t = raw.decode("utf-8", errors="replace")
    t = re.sub(r"(?is)<(script|style|noscript|template)[^>]*>.*?</\1\s*>", " ", t)
    t = re.sub(r"(?is)<!--.*?-->", " ", t)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    return htmlmod.unescape(htmlmod.unescape(t))

def html_to_soup(raw):
    t = raw.decode("utf-8", errors="replace")
    t = re.sub(r"(?s)<[^>]+>", " ", t)  # keep script content (shoebox/JSON-LD)
    t = htmlmod.unescape(htmlmod.unescape(t))
    def dec(m):
        try:
            return chr(int(m.group(1), 16))
        except Exception:
            return m.group(0)
    t = re.sub(r"\\u\{?([0-9a-fA-F]{4,6})\}?", dec, t)
    t = t.replace("\\n", " ").replace('\\"', '"').replace("\\/", "/")
    return t

WS = re.compile(r"\s+")
def norm1(s):
    return WS.sub(" ", s.replace("\u00a0", " ")).strip().casefold()

def norm2(s):
    s = (s.replace("\u2019", "'").replace("\u2018", "'")
          .replace("\u201c", '"').replace("\u201d", '"')
          .replace("\u2013", "-").replace("\u2014", "-").replace("\u2212", "-")
          .replace("\u2026", "..."))
    s = re.sub(r"[\u200b\u200c\u200d\ufeff\u00ad]", "", s)
    return norm1(s)

def norm3(s):
    return re.sub(r"[^0-9a-z\u0430-\u04ff\u4e00-\u9fff]+", "", norm2(s))

def check(quote, visible, soup):
    q1, q2, q3 = norm1(quote), norm2(quote), norm3(quote)
    v1, s1 = norm1(visible), norm1(soup)
    v2, s2 = norm2(visible), norm2(soup)
    v3, s3 = norm3(visible), norm3(soup)
    trials = [("L1 visible", q1 in v1), ("L1 soup", q1 in s1),
              ("L2 visible", q2 in v2), ("L2 soup", q2 in s2),
              ("L3 visible", q3 in v3), ("L3 soup", q3 in s3)]
    hits = [name for name, ok in trials if ok]
    lvl = hits[0] if hits else None
    # diagnostics on miss: head/tail 45-char alnum probes
    head = tail = None
    if not lvl:
        h = re.sub(r"[^0-9a-z\u0430-\u04ff\u4e00-\u9fff]+", "", norm2(quote))[:45]
        t = re.sub(r"[^0-9a-z\u0430-\u04ff\u4e00-\u9fff]+", "", norm2(quote))[-45:]
        head = ("visible" if h in v3 else "soup" if h in s3 else "NO")
        tail = ("visible" if t in v3 else "soup" if t in s3 else "NO")
    return lvl, head, tail

results = []
for item in sel:
    op = item["op"]
    if op["platform"] == "reddit":
        results.append({**item, "status": "SKIP(reddit→browser)"})
        continue
    variants = [("chrome", op["url"], UA_CHROME)]
    if "forum.manager.io" in op["url"]:
        variants.append(("discourse-json", op["url"] + ".json", UA_CHROME))
    variants.append(("googlebot", op["url"], UA_GOOGLEBOT))
    best = None
    log = []
    for vname, vurl, vua in variants:
        body, code, final = fetch(vurl, vua)
        if body is None or code in ("000", "ERR"):
            log.append(f"{vname}: FETCH-ERR {code}")
            continue
        vis, soup = html_to_visible(body), html_to_soup(body)
        lvl, head, tail = check(op["quote"], vis, soup)
        author_in = (op.get("author") or "") and (op["author"] in vis or op["author"] in soup)
        log.append(f"{vname}: code={code} final={final[:90]} match={lvl or 'MISS'} head={head} tail={tail} author_seen={bool(author_in)}")
        if lvl and (best is None or lvl.startswith("L1")):
            best = {"variant": vname, "http": code, "final_url": final, "match": lvl,
                    "author_seen": bool(author_in)}
        if best and best["match"].startswith("L1"):
            break
    results.append({**item, "status": "checked", "best": best, "log": log})

(BASE / "results_curl.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
for r in results:
    op = r["op"]
    print(f"\n=== {r['file']} [{r['idx']}] {op['platform']} | {op['author']}")
    print(f"    url: {op['url']}")
    print(f"    quote[:80]: {op['quote'][:80]!r}")
    for line in r.get("log", ["status: " + r["status"]]):
        print(f"    {line}")
