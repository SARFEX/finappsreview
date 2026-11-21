import re, sys, html
sys.stdout.reconfigure(encoding='utf-8')
raw = open(sys.argv[1], encoding='utf-8', errors='replace').read()
blocks = raw.split('class="comment-row')
for n, b in enumerate(blocks[1:], 1):
    b = html.unescape(b)
    seg = b[:3000]
    # author candidates
    names = re.findall(r'class="[^"]*(?:name|author|user)[^"]*"[^>]*>\s*<[^>]*>([^<]{2,40})<', seg)
    if not names:
        names = re.findall(r'<a[^>]*class="[^"]*d-flex[^"]*"[^>]*>([^<]{2,40})</a>', seg)
    # avatar alt?
    av = re.findall(r'alt="([^"]{2,40})"', seg)
    m = re.search(r'(\w+ \d{1,2}, \d{4})', seg)
    date = m.group(1) if m else '?'
    stars = re.findall(r'stars"[\s/]*[^>]*>', seg)
    print(f'--- block {n}: date={date} names={names[:3]} av={av[:3]}')
