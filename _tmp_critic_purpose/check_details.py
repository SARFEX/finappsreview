import re, io, sys, os, html as htmlmod

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
BASE = 'D:/Projects/finance-apps-directory/site/dist/top'

def clean(seg):
    t = htmlmod.unescape(re.sub(r'<[^>]+>', ' ', seg))
    return re.sub(r'\s+', ' ', t).strip()

h = open(os.path.join(BASE, 'top-free-offline-finance-trackers', 'index.html'), encoding='utf-8').read()
h = re.sub(r'<script.*?</script>', '', h, flags=re.S)
flat = clean(h)
print('1) "editorial call" in rendered page:', flat.count('editorial call'), 'occurrences')
i = flat.find('editorial call')
for k in range(3):
    if i < 0: break
    print('   ...', flat[max(0,i-90):i+60].strip(), '...')
    i = flat.find('editorial call', i+1)
print('   "holds second place here by editorial call" present:', 'holds second place here by editorial call' in flat)

# 2) duplication check desc vs whyHere on crypto page positions 4-10
h2 = open(os.path.join(BASE, 'top-crypto-tax-services', 'index.html'), encoding='utf-8').read()
h2 = re.sub(r'<script.*?</script>', '', h2, flags=re.S)
def norm(t):
    t = t.lower().replace('more than ', '').replace('+', '')
    t = re.sub(r'[^a-z0-9 ]', ' ', t)
    return re.sub(r'\s+', ' ', t).split()

def overlap(a, b):
    A, B = norm(a), norm(b)
    if not A: return 0.0
    from collections import Counter
    ca, cb = Counter(A), Counter(B)
    common = sum((ca & cb).values())
    return common / len(A)

cards = re.findall(r'<h3 class="name"[^>]*>(.*?)</h3>(.*?)(?=<h3 class="name"|$)', h2, flags=re.S)
print('\n2) desc->whyHere word overlap (crypto page):')
for cm in cards:
    name = clean(cm[0]); block = cm[1]
    dm = re.search(r'<span class="desc"[^>]*>(.*?)</span>', block, flags=re.S)
    rest = block[dm.end():]
    pm = re.search(r'<p[^>]*>(.*?)</p>', rest, flags=re.S)
    desc, why = clean(dm.group(1)), clean(pm.group(1))
    print(f'   {name:12s} overlap {overlap(desc, why)*100:.0f}% of desc words found in whyHere')

# 3) offline page tail: which whyHere contain explicit rank-comparison statements
h3 = open(os.path.join(BASE, 'top-free-offline-finance-trackers', 'index.html'), encoding='utf-8').read()
h3 = re.sub(r'<script.*?</script>', '', h3, flags=re.S)
print('\n3) offline page: explicit rank rationale markers per card:')
cards = re.findall(r'<h3 class="name"[^>]*>(.*?)</h3>(.*?)(?=<h3 class="name"|$)', h3, flags=re.S)
for cm in cards:
    name = clean(cm[0]); block = cm[1]
    dm = re.search(r'<span class="desc"[^>]*>(.*?)</span>', block, flags=re.S)
    rest = block[dm.end():]
    pm = re.search(r'<p[^>]*>(.*?)</p>', rest, flags=re.S)
    why = clean(pm.group(1))
    has_rank = bool(re.search(r'ranks below|stays behind|below the podium|takes? (first|second|third)|holds (first|second|third|position)|position (four|five|six|seven|eight|nine|ten|eleven|twelve)|last place|only entry|fast entry|podium', why, flags=re.I))
    has_because = 'because' in why.lower() or 'so it' in why.lower()
    print(f'   {name:18s} position-named: {bool(re.search(r"(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|position|podium|last)", why, re.I))}, comparative-because: {has_because}')
