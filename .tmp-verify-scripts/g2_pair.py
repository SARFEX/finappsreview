"""G2 reviewer-name pairing: print DOM-text windows after each reviewer name
occurrence so the review card structure (name -> review text) can be verified."""
import re, sys, html

path = sys.argv[1]
raw = open(path, encoding='utf-8', errors='replace').read()

masked = list(raw)
for m in re.finditer(r'(?is)<(script|style|template|noscript)\b[^>]*>.*?</\1\s*>', raw):
    for i in range(m.start(), m.end()):
        if masked[i] != '\n':
            masked[i] = ' '
masked = ''.join(masked)

# tags -> spaces, entities decoded (length may change here; ok for display)
text = re.sub(r'(?s)<[^>]+>', ' ', masked)
text = html.unescape(text)
text = re.sub(r'\s+', ' ', text)

for name in sys.argv[2:]:
    print('=' * 100)
    occ = [m.start() for m in re.finditer(re.escape(name), text, re.I)]
    print(f"name {name!r}: {len(occ)} occurrence(s) at {occ}")
    for p in occ[:4]:
        seg = text[max(0, p-250):p+900]
        print('-' * 80)
        print(seg)
