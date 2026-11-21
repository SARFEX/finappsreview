import json, os, re
from urllib.parse import quote

BASE = r'D:/Projects/finance-apps-directory'
TMP = os.path.join(BASE, '.tmp-a2')
batch = json.load(open(os.path.join(TMP, 'batch.json'), encoding='utf-8'))

recs = {}
for i in range(1, 9):
    p = os.path.join(TMP, f'part-{i:03d}.json')
    if os.path.exists(p):
        for slug, rec in json.load(open(p, encoding='utf-8')).items():
            recs[slug] = rec

def enc(s):
    if not isinstance(s, str):
        return s
    return ''.join(c if ord(c) < 128 else quote(c) for c in s)

def clean_url(u):
    if not isinstance(u, str):
        return u
    return enc(u)

missing = [b['slug'] for b in batch if b['slug'] not in recs]
extra = [s for s in recs if s not in {b['slug'] for b in batch}]
print('missing slugs:', missing)
print('extra slugs:', extra)

out = []
problems = []
for idx, b in enumerate(batch):
    slug = b['slug']
    r = recs.get(slug)
    if r is None:
        problems.append(f'{slug}: no record')
        continue
    shots = (r.get('screenshots') or []) if idx < 25 else []
    rec = {
        'slug': slug,
        'appStore': clean_url(r.get('appStore')),
        'googlePlay': clean_url(r.get('googlePlay')),
        'screenshots': [clean_url(s) for s in shots],
        'logoUrl': clean_url(r.get('logoUrl')),
    }
    # validations
    asu, gpu = rec['appStore'], rec['googlePlay']
    if asu and not re.match(r'^https://apps\.apple\.com/[a-z]{2}/app/.*id\d+/?$', asu):
        problems.append(f'{slug}: appStore pattern: {asu}')
    if gpu and not re.match(r'^https://play\.google\.com/store/apps/details\?id=[A-Za-z0-9_.]+$', gpu):
        problems.append(f'{slug}: googlePlay pattern: {gpu}')
    if idx < 25:
        if len(rec['screenshots']) < 2:
            problems.append(f'{slug}: first-25 screenshots={len(rec["screenshots"])}')
        for s in rec['screenshots']:
            if not re.match(r'^https://is\d-ssl\.mzstatic\.com/image/thumb/', s):
                problems.append(f'{slug}: screenshot not mzstatic: {s}')
    else:
        if rec['screenshots']:
            problems.append(f'{slug}: screenshots present beyond first 25')
    if rec['logoUrl'] and not re.match(r'^https://is\d?-?ssl?\.?mzstatic\.com/image/thumb/', rec['logoUrl']):
        problems.append(f'{slug}: logo not mzstatic: {rec["logoUrl"]}')
    if rec['logoUrl'] and not re.search(r'/(5[0-9]{2}x5[0-9]{2}bb|392x696bb|512x512bb)\.(png|jpg|jpeg)$', rec['logoUrl']):
        problems.append(f'{slug}: logo size suffix: {rec["logoUrl"]}')
    out.append(rec)

linked = sum(1 for r in out if r['appStore'] or r['googlePlay'])
nulls = sum(1 for r in out if not r['appStore'] and not r['googlePlay'])
print('total:', len(out), 'linked:', linked, 'nulls:', nulls)
print('problems:')
for p in problems:
    print(' -', p)

if not missing and len(out) == len(batch):
    with open(os.path.join(BASE, 'data-site', 'store-links-wave2-a2-result.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('WRITTEN data-site/store-links-wave2-a2-result.json')
