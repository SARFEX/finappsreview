"""Author-quote pairing check.
For each record: locate the first strict 8-word match position in the page,
find the last author marker before it (reddit: author="..." attribute or
class="author">name</a> link; g2: nearest preceding reviewer-name text), and
report whether it equals the record author. Also print raw-HTML context.
"""
import json, re, sys, html

def norm(s):
    s = (s.replace('\u2019', "'").replace('\u2018', "'")
          .replace('\u201c', '"').replace('\u201d', '"')
          .replace('\u2013', '-').replace('\u2014', '-')
          .replace('\u00a0', ' ').replace('\u200b', ''))
    s = s.lower()
    s = re.sub(r'\s+', ' ', s)
    return s.strip()

def html_to_text_keeppos(raw):
    # replace tags/entities with spaces WITHOUT changing offsets (1:1 mapping)
    out = list(raw)
    for m in re.finditer(r'(?is)<(script|style|template|noscript)\b[^>]*>.*?</\1\s*>', raw):
        for i in range(m.start(), m.end()):
            if out[i] != '\n':
                out[i] = ' '
    s = ''.join(out)
    tags = list(re.finditer(r'(?s)<[^>]+>', s))
    text_chars = list(s)
    for m in tags:
        for i in range(m.start(), m.end()):
            text_chars[i] = ' '
    text = ''.join(text_chars)
    # entity unescape preserving length roughly: build text with per-char map
    # simpler: unescape and rebuild a map via segments
    final = []
    idx_map = [0] * len(text)
    pos = 0
    for m in re.finditer(r'(?s)&[a-zA-Z#0-9]+;', text):
        final.append(text[pos:m.start()])
        for i in range(pos, m.start()):
            idx_map[i] = len(''.join(final)) - (m.start() - pos)
        # entity -> decoded char(s)
        dec = html.unescape(m.group(0))
        final.append(dec)
        for i in range(m.start(), m.end()):
            idx_map[i] = None  # handled below
        pos = m.end()
    # this exact-length mapping is error-prone; instead use a simpler approach:
    # work directly on raw html for markers, and use page text only for locating quotes
    return None

records = json.load(open(sys.argv[1], encoding='utf-8'))
mapping = json.load(open(sys.argv[2], encoding='utf-8'))

AUTHOR_ATTR = re.compile(r'''author="([^"]{1,40})"''')
AUTHOR_LINK = re.compile(r'class="author[^"]*"[^>]*>([^<]{1,40})</a>')
USER_LINK = re.compile(r'href="[^"]*/user/([A-Za-z0-9_-]{1,40})/')

for rec in records:
    url = rec['url']
    path = mapping[url]
    raw = open(path, encoding='utf-8', errors='replace').read()
    # mask script/style/template/noscript content (length-preserving) so that
    # quote matches land in the rendered DOM, not in embedded JSON payloads
    masked = list(raw)
    for m in re.finditer(r'(?is)<(script|style|template|noscript)\b[^>]*>.*?</\1\s*>', raw):
        for i in range(m.start(), m.end()):
            if masked[i] != '\n':
                masked[i] = ' '
    masked = ''.join(masked)
    # normalize raw but keep 1:1 char positions
    normed = list(masked)
    for i, ch in enumerate(masked):
        c = ch
        if c in '\u2019\u2018':
            c = "'"
        elif c in '\u201c\u201d':
            c = '"'
        elif c in '\u2013\u2014':
            c = '-'
        elif c == '\u00a0':
            c = ' '
        normed[i] = c.lower() if c.isalpha() else c
    normed = ''.join(normed)
    # strip tags in a length-preserving way (replace each tag char with space)
    tag_spans = [(m.start(), m.end()) for m in re.finditer(r'(?s)<[^>]+>', normed)]
    buf = list(normed)
    for a, b in tag_spans:
        for i in range(a, b):
            buf[i] = ' '
    text_np = ''.join(buf)

    # collapse whitespace with a source-index mapping array
    out_chars = []
    out_pos_of_src = []  # for each output char, source index
    last_was_space = False
    for i, ch in enumerate(text_np):
        if ch in ' \t\r\n\f\v':
            if last_was_space:
                continue  # skipped char: no output char, no mapping entry
            out_chars.append(' ')
            out_pos_of_src.append(i)
            last_was_space = True
        else:
            out_chars.append(ch)
            out_pos_of_src.append(i)
            last_was_space = False
    text = ''.join(out_chars)

    q = norm(rec['quote'])
    words = q.split()
    match_src = None
    matched = None
    for i in range(len(words) - 7):
        win = ' '.join(words[i:i+8])
        p = text.find(win)
        if p >= 0:
            matched = win
            match_src = out_pos_of_src[p]
            break
    print('=' * 100)
    print(f"author={rec['author']!r} platform={rec.get('platform')} page={path.split('/')[-1]}")
    if match_src is None:
        print("no match (should have been caught by verify.py)")
        continue
    # last author marker before match in masked html (scripts excluded)
    markers = []
    for m in AUTHOR_ATTR.finditer(masked):
        markers.append((m.start(), m.group(1)))
    for m in AUTHOR_LINK.finditer(masked):
        markers.append((m.start(), m.group(1)))
    for m in USER_LINK.finditer(masked):
        markers.append((m.start(), m.group(1)))
    markers.sort()
    before = [x for x in markers if x[0] < match_src]
    last = before[-1] if before else None
    expected = rec['author'].lower()
    pair_ok = last is not None and last[1].lower() == expected
    print(f"matched window: {matched!r}")
    print(f"last author marker before match: {last}  -> pairing {'OK' if pair_ok else 'MISMATCH'}")
    ctx_a, ctx_b = max(0, match_src - 350), min(len(raw), match_src + 250)
    ctx = raw[ctx_a:ctx_b]
    ctx = re.sub(r'(?s)<[^>]+>', ' | ', ctx)
    ctx = re.sub(r'\s+', ' ', html.unescape(ctx))
    print(f"context: ...{ctx[:600]}...")
