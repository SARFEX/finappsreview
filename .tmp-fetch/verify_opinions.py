# Independent verification: every quote in copilot-money.json must be found
# in the raw source material (live Apple RSS feed / archived Reddit HTML).
import json, re, html, io, sys, urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

D = "D:/Projects/finance-apps-directory/.tmp-fetch/"
recs = json.load(open("D:/Projects/finance-apps-directory/data-site/opinions-raw/copilot-money.json", encoding="utf-8"))
print("records:", len(recs))

def norm(s):
    return re.sub(r"\s+", " ", s)

# 1) Build the full text corpus per URL from raw material
corpus = {}

# Reddit archived pages -> extract JSON-LD comment texts + post body
MOJI = {"\u0422": "'", "\u0423": "\u201c", "\u0424": "\u201d", "\u0415": "\u2026", "\u0427": "\u2014"}
def de_moji(s):
    for a, b in MOJI.items():
        s = s.replace(a, b)
    return s

def reddit_text(fn):
    raw = de_moji(open(D + fn, encoding="utf-8", errors="ignore").read())
    parts = []
    i = raw.find('"@type":"Comment"')
    if i > 0:
        s = raw.rfind("<script", 0, i)
        e = raw.find("</script>", i)
        chunk = raw[s:e][raw[s:e].find(">") + 1 :]
        d = json.loads(chunk)
        it = [x for x in d if x.get("@type") == "DiscussionForumPosting"][0]
        b = re.search(r'post-rtjson-content" class="md[^"]*"[^>]*>(.*?)</div>', raw, re.S)
        if b:
            parts.append(norm(html.unescape(re.sub(r"<[^>]+>", " ", b.group(1)))))
        stack = list(it.get("comment", []))
        while stack:
            c = stack.pop()
            parts.append(norm(c.get("text", "")))
            stack.extend(c.get("comment", []))
        return " ||| ".join(parts)
    return ""

corpus["https://www.reddit.com/r/copilotmoney/comments/1hye3vc/my_thoughts_of_2_and_a_half_months_after_using/"] = reddit_text("wb_1hye3vc.html")
corpus["https://www.reddit.com/r/copilotmoney/comments/1lr9oeq/copilots_decline/"] = reddit_text("wb_1lr9oeq.html")
corpus["https://www.reddit.com/r/copilotmoney/comments/1luvwg4/actually_copilot_money_is_awesome/"] = reddit_text("wb_1luvwg4.html")

# 2) App Store: re-fetch live RSS feeds right now
app_urls = [u for u in {r["url"] for r in recs} if "itunes.apple.com" in u]
app_text = {}
for u in app_urls:
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as resp:
        d = json.loads(resp.read().decode("utf-8"))
    entries = d.get("feed", {}).get("entry", [])
    if isinstance(entries, dict):
        entries = [entries]
    texts = []
    for e in entries:
        if isinstance(e, dict) and "content" in e:
            texts.append(norm(e["content"]["label"]))
    app_text[u] = " ||| ".join(texts)
    print("live fetch OK:", u, "->", len(texts), "reviews")

# 3) Verify every record
fail = 0
for r in recs:
    src = corpus.get(r["url"], "") if "reddit" in r["url"] else app_text.get(r["url"], "")
    q = norm(r["quote"])
    ok = q in norm(src)
    # quote variants: apostrophe normalization fallback
    if not ok:
        ok = q.replace("\u2019", "'") in norm(src).replace("\u2019", "'")
    print(("PASS" if ok else "FAIL"), r["platform"], r["author"], "|", r["sentiment"], "| quote", len(r["quote"]), "chars")
    if not ok:
        fail += 1

print("FAILED:", fail)

# 4) Schema check
need = {"platform", "url", "author", "date", "quote", "sentiment", "topic"}
for r in recs:
    assert set(r.keys()) == need, r["author"]
    assert r["platform"] in {"reddit", "appstore", "googleplay", "trustpilot", "g2", "forum"}
    assert r["sentiment"] in {"positive", "negative", "mixed", "neutral"}
    assert len(r["quote"]) >= 40
    assert r["date"] and r["author"] and r["url"].startswith("https://")
print("schema OK")
