import re, sys, html
sys.stdout.reconfigure(encoding='utf-8')
raw = open(sys.argv[1], encoding='utf-8', errors='replace').read()
blocks = raw.split('class="sumo-comment-container')
for b in blocks[1:]:
    b = html.unescape(b)
    cid = re.search(r'id="(\d+)"', b)
    name = re.search(r'<h3 class="h5 sumo-name[^"]*">\s*(?:<!--[^>]*-->)?\s*([A-Za-z0-9 ._-]{1,60}?)\s*</h3>', b, re.S)
    date = re.search(r'<span class="sumo-date">([^<]+)</span>', b)
    taco = re.search(r'as-taco-([0-9]+)\.svg', b)
    txt = re.search(r'<div class="sumo-comment-text">(.*?)</div>', b, re.S)
    body = ''
    if txt:
        body = re.sub(r'<[^>]+>', ' ', txt.group(1))
        body = re.sub(r'\s+', ' ', body).strip()
    print(f'=== id={cid.group(1) if cid else "?"} | author={name.group(1) if name else "?"} | date={date.group(1) if date else "?"} | tacos={taco.group(1) if taco else "?"}')
    print('BODY:', body[:900])
    print()
