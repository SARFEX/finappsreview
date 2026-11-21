import json, io, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

pkg = json.load(io.open('D:/Projects/finance-apps-directory/data-site/compare-texts/top-gamified-finance-apps.json', encoding='utf-8-sig'))
groups = json.load(io.open('D:/Projects/finance-apps-directory/data-site/compare-groups.json', encoding='utf-8-sig'))
g = [x for x in groups if x['top'] == 'top-gamified-finance-apps'][0]
cards = {c['slug']: c for c in g['cards']}
corpus = {s: (c['priceDetails'] + ' ' + c['descriptionShort']) for s, c in cards.items()}

bad = []
for t in pkg['texts']:
    txt = t['why'] + ' ' + t['verdict']
    for slug in (t['a'], t['b']):
        for m in re.findall(r'[\$£€₹][\d.,]+', txt):
            amount = m.rstrip('.,')
            if amount not in corpus[slug]:
                bad.append((t['a'], t['b'], slug, 'amount not in card:', amount))

print('mismatches:', bad if bad else 'none')
print()
for t in pkg['texts'][:4]:
    print(t['a'], 'vs', t['b'])
    for slug in (t['a'], t['b']):
        print('   card price:', cards[slug]['priceDetails'][:120])
