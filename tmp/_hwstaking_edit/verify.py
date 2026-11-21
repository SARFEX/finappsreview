import json, sys, os, re, glob
sys.stdout.reconfigure(encoding='utf-8')

PATH = r'D:\Projects\finance-apps-directory\data-site\tops-content\top-hardware-wallets-staking.json'
ROOT = r'D:\Projects\finance-apps-directory\data-site'
MINE = 'top-hardware-wallets-staking'
N = 12

d = json.load(open(PATH, encoding='utf-8'))
print('JSON loads: OK')

# ---- 1. forbidden fields unchanged (expected values typed from the pre-edit read of the file)
exp_order = ["ledger-live-2","tangem-wallet","coolwallet","onekey","d-cent-wallet","secux-wallet"]
exp_slugs = ["ledger-live-2","tangem-wallet","coolwallet"]
exp_title = "Best hardware wallets for staking: offline keys, one-time price"
exp_sources = ["https://shop.ledger.com/pages/ledger-wallet","https://github.com/LedgerHQ/ledger-live",
 "https://tangem.com/en/pricing/","https://tangem.com","https://www.coolwallet.io","https://blog.coolwallet.io"]
checks = [
 ('slug', d['slug'], MINE),
 ('order', d['order'], exp_order),
 ('top3 slugs', [t['slug'] for t in d['top3']], exp_slugs),
 ('criteriaFeatures', d['criteriaFeatures'], ["stakingDeFi","offlineMode"]),
 ('pricingModel', d['pricingModel'], 'onetime'),
 ('title', d['title'], exp_title),
 ('sources', d['sources'], exp_sources),
]
ok = True
for name, got, exp in checks:
    status = 'OK' if got == exp else 'MISMATCH'
    if got != exp: ok = False
    print(f'{name}: {status}')

# ---- 2. lengths / counts
desc = d['description']
words = lambda s: len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'+/.$–-]*", s))
print(f'description: {len(desc)} chars (need 70-170) -> {"OK" if 70 <= len(desc) <= 170 else "FAIL"}')
print(f'intro: {words(d["intro"])} words, {len(d["intro"])} chars (need >=200) -> {"OK" if words(d["intro"]) >= 200 and len(d["intro"]) >= 200 else "FAIL"}')
print(f'faq count: {len(d["faq"])} (need 3-5) -> {"OK" if 3 <= len(d["faq"]) <= 5 else "FAIL"}')
for i, f in enumerate(d['faq'], 1):
    wc = words(f['a'])
    print(f'  faq[{i}] answer: {wc} words (need 40-80) -> {"OK" if 40 <= wc <= 80 else "FAIL"} | starts: "{f["a"][:60]}..."')

# ---- 3. 12-gram uniqueness vs corpus of every other page
def norm_tokens(s):
    s = s.lower()
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    return s.split()

def grams_from(strings):
    toks = []
    for s in strings:
        toks.extend(norm_tokens(s))
    return set(tuple(toks[i:i+N]) for i in range(len(toks)-N+1))

my_strings = [d['description'], d['intro'], d['why']]
for t in d['top3']:
    my_strings += [t['whyHere'], t['lacked']] + t['strengths']
for f in d['faq']:
    my_strings += [f['q'], f['a']]
my_grams = grams_from(my_strings)
print(f'\nmy 12-grams: {len(my_grams)}')

corpus = {}  # page-id -> grams

for t in json.load(open(os.path.join(ROOT,'tops.json'), encoding='utf-8')):
    if t['slug'] == MINE: continue
    strs = [t.get('title',''), t.get('description',''), t.get('intro',''), t.get('why','')]
    for k in ('top3','apps'):
        for it in t.get(k,[]) or []:
            strs += [it.get('whyHere',''), it.get('lacked','')] + list(it.get('strengths',[]))
    for f in t.get('faq',[]) or []:
        strs += [f['q'], f['a']]
    for rt in t.get('relatedTops',[]) or []:
        strs.append(rt.get('note',''))
    corpus['top:'+t['slug']] = grams_from(strs)

for p in glob.glob(os.path.join(ROOT,'tops-content','*.json')):
    if os.path.basename(p).startswith(MINE): continue
    dd = json.load(open(p, encoding='utf-8'))
    strs = [str(v) for v in dd.values() if isinstance(v,str)]
    for it in dd.get('top3',[]): strs += [it.get('whyHere',''), it.get('lacked','')] + list(it.get('strengths',[]))
    for f in dd.get('faq',[]): strs += [f['q'], f['a']]
    corpus['tops-content:'+os.path.basename(p)] = grams_from(strs)

for p in glob.glob(os.path.join(ROOT,'compare-texts','*.json')):
    dd = json.load(open(p, encoding='utf-8'))
    strs = []
    for t in dd.get('texts',[]):
        strs += [t.get('why',''), t.get('verdict',''), t.get('pickAIf',''), t.get('pickBIf',''), t.get('description','')]
        strs += list(t.get('keyDifferences',[]))
    corpus['compare:'+os.path.basename(p)] = grams_from(strs)

for p in glob.glob(os.path.join(ROOT,'alternatives-content','*.json')):
    dd = json.load(open(p, encoding='utf-8'))
    def collect(o, out):
        if isinstance(o,str): out.append(o)
        elif isinstance(o,dict):
            for v in o.values(): collect(v,out)
        elif isinstance(o,list):
            for v in o: collect(v,out)
    out=[]; collect(dd,out)
    corpus['alt:'+os.path.basename(p)] = grams_from(out)

arts = json.load(open(os.path.join(ROOT,'articles.json'), encoding='utf-8'))
for a in arts:
    out=[a.get('title',''), a.get('description','')]
    def collect(o, outp):
        if isinstance(o,str): outp.append(o)
        elif isinstance(o,dict):
            for v in o.values(): collect(v,outp)
        elif isinstance(o,list):
            for v in o: collect(v,outp)
    collect(a.get('outline',[]), out)
    corpus['article:'+a.get('slug','?')] = grams_from(out)

apps = json.load(open(r'D:\Projects\finance-apps-directory\database\apps.json', encoding='utf-8'))
for a in apps:
    corpus['app:'+a.get('slug','?')] = grams_from([a.get('descriptionShort','') or '', a.get('descriptionLong','') or '', a.get('priceDetails','') or ''])

print(f'corpus pages: {len(corpus)}')

collisions = {}
for pg, g in corpus.items():
    shared = my_grams & g
    for sh in shared:
        collisions.setdefault(sh, set()).add(pg)

if collisions:
    print(f'\nCOLLIDING 12-GRAMS: {len(collisions)}')
    for sh, pgs in sorted(collisions.items(), key=lambda x:-len(x[1]))[:40]:
        print(f'  [{len(pgs)} pages] "{" ".join(sh)}" -> {sorted(pgs)[:4]}')
else:
    print('\n12-GRAM CHECK: no overlap with any other page — OK')

# ---- 4. flagged-pattern guard: phrases like the template grams seen in the report
bad_patterns = [r're[- ]?check', r're[- ]?verif']
for field in ('description','intro','why'):
    for bp in bad_patterns:
        if re.search(bp, d[field], re.I):
            print(f'NOTE: pattern {bp!r} present in {field}')
print('pattern guard done')
print('\nOVERALL:', 'PASS' if ok and 70<=len(desc)<=170 and words(d['intro'])>=200 and 3<=len(d['faq'])<=5 and not collisions else 'SEE ABOVE')
