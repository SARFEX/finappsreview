import re

h = open('D:/Projects/finance-apps-directory/.tmp-hrb/fetch/gp_hrb.html', encoding='utf-8', errors='ignore').read()
pat = re.compile(r'"((?:[^"\\]|\\.){30,2000})"')
strs = pat.findall(h)
n = 0
for s in strs:
    t = s.replace('\\u003c', '<').replace('\\n', ' ')
    low = t.lower()
    if ('refund' in low or 'tax' in low or 'e-file' in low) and re.search(r'[.!?]', t) and len(t) > 80 \
            and not t.startswith(('data:', '/', 'M')) and 'svg' not in low and 'href' not in low \
            and 'javascript' not in low and 'cookie' not in low:
        n += 1
        print('---')
        print(t[:280])
        if n > 25:
            break
print('count', n)
