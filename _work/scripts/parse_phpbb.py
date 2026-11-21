"""Parse phpBB thread HTML (Bogleheads) into TSV: author, date, post text."""
import re, html, sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8', errors='ignore').read()
s = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', s)


def txt(x):
    x = re.sub(r'<!--[\s\S]*?-->', '', x)
    x = re.sub(r'<br\s*/?>', '\n', x)
    x = re.sub(r'</p>', '\n', x)
    x = re.sub(r'<[^>]+>', '', x)
    x = html.unescape(x)
    x = re.sub(r'[ \t]+', ' ', x)
    x = re.sub(r'\n\s*\n+', '\n', x)
    return x.strip()


posts = re.findall(r'<div class="postbody">([\s\S]*?)(?=<div class="postbody">|$)', s)
rows = []
for p in posts:
    auth = re.search(r'class="username[^"]*"[^>]*>([^<]+)</a>', p) or \
           re.search(r'class="avatar"[^>]*>[\s\S]{0,300}?<dt>([^<]+)</dt>', p)
    dt = re.search(r'(?:Posted|joined):?\s*(?:</?[^>]+>)*([^<]{4,30})<', p)
    if not dt:
        dt = re.search(r'<div class="responsive-hide">([\s\S]*?)</div>', p)
    body = re.search(r'<div class="content">([\s\S]*?)</div>', p)
    rows.append([
        txt(auth.group(1)) if auth else '',
        txt(dt.group(1)) if dt else '',
        txt(body.group(1)) if body else '',
    ])

with open(dst, 'w', encoding='utf-8') as f:
    for r in rows:
        f.write('\t'.join(r).replace('\n', ' ¶ ') + '\n')
print('posts:', len(rows), 'with body:', sum(1 for r in rows if r[2]))
