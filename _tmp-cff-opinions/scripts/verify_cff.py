import json, re, sys, html, datetime, os
sys.stdout.reconfigure(encoding='utf-8')

RAW = r"D:\Projects\finance-apps-directory\data-site\opinions-raw\cash-flow-frog.json"
SRC = r"D:\Projects\finance-apps-directory\_tmp-cff-opinions"

def norm(s):
    s = s.replace('\r', ' ')
    s = re.sub(r'\s+', ' ', s)
    return s.strip().lower()

recs = json.load(open(RAW, encoding='utf-8'))
print(f"records: {len(recs)}")
assert len(recs) >= 8, "need >=8"

# sentiment counts
from collections import Counter
sc = Counter(r['sentiment'] for r in recs)
pc = Counter(r['platform'] for r in recs)
print("sentiments:", dict(sc))
print("platforms:", dict(pc))
assert sc['negative'] >= 2 and sc['positive'] >= 2

# unique URLs
urls = [r['url'] for r in recs]
dups = [u for u in set(urls) if urls.count(u) > 1]
print("duplicate urls:", dups)

# quote length
for r in recs:
    if len(r['quote']) < 40:
        print("TOO SHORT:", r['author'], len(r['quote']))

# ---- source load ----
sources = {}  # (platform, author) -> normalized full source text
def add_source(platform, author, text):
    sources[(platform, author)] = norm(text)

# reddit: comment/post JSON dumps
def reddit_bodies():
    out = []
    for fn in ['as_148hwk1.json','as_mutu91.json','as_1phgs1f.json','as_1w5du7m.json','as_11h6mss.json']:
        d = json.load(open(os.path.join(SRC, fn), encoding='utf-8'))
        def walk(nodes):
            for n in nodes:
                c = n['data']
                out.append((c.get('author'), c.get('body','')))
                if n.get('children'): walk(n['children'])
        walk(d['data'])
    for fn in ['as_post_148hwk1.json','as_post_mutu91.json','as_post_11h6mss.json','as_post_1hthpb7.json','as_post_1mapyrf.json']:
        pass
    # UTJeannie comment came from a dedicated author search
    for fn in ['as_utjeannie.json']:
        d = json.load(open(os.path.join(SRC, fn), encoding='utf-8'))
        for c in d['data']:
            out.append((c.get('author'), c.get('body','')))
    for fn in ['as_post_148hwk1.json','as_post_mutu91.json','as_post_11h6mss.json','as_post_1hthpb7.json','as_post_1mapyrf.json']:
        d = json.load(open(os.path.join(SRC, fn), encoding='utf-8'))
        for p in d['data']:
            out.append((p['author'], p.get('selftext','')))
    return out

for author, body in reddit_bodies():
    if author:
        prev = sources.get(('reddit', author), '')
        sources[('reddit', author)] = prev + ' ||| ' + norm(body)

# xero: embedded review JSON
for f in ['xero_cff.html','xero_r2.html'] + ['xero_p%d.html'%i for i in range(3,8)]:
    raw = open(os.path.join(SRC, f), encoding='utf-8', errors='replace').read()
    i = raw.find('"reviews":')
    if i < 0: continue
    start = raw.find('[', i); depth = 0; end = None
    for j in range(start, len(raw)):
        if raw[j] == '[': depth += 1
        elif raw[j] == ']':
            depth -= 1
            if depth == 0: end = j+1; break
    for r in json.loads(raw[start:end]):
        key = ('appstore', r['user']['displayName'])
        sources[key] = sources.get(key, '') + ' ||| ' + norm(r.get('body','')) + ' ||| ' + norm(r.get('title') or '')

# capterra: markdown archive
cap = open(os.path.join(SRC, 'wb_capterra_reviews.md'), encoding='utf-8', errors='replace').read()
capn = norm(cap)

# appsumo: html archive
asu = open(os.path.join(SRC, 'wb_appsumo_reviews.html'), encoding='utf-8', errors='replace').read()
asun = norm(html.unescape(asu))

# ---- verify each record ----
fails = []
for n, r in enumerate(recs, 1):
    q = norm(r['quote'])
    platform, author = r['platform'], r['author']
    found = False
    if platform == 'reddit':
        found = q in sources.get(('reddit', author), '')
    elif platform == 'appstore':
        found = q in sources.get(('appstore', author), '')
    elif platform == 'capterra':
        found = q in capn
    elif platform == 'appsumo':
        found = q in asun
    status = 'PASS' if found else 'FAIL'
    if not found: fails.append((n, author, r['quote'][:80]))
    print(f"{status} #{n} [{platform}] {author} ({r['date']}) {r['sentiment']}")

print()
if fails:
    print("FAILED VERBATIM CHECK:", len(fails))
    for f in fails: print(f)
    sys.exit(1)
print("ALL QUOTES VERIFIED VERBATIM IN DOWNLOADED SOURCES")
