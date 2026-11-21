import re, sys

h = open('D:/Projects/finance-apps-directory/.tmp-hrb/fetch/gp_hrb.html', encoding='utf-8', errors='ignore').read()

strs = re.findall(r'"((?:[^"\\]|\\.){30,1200})"', h)

def unesc(s):
    s = s.replace('\\\\', '\x00').replace('\\"', '"').replace('\\n', '\n').replace('\x00', '\\')
    return s

cands = []
for s in strs:
    t = unesc(s)
    if 'http' in t[:25]:
        continue
    if len(t) >= 60 and re.search(r'[.!?]', t) and not re.search(r'[{}<>]|function|window\.|css|font|play\.google', t):
        cands.append(t)

seen = set(); uniq = []
for t in cands:
    if t not in seen:
        seen.add(t); uniq.append(t)
print('candidate strings:', len(uniq), file=sys.stderr)
for t in uniq[:70]:
    print('---')
    print(t[:420].replace('\n', ' '))
