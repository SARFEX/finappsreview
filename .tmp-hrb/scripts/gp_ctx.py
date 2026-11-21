import re, html as H

h = open('D:/Projects/finance-apps-directory/.tmp-hrb/fetch/gp_hrb.html', encoding='utf-8', errors='ignore').read()
# find raw JSON-escaped review texts (long sentences mentioning tax/refund/app)
pat = re.compile(r'"((?:[^"\\]|\\.){120,1500})"')
seen = set()
hits = []
for m in pat.finditer(h):
    s = m.group(1)
    t = s.replace('\\u0026', '&').replace('&amp;', '&').replace('\\n', ' ')
    low = t.lower()
    if len(t) < 120:
        continue
    if not re.search(r'[.!?] ', t):
        continue
    bad = ('svg', 'javascript', 'cookie', 'mailto:', 'hrbmobiletaxes@', 'function', 'window.', '<div', 'background-image')
    if any(b in low for b in bad):
        continue
    if not any(k in low for k in ('tax', 'refund', 'app', 'file', 'h&r', 'emerald')):
        continue
    if 'thank you' in low[:25] and 'feedback' in low[:40]:
        continue  # developer replies start with thanks; skip early ones
    if s in seen:
        continue
    seen.add(s)
    hits.append((m.start(), t))

for pos, t in hits[:14]:
    ctx = h[max(0, pos-1000):pos+200]
    dates = re.findall(r'\d{4}-\d{2}-\d{2}', ctx)
    names = re.findall(r'"(?:[^"\\]|\\.){3,40}"', ctx)
    print('=' * 100)
    print('TEXT:', t[:700].replace('\n', ' '))
    print('DATES-Nearby:', dates[-2:])
    print('NAMES-Nearby:', [n for n in names[-8:]])
    # rating guess: look for "star" aria or numeric arrays
    stars = re.findall(r'",(\d),\[', ctx) + re.findall(r',\[(\d),', ctx)
    print('RATING-Guess:', stars[-6:])
