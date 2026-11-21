"""Pass 2: shorter n-grams, lower sentence threshold, within-top repeats,
and dist HTML prose-paragraph overlap. Read-only."""
import json, re, itertools, collections, html

SLUGS = [
    'top-best-budgeting-apps',
    'top-best-bill-reminder-apps',
    'top-best-cashflow-forecast-apps',
    'top-best-tax-filing-apps',
]

def load(slug):
    with open(f'data-site/tops-content/{slug}.json', encoding='utf-8') as f:
        return json.load(f)

def texts(d):
    out = [('intro', d.get('intro','')), ('why', d.get('why','')), ('description', d.get('description',''))]
    for t in d.get('top3', []):
        out.append((f"top3.{t['slug']}.whyHere", t.get('whyHere','')))
        out.append((f"top3.{t['slug']}.lacked", t.get('lacked','')))
        for s in t.get('strengths', []):
            out.append((f"top3.{t['slug']}.strength", s))
    for i, faq in enumerate(d.get('faq', [])):
        out.append((f'faq{i}.q', faq.get('q','')))
        out.append((f'faq{i}.a', faq.get('a','')))
    return out

def norm(s):
    s = s.lower()
    s = re.sub(r'[\u2019\u2018]', "'", s)
    s = re.sub(r'[\u201c\u201d]', '"', s)
    s = re.sub(r'[\u2014\u2013\u2012]', '-', s)
    s = re.sub(r"[^a-z0-9'$. -]+", ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

def ngrams(s, n):
    w = s.split()
    return collections.Counter(tuple(w[i:i+n]) for i in range(len(w)-n+1))

data = {slug: texts(load(slug)) for slug in SLUGS}
full = {slug: norm(' '.join(t for _, t in data[slug])) for slug in SLUGS}

for N in (6, 8):
    print(f'=== shared {N}-grams between tops ===')
    pairs = list(itertools.combinations(SLUGS, 2))
    for a, b in pairs:
        shared = set(ngrams(full[a], N)) & set(ngrams(full[b], N))
        print(f'{a} <-> {b}: {len(shared)}')
        # collapse overlapping windows into distinct phrases
        shown = set()
        for g in sorted(shared):
            ph = ' '.join(g)
            if any(ph in s or s in ph for s in shown):
                continue
            shown.add(ph)
        for ph in sorted(shown):
            print('    |', ph)
    print()

print('=== sentence pairs, Jaccard(5-grams) >= 0.35 ===')
def sentences(slug):
    sents = []
    for label, t in data[slug]:
        for s in re.split(r'(?<=[.!?])\s+', t):
            s2 = norm(s)
            if len(s2.split()) >= 8:
                sents.append((label, s, s2))
    return sents
S = {slug: sentences(slug) for slug in SLUGS}
for a, b in itertools.combinations(SLUGS, 2):
    hits = 0
    for la, sa, na in S[a]:
        ga = set(ngrams(na, 5))
        if not ga: continue
        for lb, sb, nb in S[b]:
            gb = set(ngrams(nb, 5))
            if not gb: continue
            j = len(ga & gb) / len(ga | gb)
            if j >= 0.35:
                hits += 1
                print(f'[{a}:{la}] <-> [{b}:{lb}] j={j:.2f}')
                print(f'   A: {sa[:150]}')
                print(f'   B: {sb[:150]}')
    if not hits:
        print(f'{a} <-> {b}: none')
print()

print('=== within-top repeated phrases (8+ grams occurring >1x inside same top) ===')
for slug in SLUGS:
    c = ngrams(full[slug], 8)
    shown, out = set(), []
    for g, n in c.items():
        if n > 1:
            ph = ' '.join(g)
            if any(ph in s or s in ph for s in shown): continue
            shown.add(ph)
            out.append((n, ph))
    if out:
        print(f'{slug}:')
        for n, ph in sorted(out, reverse=True)[:8]:
            print(f'   x{n}  {ph}')
print()

print('=== dist HTML: prose paragraphs shared between rendered pages ===')
paras = {}
for slug in SLUGS:
    with open(f'site/dist/top/{slug}/index.html', encoding='utf-8') as f:
        raw = f.read()
    ps = re.findall(r'<p\b[^>]*>(.*?)</p>', raw, re.S | re.I)
    clean = []
    for p in ps:
        p = re.sub(r'<[^>]+>', ' ', p)
        p = html.unescape(p)
        p = norm(p)
        if len(p.split()) >= 25:
            clean.append(p)
    paras[slug] = clean
    print(f'{slug}: {len(clean)} prose paragraphs (>=25 words)')
pairs = list(itertools.combinations(SLUGS, 2))
for a, b in pairs:
    shared = collections.Counter()
    for pa in paras[a]:
        ga = set(ngrams(pa, 10))
        for pb in paras[b]:
            gb = set(ngrams(pb, 10))
            inter = ga & gb
            if inter:
                shared[len(inter)] += 0
                ph = sorted(inter)[0]
                shared[' '.join(ph)] += 1
    if shared:
        print(f'{a} <-> {b}: SHARED 10-gram paragraph content:')
        for ph, n in sorted(shared.items(), key=lambda kv: -kv[1]):
            if ph == n: continue
            print('   |', ph)
    else:
        print(f'{a} <-> {b}: no shared 10-grams in prose paragraphs')
