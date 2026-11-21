import json, re

data = json.load(open(r'D:\Projects\finance-apps-directory\data-site\_tmp\rewrite_candidate.json', encoding='utf-8'))

errors = []
ok = lambda m: print('PASS:', m)

# Unchanged fields
src = json.load(open(r'D:\Projects\finance-apps-directory\data-site\tops-content\top-crypto-tax-services.json', encoding='utf-8'))
for k in ['slug', 'title', 'description', 'order', 'criteriaFeatures', 'pricingModel', 'sources']:
    if data[k] != src[k]:
        errors.append(f'{k} changed!')
    else:
        ok(f'{k} unchanged')

if [t['slug'] for t in data['top3']] != src['order'][:3]:
    errors.append('top3 slugs mismatch')
else:
    ok('top3 slugs = first three of order')

# apps covers all order slugs, in order
if [a['slug'] for a in data['apps']] != data['order']:
    errors.append('apps slugs != order')
else:
    ok('apps slugs == order (10)')

# Field constraints
if len(data['title']) <= 70: ok(f'title len {len(data["title"])} <= 70')
else: errors.append('title too long')
if 70 <= len(data['description']) <= 170: ok(f'description len {len(data["description"])} in 70..170')
else: errors.append('description out of range')
if len(data['intro']) >= 200: ok(f'intro len {len(data["intro"])} >= 200')
else: errors.append('intro too short')
paras = data['intro'].split('\n\n')
if 2 <= len(paras) <= 3: ok(f'intro paragraphs: {len(paras)}')
else: errors.append(f'intro paragraphs = {len(paras)}')
if 3 <= len(data['faq']) <= 5: ok(f'faq count {len(data["faq"])}')
else: errors.append('faq count out of range')

# apps blocks constraints
for a in data['apps']:
    s = a['slug']
    if len(a['whyHere']) < 50: errors.append(f'{s}: whyHere {len(a["whyHere"])} < 50')
    if not (2 <= len(a['strengths']) <= 3): errors.append(f'{s}: strengths count {len(a["strengths"])}')
    if len(a['lacked']) < 15: errors.append(f'{s}: lacked too short')
ok('apps blocks: whyHere>=50, strengths 2-3, lacked>=15 (any failure listed above)')

# banned formula
banned = ['carries no rank', 'editorial pick without a rank']
blob = json.dumps(data, ensure_ascii=False).lower()
for b in banned:
    if b in blob: errors.append(f'banned formula present: {b}')
ok('no banned rank formulas')

# no app names in intro
names = ['koinly', 'cointracker', 'coinledger', 'tokentax', 'zenledger', 'koinx', 'kryptos', 'waltio', 'recap', 'turbotax', 'onbalance', 'accointing']
intro_l = data['intro'].lower()
hits = [n for n in names if n in intro_l]
if hits: errors.append(f'app names in intro: {hits}')
else: ok('no app names in intro')

# faq questions come from PAA list
paa = ["Which crypto tax software is best for DeFi?",
       "When is crypto tax software not enough?",
       "Is free crypto tax software accurate?",
       "Do crypto tax software results need review before filing?",
       "Does Form 1099-DA replace crypto tax software?",
       "What should I compare before choosing crypto tax software?",
       "Which crypto tax tools are fully updated for the new IRS reporting requirements?"]
for f in data['faq']:
    if f['q'] not in paa: errors.append(f'faq q not from paa: {f["q"]}')
ok('all faq questions are from the PAA list')

# top3 kept verbatim from source
src3 = {t['slug']: t for t in src['top3']}
for t in data['top3']:
    if json.dumps(t, sort_keys=True) != json.dumps(src3[t['slug']], sort_keys=True):
        errors.append(f'top3 entry {t["slug"]} modified')
ok('top3 entries kept verbatim from source file')

print()
print('ERRORS:' if errors else 'ALL CHECKS PASSED')
for e in errors: print(' -', e)
