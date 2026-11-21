"""Cross-top templating check: shared n-grams and near-duplicate sentences
between the 4 sampled tops-content packages. Read-only."""
import json, re, itertools, collections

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
    """All prose strings of a package, labeled."""
    out = []
    out.append(('intro', d.get('intro', '')))
    out.append(('why', d.get('why', '')))
    out.append(('description', d.get('description', '')))
    for t in d.get('top3', []):
        out.append((f"top3.{t['slug']}.whyHere", t.get('whyHere', '')))
        out.append((f"top3.{t['slug']}.lacked", t.get('lacked', '')))
        for s in t.get('strengths', []):
            out.append((f"top3.{t['slug']}.strength", s))
    for i, faq in enumerate(d.get('faq', [])):
        out.append((f'faq{i}.q', faq.get('q', '')))
        out.append((f'faq{i}.a', faq.get('a', '')))
    return out

def norm(s):
    s = s.lower()
    s = re.sub(r'[\u2019\u2018\u201c\u201d]', "'", s)
    s = re.sub(r'[\u2014\u2013\u2012]', '-', s)
    s = re.sub(r"[^a-z0-9'$. -]+", ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def ngrams(s, n):
    w = s.split()
    return set(tuple(w[i:i+n]) for i in range(len(w)-n+1))

N = 10  # 10-gram = long shared verbatim run
data = {slug: texts(load(slug)) for slug in SLUGS}
full = {slug: norm(' '.join(t for _, t in data[slug])) for slug in SLUGS}

print('=== word counts (normalized prose) ===')
for slug in SLUGS:
    print(f'{slug}: {len(full[slug].split())} words')

print()
print(f'=== shared {N}-grams between tops (raw counts) ===')
pairs = list(itertools.combinations(SLUGS, 2))
for a, b in pairs:
    ga, gb = ngrams(full[a], N), ngrams(full[b], N)
    shared = ga & gb
    print(f'{a}  <->  {b}: {len(shared)} shared {N}-grams')
    for g in sorted(shared):
        print('    ', ' '.join(g))

print()
print('=== near-duplicate sentence pairs (Jaccard on 5-grams >= 0.55) ===')
def sentences(slug):
    sents = []
    for label, t in data[slug]:
        for s in re.split(r'(?<=[.!?])\s+', t):
            s2 = norm(s)
            if len(s2.split()) >= 8:
                sents.append((label, s, s2))
    return sents
S = {slug: sentences(slug) for slug in SLUGS}
for a, b in pairs:
    n_hits = 0
    for la, sa, na in S[a]:
        ga = ngrams(na, 5)
        if not ga: continue
        for lb, sb, nb in S[b]:
            gb = ngrams(nb, 5)
            if not gb: continue
            j = len(ga & gb) / len(ga | gb)
            if j >= 0.55:
                n_hits += 1
                print(f'[{a}:{la}] <-> [{b}:{lb}] j={j:.2f}')
                print(f'   A: {sa[:160]}')
                print(f'   B: {sb[:160]}')
    if n_hits == 0:
        print(f'{a} <-> {b}: none')

print()
print('=== repeated sentence skeletons within/across tops (function-word frame) ===')
def frame(s2):
    # keep only common function words -> reveals template shape
    keep = {'the','a','an','of','for','to','and','with','in','is','are','that','it','from','on','its','their',
            'no','not','free','plan','price','month','year','trial','app','apps','each','three','pick','first'}
    w = s2.split()
    return ' '.join(x for x in w if x in keep)
frames = collections.defaultdict(list)
for slug in SLUGS:
    for la, sa, na in S[slug]:
        f = frame(na)
        if len(f.split()) >= 8:
            frames[f].append((slug, la, sa))
shown = 0
for f, occ in sorted(frames.items(), key=lambda kv: -len(kv[1])):
    slugs = {s for s, _, _ in occ}
    if len(slugs) >= 2 and len(occ) >= 2:
        shown += 1
        if shown > 12: break
        print(f'FRAME x{len(occ)} in tops {sorted(slugs)}: "{f}"')
        for s, la, sa in occ[:6]:
            print(f'    [{s}:{la}] {sa[:120]}')
