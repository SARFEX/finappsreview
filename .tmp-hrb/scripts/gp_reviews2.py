import re, json, datetime

h = open('D:/Projects/finance-apps-directory/.tmp-hrb/fetch/gp_hrb.html', encoding='utf-8', errors='ignore').read()
blocks = re.findall(r"AF_initDataCallback\((.*?)\);", h, re.S)
b = blocks[8]
m = re.search(r"data:(\[.*\]), sideChannel", b, re.S) or re.search(r"data:(\[.*\]),sideChannel", b, re.S)
data = json.loads(m.group(1))
reviews = data[0]
print('total reviews in block:', len(reviews))
for i, r in enumerate(reviews):
    ts = r[5][0] if isinstance(r[5], list) and r[5] else None
    d = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime('%Y-%m-%d') if ts else '?'
    ver = r[10] if len(r) > 10 else None
    author = r[1][0] if isinstance(r[1], list) and r[1] else '?'
    rating = r[2]
    reply = bool(isinstance(r[7], list) and r[7])
    print('=' * 100)
    print(f'#{i} AUTHOR: {author!r} | RATING: {rating!r} | DATE: {d} | ver: {ver!r} | helpful: {r[6]!r} | devreply: {reply}')
    print('TEXT:', r[4])
