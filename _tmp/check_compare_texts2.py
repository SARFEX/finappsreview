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
    both = corpus[t['a']] + ' ' + corpus[t['b']]
    for m in re.findall(r'[\$£€₹][\d.,]+', txt):
        amount = m.rstrip('.,')
        if amount not in both:
            bad.append((t['a'], t['b'], 'amount in neither card:', amount))
print('invented amounts:', bad if bad else 'none')

# per-app attribution sanity: amounts that my text attaches to each app specifically
# (manual sample: print each pair with per-app card prices for eyeball audit)
for t in pkg['texts']:
    txt = t['why'] + ' ' + t['verdict']
    amounts = sorted(set(m.rstrip('.,') for m in re.findall(r'[\$£€₹][\d.,]+', txt)))
    in_a = [x for x in amounts if x in corpus[t['a']]]
    in_b = [x for x in amounts if x in corpus[t['b']] and x not in in_a]
    print(f"{t['a']} {in_a} | {t['b']} {in_b}")
