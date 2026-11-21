import re, collections

files = ['multiuser.txt','cashflow.txt','billreminder.txt','ai.txt','retirement.txt','creditscore.txt']
texts = {}
for f in files:
    t = open(f, encoding='utf-8').read().replace('\n',' ')
    texts[f] = re.sub(r'\s+',' ',t)

def sentences(t):
    parts = re.split(r'(?<=[.!?])\s+', t)
    return [p.strip() for p in parts if len(p.strip())>=60]

sentmap = collections.defaultdict(set)
for f,t in texts.items():
    for s in sentences(t):
        sentmap[s.lower()].add(f)

out = open('repeat_share.txt','w',encoding='utf-8')
out.write('Share of each page (by chars in >=60-char sentences) that appears verbatim on >=2 pages:\n')
for f,t in texts.items():
    sents = sentences(t)
    tot = sum(len(s) for s in sents)
    rep = sum(len(s) for s in sents if len(sentmap[s.lower()])>=2)
    out.write(f'{f:16s}: {rep}/{tot} chars repeated = {100*rep/tot:.1f}%\n')

# house-style meta-commentary phrases recurring across pages
phrases = [
    'the text says so instead of',
    'smoothed over',
    'rather than smoothing',
    'the gap is documented',
    're-verified',
    're-checked',
    'fact-check',
    'what it lacks',
    'why this top',
    'how were these apps picked',
    'the editorial cut',
    'treat it as',
    'treat the',
    'no indexable official page',
    'rest on the catalog',
    "follow the catalog's digests",
    'not because of who built it',
    'one list, ranked by the editors',
    'last updated: november 11, 2026',
]
out.write('\nHouse-style recurring phrases per page (count):\n')
for p in phrases:
    row = []
    for f,t in texts.items():
        c = t.lower().count(p)
        row.append(f'{f[:4]}:{c}')
    out.write(f'  {p!r:45s} ' + ' '.join(row) + '\n')
out.close()
print('ok')
