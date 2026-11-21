import re, json, datetime

h = open('D:/Projects/finance-apps-directory/.tmp-hrb/fetch/gp_hrb.html', encoding='utf-8', errors='ignore').read()
blocks = re.findall(r"AF_initDataCallback\((.*?)\);", h, re.S)
b = blocks[8]
m = re.search(r"data:(\[.*\]), sideChannel", b, re.S) or re.search(r"data:(\[.*\]),sideChannel", b, re.S)
data = json.loads(m.group(1))
reviews = data[0]
print('total reviews in block:', len(reviews))
for r in reviews:
    ts = r[5][0] if isinstance(r[5], list) else None
    d = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime('%Y-%m-%d') if ts else '?'
    print('=' * 100)
    print(f'AUTHOR: {r[1][0]!r} | field2={r[2]!r} | field9rating={r[9][3][1] if r[9] and len(r[9])>3 else None!r} | DATE: {d} | ver: {r[10]!r} | helpful: {r[6]!r}')
    print('TEXT:', r[4])
