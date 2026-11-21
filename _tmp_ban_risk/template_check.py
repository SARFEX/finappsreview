import re, itertools, collections

files = ['multiuser.txt','cashflow.txt','billreminder.txt','ai.txt','retirement.txt','creditscore.txt']
texts = {}
for f in files:
    t = open(f, encoding='utf-8').read().replace('\n',' ')
    t = re.sub(r'\s+',' ',t)
    texts[f] = t

def shingles(t, n=8):
    words = re.findall(r"[A-Za-z0-9$£€₽%'’\-\+\.]+", t.lower())
    return set(' '.join(words[i:i+n]) for i in range(len(words)-n+1))

sh = {f: shingles(t) for f,t in texts.items()}

out = open('template_overlap.txt','w',encoding='utf-8')
out.write('8-word shingle overlap (page A vs page B), absolute counts and % of smaller page:\n')
tot = {f: len(sh[f]) for f in files}
out.write('shingle totals: ' + repr(tot) + '\n\n')
for a,b in itertools.combinations(files,2):
    common = sh[a] & sh[b]
    pct = 100*len(common)/min(tot[a],tot[b])
    out.write(f'{a:16s} vs {b:16s}: {len(common):5d} shared ({pct:4.1f}% of smaller)\n')

# group which shingles are shared across >=3 pages -> boilerplate core
cnt = collections.Counter()
for f in files:
    for s in sh[f]: cnt[s]+=1
core = [s for s,c in cnt.items() if c>=3]
out.write(f'\nShingles appearing on >=3 of 6 pages: {len(core)}\n')
# aggregate into readable sample
out.write('\nSample of cross-page shared shingles (boilerplate candidates), first 80, deduped by containment:\n')
core_sorted = sorted(core)
kept=[]
for s in core_sorted:
    if not any(s in k for k in kept):
        kept.append(s)
for s in kept[:80]:
    out.write('  * ' + s + '\n')
out.write(f'\nTotal deduped boilerplate candidates: {len(kept)}\n')

# Also: full shared SENTENCES across >=2 pages, excluding table-ish short ones
out.write('\n\n=== FULL SENTENCES SHARED BETWEEN >=2 PAGES (len>=60 chars) ===\n')
def sentences(t):
    parts = re.split(r'(?<=[.!?])\s+', t)
    return [p.strip() for p in parts if len(p.strip())>=60]
sentmap = collections.defaultdict(set)
for f,t in texts.items():
    for s in sentences(t):
        sentmap[s.lower()].add(f)
shared = [(s,fs) for s,fs in sentmap.items() if len(fs)>=2]
shared.sort(key=lambda x:-len(x[1]))
for s,fs in shared:
    out.write(f'[{len(fs)} pages] {s[:300]}\n')
out.close()
print('written')
