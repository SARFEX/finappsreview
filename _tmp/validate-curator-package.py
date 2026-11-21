import json, io, re, sys
sys.stdout.reconfigure(encoding='utf-8')

pkg = json.load(io.open('_tmp/curator-top-free-trading-portfolio-analytics.json', encoding='utf-8'))
apps = json.load(io.open('database/apps.json', encoding='utf-8'))
by_slug = {a['slug']: a for a in apps}
cats = io.open('site/src/data/categories.ts', encoding='utf-8').read()
labels = re.search(r"FEATURE_LABELS[^=]*=\s*\{([\s\S]*?)\n\}", cats)
valid = {m.group(1) for m in re.finditer(r"'([a-zA-Z]+)':", labels.group(1))}
tops = json.load(io.open('data-site/tops.json', encoding='utf-8'))
top = [t for t in tops if t['slug'] == pkg['slug']]
errs = []
if not top:
    errs.append('slug not in tops.json')
top = top[0]
o = pkg['order']
if not (5 <= len(o) <= 25): errs.append('order len %d' % len(o))
if len(set(o)) != len(o): errs.append('dup order')
for s in o:
    a = by_slug.get(s)
    if not a: errs.append('not in base: ' + s)
    elif a['status'] == 'discontinued': errs.append('discontinued: ' + s)
if len(pkg['top3']) != 3: errs.append('top3 len')
for i, t3 in enumerate(pkg['top3']):
    if o[i] != t3['slug']: errs.append('top3 mismatch at %d' % i)
    if len(t3['whyHere'].strip()) < 40: errs.append('whyHere short ' + t3['slug'])
    if len(t3['strengths']) < 2: errs.append('strengths<2 ' + t3['slug'])
    if len(t3['lacked'].strip()) < 15: errs.append('lacked short ' + t3['slug'])
    if t3['slug'] not in by_slug: errs.append('top3 not in base')
if not (10 <= len(pkg['title']) <= 70): errs.append('title len %d' % len(pkg['title']))
if not (70 <= len(pkg['description']) <= 170): errs.append('description len %d' % len(pkg['description']))
if len(pkg['intro'].strip()) < 120: errs.append('intro short')
if not (3 <= len(pkg['faq']) <= 6): errs.append('faq count')
for it in pkg['faq']:
    if len(it['q']) < 15: errs.append('q short: ' + it['q'][:30])
    if len(it['a']) < 40: errs.append('a short: ' + it['q'][:30])
for f in (pkg['criteriaFeatures'] if pkg.get('criteriaFeatures') is not None else []):
    if f not in valid: errs.append('bad feature ' + f)  # real validator: validFeatures is EMPTY (regex expects quoted keys)
# onbalance rule (tools/apply-tops-content.mjs lines 92-100)
ob = by_slug.get('onbalance')
fitF = fitP = fitC = None
if ob and ob['status'] != 'discontinued' and 'onbalance' not in o:
    feats = pkg['criteriaFeatures'] if isinstance(pkg.get('criteriaFeatures'), list) else (top['criteria'].get('features') or [])
    fitF = all(x in (ob.get('features') or []) for x in feats)
    pm = pkg.get('pricingModel') if pkg.get('pricingModel') else top['criteria'].get('pricingModel')
    fitP = (pm == ob['pricingModel']) if pm else True
    cat = pkg.get('criteriaCategory') if pkg.get('criteriaCategory') is not None else top['criteria'].get('category')
    fitC = (cat == ob['category']) if cat else True
    if fitF and fitP and fitC: errs.append('onbalance REQUIRED but missing')
# renderer consistency: every order member must pass matchesCriteria (site/src/data/curated.ts:76-86)
crit_f = pkg['criteriaFeatures'] if pkg.get('criteriaFeatures') else top['criteria'].get('features') or []  # omitted -> top keeps ["portfolioAnalytics"]
crit_pm = pkg.get('pricingModel') or top['criteria'].get('pricingModel')
crit_cat = pkg.get('criteriaCategory') or top['criteria'].get('category')
invisible = []
for s in o:
    a = by_slug[s]
    if any(f not in (a.get('features') or []) for f in crit_f) \
       or (crit_pm and a.get('pricingModel') != crit_pm) \
       or (crit_cat and a.get('category') != crit_cat):
        invisible.append(s)
print('title len:', len(pkg['title']), '| desc len:', len(pkg['description']), '| intro len:', len(pkg['intro']))
print('onbalance fit: features=%s pricing=%s category=%s -> required=%s (in order: %s)' % (fitF, fitP, fitC, fitF and fitP and fitC, 'onbalance' in o))
print('order members that would NOT render under final criteria:', invisible or 'NONE')
print('criteria:', crit_f, crit_pm, crit_cat)
print('VALIDATION:', 'PASS' if not errs else 'FAIL: ' + '; '.join(errs))
