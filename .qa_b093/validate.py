import json, re, sys

schema = json.load(open('schema/criteria.json', encoding='utf-8'))
fields = {f['key']: f for f in schema['fields']}
feature_keys = {f['key'] for f in schema['features']}
batch = json.load(open('data/apps/batch-b093.json', encoding='utf-8'))

errors = []
def err(i, key, msg): errors.append(f"[{i}] {batch[i]['name']}: {key}: {msg}")

type_ok = {'string': str, 'text': str, 'enum': str, 'boolean': bool, 'number': (int, float)}

for i, rec in enumerate(batch):
    # missing/extra keys
    for k in fields:
        if k not in rec: err(i, k, 'MISSING FIELD')
    for k in rec:
        if k not in fields: err(i, k, 'EXTRA FIELD (not in schema)')
    for k, f in fields.items():
        if k not in rec: continue
        v = rec[k]
        t = f['type']
        if v is None:
            if f.get('required'): err(i, k, 'required but null')
            continue
        if t in ('string', 'text', 'enum'):
            if not isinstance(v, str) or not v.strip(): err(i, k, f'type {t} expected non-empty str, got {v!r}')
            if t == 'enum' and 'allowedValues' in f and v not in f['allowedValues']:
                err(i, k, f'value {v!r} not in allowedValues')
        elif t == 'boolean':
            if not isinstance(v, bool): err(i, k, f'expected bool, got {v!r}')
        elif t == 'number':
            if isinstance(v, bool) or not isinstance(v, (int, float)): err(i, k, f'expected number, got {v!r}')
        elif t == 'string[]':
            if not isinstance(v, list) or not all(isinstance(x, str) and x.strip() for x in v):
                err(i, k, f'expected string[], got {v!r}')
            elif v == [] and k == 'platforms': err(i, k, 'empty platforms')
    # cross-field rules
    if rec.get('openSource') is True and not rec.get('sourceUrl') and not rec.get('license'):
        err(i, 'openSource', 'true without license/sourceUrl')
    if rec.get('openSource') is False and (rec.get('license') or rec.get('sourceUrl')):
        err(i, 'license/sourceUrl', 'set but openSource=false')
    if rec.get('license') and rec.get('openSource') is not True: err(i, 'license', 'set but openSource!=true')
    feats = rec.get('features') or []
    for x in feats:
        if x not in feature_keys: err(i, 'features', f'unknown feature key {x!r}')
    sc = rec.get('supportChannels') or []
    allowed_sc = {'email','chat','phone','help-center','community','social-media'}
    for x in sc:
        if x not in allowed_sc: err(i, 'supportChannels', f'{x!r} not allowed')
    # slug
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', rec.get('slug','')): err(i, 'slug', 'bad slug format')
    # price currency heuristic: digits present but no currency marker
    pd = rec.get('priceDetails')
    if isinstance(pd, str):
        digits = re.search(r'\d', pd) is not None
        cur = re.search(r'(\$|₽|€|£|₦|₹|AED|SAR|USD|EUR|GBP|NGN|AUD|NZD|CAD|UAH|KZT|₺|R\$|SGD|HKD|CHF|SEK|NOK|DKK|PLN|CZK|TRY|BRL|MXN|JPY|CNY|INR|IDR|PHP|VND|THB|KRW|ILS|A\$|C\$|NZ\$|R\$|HK\$|S\$|GST|SAR|QAR|KWD|BHD|OMR|JOD|EGP|MAD|TND|ZAR|KES|GHS|TZS|UGX|XOF|XAF|PKR|BDT|LKR|NPR|MMK|KHR|LAK|BTC|ETH)', pd)
        if digits and not cur: err(i, 'priceDetails', f'digits without recognizable currency: {pd!r}')
    # status vs release year sanity
    if rec.get('status') == 'active' and isinstance(rec.get('yearLatestRelease'), int) and rec['yearLatestRelease'] <= 2024:
        err(i, 'status', f"active but yearLatestRelease={rec['yearLatestRelease']} (>=2y old as of 2026)")
    if rec.get('status') == 'discontinued' and isinstance(rec.get('yearLatestRelease'), int) and rec['yearLatestRelease'] >= 2025:
        err(i, 'status', f"discontinued but yearLatestRelease={rec['yearLatestRelease']}")
    if rec.get('latestVersion') and rec.get('yearLatestRelease') is None:
        err(i, 'yearLatestRelease', f"latestVersion={rec['latestVersion']} present but release year unknown")
    # ratings sanity
    for rk in ('appStoreRating','googlePlayRating'):
        rv = rec.get(rk)
        if rv is not None and not (1 <= rv <= 5): err(i, rk, f'out of 1-5: {rv}')
    if rec.get('ratingsCount') is not None and (rec.get('ratingsCount') < 0): err(i, 'ratingsCount', 'negative')

# slug uniqueness across batch AND across whole catalog
slugs = [r.get('slug') for r in batch]
dups = {s for s in slugs if slugs.count(s) > 1}
if dups: errors.append(f'DUPLICATE SLUGS IN BATCH: {dups}')

all_slugs = {}
import glob
for f in sorted(glob.glob('data/apps/batch-b*.json')):
    if 'bak' in f: continue
    try: data = json.load(open(f, encoding='utf-8'))
    except Exception: continue
    if isinstance(data, dict): data = data.get('apps', data.get('records', []))
    for r in data:
        s = r.get('slug')
        if s:
            all_slugs.setdefault(s, []).append(f)
for s, fs in all_slugs.items():
    if len(fs) > 1 and 'b093' in str(fs):
        errors.append(f'SLUG "{s}" also in: {fs}')

print(f'Records: {len(batch)}')
print(f'Errors: {len(errors)}')
for e in errors: print(' -', e)
