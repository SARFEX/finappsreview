"""Parse Reddit thread HTML (www or old, incl. Wayback snapshots) into TSV.

Output columns: kind, author, date, score, text
"""
import re, html, sys, json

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


rows = []

# shreddit (new UI) style
# post: <shreddit-post ... author="X" ... created-date="..."> ... <div ... class="md">body</div>
posts = re.findall(r'<shreddit-post[^>]*>', s)
for p in posts:
    auth = re.search(r'author="([^"]+)"', p)
    dt = re.search(r'created-date="([^"]+)"', p) or re.search(r'created-timestamp="([^"]+)"', p)
    rows.append(['POST', auth.group(1) if auth else '', dt.group(1)[:10] if dt else '', '', ''])

# old.reddit style: <div class="entry ..."> <p class="tagline"> <a class="author ...>name</a> <time title="..." datetime="...">
# comments: <div class="md"> text
# Use structure: <div class="entry ..."> blocks
entries = re.findall(r'<div class="entry unvoted"([\s\S]*?)(?=<div class="entry unvoted"|<div class="commentarea|<footer|</body>)', s)
if entries:
    for e in entries:
        auth = re.search(r'class="author[^"]*"[^>]*>([^<]+)</a>', e)
        dt = re.search(r'<time[^>]*title="([^"]+)"[^>]*datetime="([^"]+)"', e)
        body = re.search(r'<div class="md">([\s\S]*?)</div>', e)
        score = re.search(r'<span class="score unvoted"[^>]*title="([^"]+)"', e) or \
                re.search(r'<span class="score likes"[^>]*title="([^"]+)"', e)
        rows.append(['COMMENT', auth.group(1) if auth else '',
                     (dt.group(2)[:10] if dt else ''), score.group(1) if score else '',
                     txt(body.group(1)) if body else ''])

# shreddit comments: <shreddit-comment ... author="X" ...> ... <div class="md"> ... 
if not any(r[0] == 'COMMENT' for r in rows):
    for m in re.finditer(r'<shreddit-comment[^>]*author="([^"]+)"[^>]*score="(-?[0-9]+)"[^>]*>', s):
        seg_start = m.end()
        nxt = s.find('</shreddit-comment>', seg_start)
        seg = s[seg_start:nxt if nxt > 0 else seg_start + 20000]
        body = re.search(r'<div[^>]*class="[^"]*\bmd\b[^"]*"[^>]*>([\s\S]*?)</div>', seg)
        dt = m.group(0)
        d = re.search(r'created-date="([^"]+)"', s[max(0, m.start() - 200):m.end() + 400])
        rows.append(['COMMENT', m.group(1), (d.group(1)[:10] if d else ''), m.group(2),
                     txt(body.group(1)) if body else ''])

with open(dst, 'w', encoding='utf-8') as f:
    for r in rows:
        f.write('\t'.join(r).replace('\n', ' ¶ ') + '\n')
print('rows:', len(rows))
