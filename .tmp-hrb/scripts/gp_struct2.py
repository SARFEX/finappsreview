import re

h = open('D:/Projects/finance-apps-directory/.tmp-hrb/fetch/gp_hrb.html', encoding='utf-8', errors='ignore').read()
blocks = re.findall(r"AF_initDataCallback\((.*?)\);", h, re.S)
print('blocks:', len(blocks))
for i, b in enumerate(blocks):
    key = re.search(r"key:\s*'([^']+)'", b)
    k = key.group(1) if key else '?'
    has = [w for w in ('Awful. I usually file', 'Cassandra Riemer', 'Steven Droddy', 'BEST and EASIEST') if w in b]
    print(i, k, len(b), has)
    if i == 0:
        print(b[:300])
