import re, sys

files = ['multiuser.txt','cashflow.txt','billreminder.txt','ai.txt','retirement.txt','creditscore.txt']
pat = re.compile(r'[^.!?]*\b(the best|are the best|is the best|the most|largest|leading|leader|strongest|deepest|widest|go-to|fastest|highest|pioneer|pioneering)\b[^.!?]*[.!?]', re.I)
out = open('super_contexts.txt','w',encoding='utf-8')
for f in files:
    out.write('='*30 + ' ' + f + '\n')
    txt = open(f, encoding='utf-8').read().replace('\n',' ')
    for m in pat.finditer(txt):
        s = m.group(0).strip()
        if len(s) > 420: s = s[:420] + '…'
        out.write('- ' + s + '\n')
    out.write('\n')
out.close()

# codepoint check for the billreminder meta description
raw = open('../site/dist/top/top-best-bill-reminder-apps/index.html', encoding='utf-8', errors='replace').read()
m = re.search(r'<meta name="description" content="(.*?)"', raw, re.S)
d = m.group(1)
out = open('meta_codepoints.txt','w',encoding='utf-8')
out.write('meta description: ' + d + '\n\n')
for i,ch in enumerate(d):
    if ord(ch) > 127:
        out.write(f'pos {i}: U+{ord(ch):04X} {ch!r}\n')
out.close()
print('done')
