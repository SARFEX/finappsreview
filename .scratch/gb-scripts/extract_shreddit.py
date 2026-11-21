"""Extract comments mentioning Goodbudget from new-reddit (shreddit) wayback HTML,
which embeds JSON-LD Comment objects. Usage: python extract_shreddit.py <in.html> <out.txt>
"""
import json
import re
import sys


def find_comments(obj, out):
    if isinstance(obj, dict):
        if obj.get('@type') == 'Comment':
            out.append(obj)
        for v in obj.values():
            find_comments(v, out)
    elif isinstance(obj, list):
        for v in obj:
            find_comments(v, out)


def extract(path_in: str, path_out: str):
    doc = open(path_in, encoding='utf-8', errors='replace').read()
    # extract JSON-LD script blocks
    blocks = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', doc, re.S)
    comments = []
    for b in blocks:
        try:
            data = json.loads(b)
        except Exception:
            # try trimming to last closing brace
            try:
                data = json.loads(b[: b.rfind('}') + 1])
            except Exception:
                continue
        find_comments(data, comments)

    out = ['PAGE: ' + (re.search(r'<title>(.*?)</title>', doc, re.S).group(1) if re.search(r'<title>', doc) else ''),
           'comments found: %d' % len(comments), '=' * 80]
    for c in comments:
        text = c.get('text') or ''
        low = text.lower()
        if 'goodbudget' in low or 'good budget' in low:
            author = (c.get('author') or {}).get('name')
            out.append('--- author=%s | date=%s | id=%s' % (author, c.get('dateCreated'), c.get('identifier')))
            out.append(text)
            out.append('-' * 80)
    open(path_out, 'w', encoding='utf-8').write('\n'.join(out))
    print('written', path_out, '| jsonld comments:', len(comments))


if __name__ == '__main__':
    extract(sys.argv[1], sys.argv[2])
