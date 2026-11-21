"""Dump App Store reviews (iTunes RSS JSON) to UTF-8 text:
author, date, rating, title, full verbatim content.
Usage: python pick_appstore.py <in1.json> [in2.json ...] <out.txt>
"""
import json
import sys

out_lines = []
entries = []
for path in sys.argv[1:-1]:
    d = json.load(open(path, encoding='utf-8'))
    for e in d.get('feed', {}).get('entry', []):
        if not isinstance(e, dict):
            continue
        author = e.get('author', {}).get('name', {}).get('label')
        rating = e.get('im:rating', {}).get('label')
        title = e.get('title', {}).get('label')
        content = e.get('content', {}).get('label')
        version = e.get('im:version', {}).get('label')
        updated = e.get('updated', {}).get('label')
        entries.append((updated, author, rating, version, title, content))

entries.sort(key=lambda x: x[0], reverse=True)
for updated, author, rating, version, title, content in entries:
    out_lines.append('--- date=%s | author=%s | rating=%s | ver=%s' % (updated[:10], author, rating, version))
    out_lines.append('TITLE: ' + (title or ''))
    out_lines.append('CONTENT: ' + (content or '').replace('\n', ' '))
    out_lines.append('-' * 80)

out_lines.insert(0, 'total reviews: %d' % len(entries))
open(sys.argv[-1], 'w', encoding='utf-8').write('\n'.join(out_lines))
print('total', len(entries))
