"""Parse Trustpilot review cards from a (Wayback) HTML page into TSV."""
import re, html, sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8', errors='ignore').read()
s = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', s)


def txt(x):
    x = re.sub(r'<br\s*/?>', '\n', x)
    x = re.sub(r'<[^>]+>', ' ', x)
    x = html.unescape(x)
    x = re.sub(r'[ \t]+', ' ', x)
    x = re.sub(r'\n\s*\n+', '\n', x)
    return x.strip()


arts = re.findall(r'<article[\s\S]*?</article>', s)
rows = []
for a in arts:
    name = None
    m = re.search(r'aria-label="Info for ([^"]+)"', a)
    if m:
        name = html.unescape(m.group(1)).strip()
    if not name:
        m = re.search(r'consumer-screen-name__name[^>]*>([^<]+)<', a)
        if m:
            name = html.unescape(m.group(1)).strip()
    dt = re.search(r'datetime="([^"]+)"', a)
    rate = re.search(r'img alt="([0-9](?:\.[0-9])?) star', a) or \
           re.search(r'Rated ([0-9](?:\.[0-9])?) out of 5', a) or \
           re.search(r'data-rating="([0-9])"', a) or \
           re.search(r'star-rating[^>]*aria-label="([0-9]) star', a)
    body = None
    for pat in (r'<p[^>]*class="[^"]*paper_styles[^"]*"[^>]*>([\s\S]*?)</p>',
                r'class="review-content__body[^"]*"[^>]*>([\s\S]*?)</div>',
                r'<p[^>]*>([\s\S]{40,}?)</p>'):
        m = re.search(pat, a)
        if m:
            body = txt(m.group(1))
            if len(body) >= 30:
                break
    rows.append([name or '', dt.group(1) if dt else '', rate.group(1) if rate else '', body or ''])

with open(dst, 'w', encoding='utf-8') as f:
    for r in rows:
        f.write('\t'.join(r).replace('\n', ' ¶ ') + '\n')
print('articles:', len(arts), 'rows:', len(rows))
