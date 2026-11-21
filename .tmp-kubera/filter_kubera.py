import json, glob, sys, datetime, re

FIX = {'Т': "'", 'У': '"', 'Ф': '"', 'И': 'i', 'Д': '-', 'В': 'v', 'Щ': 'sh', 'З': 'z', 'Р': 'p'}

def ts(u):
    if not u:
        return '?'
    return datetime.datetime.fromtimestamp(int(u), datetime.timezone.utc).strftime('%Y-%m-%d')

def clean(s):
    if not s:
        return ''
    for k, v in FIX.items():
        s = s.replace(k, v)
    return s

for f in sorted(glob.glob('as_*.json')):
    if f == 'as_pf_post.json':
        continue
    d = json.load(open(f, encoding='utf-8'))['data']
    # dedupe by body
    seen = set()
    print('##### FILE:', f, '| n:', len(d))
    for c in d:
        b = c.get('body') or ''
        if b in ('[removed]', '[deleted]') or not b.strip():
            continue
        key = (c.get('author'), b[:80])
        if key in seen:
            continue
        seen.add(key)
        low = b.lower()
        if 'kubera' not in low:
            continue
        print('AUTHOR:', c.get('author'), '| DATE:', ts(c.get('created_utc')), '| SCORE:', c.get('score'))
        print('BODY:', clean(b).replace('\n', ' ')[:800])
        print('---')
