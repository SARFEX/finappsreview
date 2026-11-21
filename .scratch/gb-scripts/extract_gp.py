"""Extract structured reviews (author, rating, date, version, text) from Google Play HTML.
Usage: python extract_gp.py <gp.html> <out.txt>
"""
import json
import re
import sys
from datetime import datetime, timezone
import html as html_mod


def strip_html(t):
    t = re.sub(r'<br\s*/?>', '\n', t)
    t = re.sub(r'<[^>]+>', '', t)
    return html_mod.unescape(t).strip()


doc = open(sys.argv[1], encoding='utf-8', errors='replace').read()
blocks = re.findall(r"AF_initDataCallback\((.*?)\);", doc, re.S)
parsed = []
for b in blocks:
    m = re.search(r"data:(\[.*\]), sideChannel", b, re.S) or re.search(r"data:(\[.*\])", b, re.S)
    if m:
        try:
            parsed.append(json.loads(m.group(1)))
        except Exception:
            pass

reviews = {}
def find_nodes(obj):
    if isinstance(obj, list):
        if (len(obj) >= 6 and isinstance(obj[0], str) and len(obj[0]) >= 8
                and isinstance(obj[1], list) and obj[1] and isinstance(obj[1][0], str)
                and isinstance(obj[2], int) and 1 <= obj[2] <= 5
                and isinstance(obj[4], str) and len(obj[4]) > 40
                and isinstance(obj[5], list) and obj[5] and isinstance(obj[5][0], int)
                and obj[5][0] > 1000000000):
            rid = obj[0]
            author = obj[1][0]
            rating = obj[2]
            text = strip_html(obj[4])
            ts = obj[5][0]
            version = None
            for x in obj:
                if isinstance(x, str) and re.match(r'^\d+\.\d+', x) and not x.startswith('http'):
                    version = x
                    break
            date = datetime.fromtimestamp(ts, tz=timezone.utc).strftime('%Y-%m-%d')
            if rid not in reviews:
                reviews[rid] = dict(author=author, rating=rating, date=date, version=version, text=text)
        for v in obj:
            find_nodes(v)

for data in parsed:
    find_nodes(data)

lines = ['total: %d' % len(reviews), '=' * 80]
for r in reviews.values():
    lines.append('--- author=%s | rating=%s | date=%s | ver=%s' % (r['author'], r['rating'], r['date'], r['version']))
    lines.append(r['text'].replace('\n', ' '))
    lines.append('-' * 80)

open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(lines))
print('reviews:', len(reviews))
