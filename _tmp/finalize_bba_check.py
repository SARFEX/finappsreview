import json, re, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r"D:/Projects/finance-apps-directory"
PKG = ROOT + "/data-site/tops-content/top-best-budgeting-apps.json"
problems = []

pkg = json.load(open(PKG, encoding='utf-8'))
apps_db = {a['slug']: a for a in json.load(open(ROOT + '/database/apps.json', encoding='utf-8'))}
tops = json.load(open(ROOT + '/data-site/tops.json', encoding='utf-8'))
top = next(t for t in tops if t['slug'] == pkg['slug'])

# --- replicate tools/apply-tops-content.mjs validation for this package ---
order = pkg.get('order')
if not isinstance(order, list) or not (5 <= len(order) <= 25):
    problems.append('order length')
if len(set(order)) != len(order):
    problems.append('order dups')
for s in order:
    if s not in apps_db: problems.append(f'order slug not in db: {s}')
    elif apps_db[s].get('status') == 'discontinued': problems.append(f'discontinued: {s}')
top3 = pkg.get('top3')
if not isinstance(top3, list) or len(top3) != 3:
    problems.append('top3 must have 3')
else:
    for i, t3 in enumerate(top3):
        if order[i] != t3['slug']: problems.append(f'top3[{i}] != order[{i}]')
        if len(t3['whyHere'].strip()) < 40: problems.append(f'top3 {t3["slug"]}: whyHere <40')
        if len(t3.get('strengths', [])) < 2: problems.append(f'top3 {t3["slug"]}: strengths <2')
        if len(t3['lacked'].strip()) < 15: problems.append(f'top3 {t3["slug"]}: lacked <15')
        if t3['slug'] not in apps_db: problems.append(f'top3 slug not in db: {t3["slug"]}')
if not (10 <= len(pkg['title']) <= 70): problems.append('title length')
if not (70 <= len(pkg['description']) <= 170): problems.append('description length')
if len(pkg['intro'].strip()) < 120: problems.append('intro <120')
faq = pkg.get('faq')
if not isinstance(faq, list) or not (3 <= len(faq) <= 6):
    problems.append('faq count')
else:
    for item in faq:
        if len(item['q']) < 15: problems.append('faq q <15')
        if len(item['a']) < 40: problems.append('faq a <40')
valid_features = {'budgeting','expenseTracking','goals'}  # verified against FEATURE_LABELS earlier
for f in pkg.get('criteriaFeatures', []):
    if f not in valid_features: problems.append(f'invalid feature key: {f}')
ap = pkg.get('apps')
if not isinstance(ap, list):
    problems.append('no apps array')
else:
    slugs = [a['slug'] for a in ap]
    if len(set(slugs)) != len(slugs): problems.append('apps dups')
    for a in ap:
        if a['slug'] not in apps_db: problems.append(f'apps slug not in db: {a["slug"]}')
        elif a['slug'] not in order: problems.append(f'apps slug not in order: {a["slug"]}')
        if len(a['whyHere'].strip()) < 50: problems.append(f'apps {a["slug"]}: whyHere <50 ({len(a["whyHere"])})')
        if len(a.get('strengths', [])) < 2: problems.append(f'apps {a["slug"]}: strengths <2')
        if len(a['lacked'].strip()) < 15: problems.append(f'apps {a["slug"]}: lacked <15')
    for s in order:
        if s not in slugs: problems.append(f'missing apps fact-block for {s}')
# onbalance gate
ob = apps_db.get('onbalance')
if ob and ob.get('status') != 'discontinued' and 'onbalance' not in order:
    fit_features = all(x in (ob.get('features') or []) for x in pkg['criteriaFeatures'])
    fit_pricing = pkg.get('pricingModel') == ob.get('pricingModel')
    fit_category = pkg.get('criteriaCategory') == ob.get('category')
    if fit_features and fit_pricing and fit_category:
        problems.append('onbalance must be in order')
for df in ('lastUpdated','datePublished'):
    if df in pkg and not re.match(r'^\d{4}-\d{2}-\d{2}$', pkg[df]): problems.append(f'{df} format')

# --- top3 blocks duplicated verbatim into apps (editor brief) ---
amap = {a['slug']: a for a in ap}
for t3 in top3:
    if amap.get(t3['slug']) != t3: problems.append(f'apps[{t3["slug"]}] != top3 entry')

# --- corrections actually applied ---
blob = json.dumps(pkg, ensure_ascii=False)
stale = ["2,900", "nor a specific freelancer audience",
         "Investment, net worth and bill-reminder tracking are absent",
         "strongest user verdict of the three, 4.89 stars across more than 116,000",
         "The only free plan in the top, with the cheapest paid tier",
         "cheapest subscription in this top:",
         "the developers' own store FAQ states that core features cost nothing",
         "42 active apps"]
for s in stale:
    if s in blob: problems.append(f'stale/overruled text still present: {s!r}')
must = ["7,700", "Calling all freelancers", "Beth", "Net Worth report is part of the official feature set",
        "balance-only tracking accounts", "41 active and one in beta", "free year for enrolled college students"]
for s in must:
    if s not in blob: problems.append(f'expected corrected text missing: {s!r}')

# --- uniqueness gate simulation (intro/why/faq answers, 12-grams across pages) ---
words = lambda s: re.findall(r"[a-z0-9']+", str(s or '').lower())
def grams_of(s):
    w = words(s)
    return [' '.join(w[i:i+12]) for i in range(len(w) - 11)] if len(w) >= 12 else []
grams = collections.defaultdict(list)
def add(key, text):
    for g in grams_of(text): grams[g].append(key)
pairs = json.load(open(ROOT + '/data-site/compare-pairs.json', encoding='utf-8'))
for p in pairs:
    add('compare:' + '-vs-'.join(sorted([p['aSlug'], p['bSlug']])),
        ' '.join([p.get('why',''), p.get('verdict','')] + (p.get('keyDifferences') or []) + [p.get('pickAIf',''), p.get('pickBIf','')]))
for t in tops:
    text = ' '.join([pkg['intro'], pkg['why']] + [f['a'] for f in faq]) if t['slug'] == pkg['slug'] else \
           ' '.join([t.get('intro',''), t.get('why','')] + [f['a'] for f in (t.get('faq') or [])])
    add(f'top:{t["slug"]}', text)
cross = {g: ks for g, ks in grams.items() if len(set(ks)) > 1}
for g, ks in cross.items():
    problems.append(f'12-gram on {set(ks)}: {g[:60]}...')

# --- per-block sentence sanity: no stale "in this top" superlatives that are false ---
for frag in ["strongest user verdict in the top:", "The only free plan in the top,"]:
    if frag in blob: problems.append(f'unscoped superlative present: {frag!r}')

print('problems:', len(problems))
for p in problems: print(' -', p)
print('apps blocks:', [a['slug'] for a in ap])
print('whyHere lens (apps):', {a['slug']: len(a['whyHere']) for a in ap})
print('cross-page 12-grams found:', len(cross))
