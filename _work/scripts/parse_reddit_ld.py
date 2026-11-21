"""Recursively extract comments (author, date, upvotes, text) from Reddit QAPage JSON-LD."""
import re, json, sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8', errors='ignore').read()
blocks = re.findall(r'<script[^>]*application/ld\+json[^>]*>([\s\S]*?)</script>', s)
rows = []


def add_answer(a):
    if not isinstance(a, dict):
        return
    aut = (a.get('author') or {})
    name = aut.get('name', '') if isinstance(aut, dict) else ''
    dt = str(a.get('dateCreated', ''))[:10]
    up = a.get('upvoteCount', '')
    txt = a.get('text', '')
    if txt:
        rows.append((name, dt, str(up), txt))
    for c in a.get('comment', []) or []:
        add_answer(c)


for L in blocks:
    try:
        d = json.loads(L)
    except Exception:
        continue
    items = d if isinstance(d, list) else [d]
    for x in items:
        if not isinstance(x, dict) or x.get('@type') != 'QAPage':
            continue
        q = x['mainEntity']
        add_answer(q.get('acceptedAnswer'))
        sa = q.get('suggestedAnswer')
        if isinstance(sa, list):
            for a in sa:
                add_answer(a)
        elif isinstance(sa, dict):
            add_answer(sa)
        for c in q.get('comment', []) or []:
            add_answer(c)

seen = set()
with open(dst, 'w', encoding='utf-8') as f:
    for r in rows:
        key = r[3][:80]
        if key in seen:
            continue
        seen.add(key)
        f.write('\t'.join(r).replace('\n', ' ¶ ') + '\n')
print('rows:', len(rows), 'unique:', len(seen))
