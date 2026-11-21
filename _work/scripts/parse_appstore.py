"""Parse App Store page review cards into TSV (author, date, rating, body)."""
import re, html, sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8', errors='ignore').read()

# Reviews live in <div class="content svelte-1b79zq6"> cards inside the ratings section.
# Split on time tags to keep alignment.
cards = re.split(r'<time class="date svelte-1b79zq6" datetime="', s)


def txt(x):
    x = re.sub(r'<!--[^>]*-->', '', x)
    x = re.sub(r'<br\s*/?>', '\n', x)
    x = re.sub(r'<[^>]+>', '', x)
    x = html.unescape(x)
    x = re.sub(r'[ \t]+', ' ', x)
    x = re.sub(r'\n\s*\n+', '\n', x)
    return x.strip()


rows = []
for c in cards[1:]:
    dt = c[:c.find('"')] if '"' in c else ''
    auth = re.search(r'<span class="author[^"]*">([^<]+)</span>', c)
    rate = re.search(r'aria-label="Rated ([0-9](?:\.[0-9])?) out of 5', c) or \
           re.search(r'class="star-rating[^\"]*"[^>]*aria-label="([0-9]) stars?"', c) or \
           re.search(r'<svg[^>]*aria-label="([0-9](?:\.[0-9])?) stars?"', c)
    body = re.search(r'<p data-testid="truncate-text"[^>]*>([\s\S]*?)</p>', c)
    rows.append([
        txt(auth.group(1)) if auth else '',
        dt[:10],
        rate.group(1) if rate else '',
        txt(body.group(1)) if body else '',
    ])

with open(dst, 'w', encoding='utf-8') as f:
    for r in rows:
        f.write('\t'.join(r).replace('\n', ' ¶ ') + '\n')
print('rows:', len(rows), '| with body:', sum(1 for r in rows if r[3]))
