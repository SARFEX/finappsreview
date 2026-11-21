import re, sys, html
sys.stdout.reconfigure(encoding='utf-8')
raw = open(sys.argv[1], encoding='utf-8', errors='replace').read()
# find comment-row blocks
blocks = raw.split('class="comment-row')
for b in blocks[1:]:
    b = html.unescape(b)
    # author
    m = re.search(r'class="[^"]*reviewer-name[^"]*"([^>]*)>([^<]+)', b)
    author = m.group(2).strip() if m else '?'
    # date
    m = re.search(r'(\w+ \d{1,2}, \d{4})', b)
    date = m.group(1) if m else '?'
    # star rating
    m = re.search(r'([0-9.]+)\s*star', b, re.I)
    rating = m.group(1) if m else '?'
    # title
    m = re.search(r'class="[^"]*review-title[^"]*"[^>]*>([^<]+)', b)
    title = m.group(1).strip() if m else ''
    # body: take largest <p>
    paras = re.findall(r'<p[^>]*>(.*?)</p>', b, re.S)
    body = ''
    if paras:
        body = max(paras, key=len)
        body = re.sub(r'<[^>]+>', '', body).strip()
    print(f'=== author={author} | date={date} | rating={rating}')
    print('TITLE:', title)
    print('BODY:', body[:800])
    print()
