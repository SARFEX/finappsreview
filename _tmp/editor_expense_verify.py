import json, io, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = 'D:/Projects/finance-apps-directory'
pkg = json.load(io.open(ROOT + '/data-site/compare-texts/top-expense-report-scanners.json', encoding='utf-8'))
groups = json.load(io.open(ROOT + '/data-site/compare-groups.json', encoding='utf-8'))
g = [x for x in groups if x['top'] == 'top-expense-report-scanners'][0]
cards = {c['slug']: c for c in g['cards']}
pairs_db = json.load(io.open(ROOT + '/data-site/compare-pairs.json', encoding='utf-8'))
tops = json.load(io.open(ROOT + '/data-site/tops.json', encoding='utf-8'))
apps = json.load(io.open(ROOT + '/database/apps.json', encoding='utf-8'))
appcat = {a['slug']: a.get('category') or 'unknown' for a in apps}

problems = []
assert pkg['top'] == 'top-expense-report-scanners', 'top field wrong'

# coverage: exactly the group's pairs, same slugs, same order, no dups
expected = [(p['a'], p['b']) for p in g['pairs']]
got = [(t['a'], t['b']) for t in pkg['texts']]
if got != expected:
    problems.append(f'pair list mismatch: expected {expected}, got {got}')
if len(set(map(tuple, map(sorted, got)))) != len(got):
    problems.append('duplicate pairs in package')
for t in pkg['texts']:
    if t['a'] not in cards or t['b'] not in cards:
        problems.append(f"slug outside group: {t['a']}/{t['b']}")

# apply-compare-pairs.mjs validText thresholds
for t in pkg['texts']:
    k = f"{t['a']}-vs-{t['b']}"
    if len(t['why'].strip()) < 140: problems.append(f'{k}: why <140 ({len(t["why"].strip())})')
    if len(t['verdict'].strip()) < 80: problems.append(f'{k}: verdict <80 ({len(t["verdict"].strip())})')
    kd = [str(x).strip() for x in t['keyDifferences']]
    if not 2 <= len(kd) <= 4: problems.append(f'{k}: keyDifferences count {len(kd)}')
    for x in kd:
        if len(x) < 25: problems.append(f'{k}: keyDiff <25 ({len(x)})')
    if len(t['pickAIf'].strip()) < 30: problems.append(f'{k}: pickAIf <30')
    if len(t['pickBIf'].strip()) < 30: problems.append(f'{k}: pickBIf <30')
    d = str(t['description']).strip()
    if not 150 <= len(d) <= 160: problems.append(f'{k}: description len {len(d)}')
    if '…' in d: problems.append(f'{k}: description has ellipsis char')

def words(s): return re.findall(r"[a-z0-9']+", str(s or '').lower())

# first-4-word starters within the group
starts = [' '.join(words(t['why'])[:4]) for t in pkg['texts']]
if len(set(starts)) != len(starts): problems.append(f'starter collision inside group: {starts}')

# amount attribution: $ amounts in why+verdict must appear in the two cards' text
for t in pkg['texts']:
    corpus = ' '.join(cards[s]['priceDetails'] + ' ' + cards[s]['descriptionShort'] for s in (t['a'], t['b']))
    for m in re.findall(r'\$[\d.,]+', t['why'] + ' ' + t['verdict']):
        if m.rstrip('.,') not in corpus:
            problems.append(f"{t['a']}-vs-{t['b']}: amount not in cards: {m}")

# per-app attribution eyeball data
for t in pkg['texts']:
    txt = t['why'] + ' ' + t['verdict']
    amts = sorted(set(m.rstrip('.,') for m in re.findall(r'\$[\d.,]+', txt)))
    in_a = [x for x in amts if x in cards[t['a']]['priceDetails'] + cards[t['a']]['descriptionShort']]
    in_b = [x for x in amts if x in cards[t['b']]['priceDetails'] + cards[t['b']]['descriptionShort']]
    only = [x for x in amts if x not in in_a and x not in in_b]
    print(f"  {t['a']}{in_a} | {t['b']}{in_b} | neither:{only}")

# check-uniqueness.mjs 12-gram logic on post-apply corpus
newByKey = {tuple(sorted((t['a'], t['b']))): t for t in pkg['texts']}
pages = []
for p in pairs_db:
    key = tuple(sorted((p['aSlug'], p['bSlug'])))
    src = newByKey.get(key, p)
    text = ' '.join([src.get('why',''), src.get('verdict',''), ' '.join(src.get('keyDifferences') or []),
                     src.get('pickAIf',''), src.get('pickBIf','')])
    pages.append((f"compare:{'-vs-'.join(sorted((p['aSlug'], p['bSlug'])))}", text))
for t in tops:
    text = ' '.join([t.get('intro',''), t.get('why',''), ' '.join(f.get('a','') for f in t.get('faq') or [])])
    pages.append((f"top:{t['slug']}", text))

MY = {f"compare:{'-vs-'.join(sorted((t['a'], t['b'])))}" for t in pkg['texts']}
grams = {}
for key, text in pages:
    w = words(text)
    for i in range(len(w) - 11):
        grams.setdefault(' '.join(w[i:i+12]), set()).add(key)
for gm, ks in grams.items():
    if len(ks) > 1 and ks & MY:
        problems.append(f"12-gram involving my pages: '{gm}' on {sorted(ks)}")

# starter rule (>=4 same-category pairs sharing 4-word why starter)
starters = {}
for (key, text), p in zip(pages[:len(pairs_db)], pairs_db):
    s = ' '.join(words(text)[:4])
    if len(words(s)) < 4: continue
    starters.setdefault((appcat.get(p['aSlug'], 'unknown'), s), []).append(key)
for (cat, s), lst in starters.items():
    if len(lst) >= 4 and any(k in MY for k in lst):
        problems.append(f"starter rule hit: '{cat}' / '{s}' on {lst}")

# description uniqueness across the 8
ds = [t['description'] for t in pkg['texts']]
if len(set(ds)) != len(ds): problems.append('duplicate descriptions')

print()
print('VERIFY:', 'PROBLEMS' if problems else 'ALL CLEAN')
for p in problems: print(' -', p)
print('texts:', len(pkg['texts']))
