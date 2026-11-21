import json, urllib.request, urllib.parse, sys

APP = 'com.hrblock.AtHome'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
NUM = 150

def fetch(sort=2, token=''):
    inner = [None, None, [2, sort], ['en', 'us'], [APP, 7], [],
             None, None, None, None, None, None, None, None,
             [None, [NUM]], None, None,
             [None, [None, {}, [1, token]], [None, []]]]
    payload = json.dumps([[['UsvDTd', json.dumps(inner), None, 'generic']]])
    qs = urllib.parse.urlencode({
        'rpcids': 'UsvDTd', 'sourcepath': 'store',
        'bl': 'boq_playuiserver_20261111.01_p0',
        'hl': 'en', 'gl': 'us',
        'soc-app': '121', 'soc-platform': '1', 'soc-device': '1',
        '_reqid': '1000',
    })
    url = f'https://play.google.com/_/PlayStoreUi/data/batchexecute?{qs}'
    data = urllib.parse.urlencode({'f.req': payload}).encode()
    req = urllib.request.Request(url, data=data, headers={
        'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8',
        'User-Agent': UA,
        'Origin': 'https://play.google.com',
        'Referer': f'https://play.google.com/store/apps/details?id={APP}&hl=en&gl=us',
    })
    body = urllib.request.urlopen(req, timeout=40).read().decode('utf-8', errors='ignore')
    return body

body = fetch()
best = None
for ln in body.split('\n'):
    s = ln.strip()
    if len(s) > 5000 and s.startswith('['):
        best = s
        break
print('got payload:', bool(best), file=sys.stderr)
if best:
    open('D:/Projects/finance-apps-directory/.tmp-hrb/fetch/gp_rpc.json', 'w', encoding='utf-8').write(best)
    # quick peek: find review-like texts
    import re
    j = json.loads(best)
    texts = []
    def rec(n):
        if isinstance(n, list):
            for c in n:
                if isinstance(c, str) and len(c) > 120 and re.search(r'[.!?] ', c):
                    texts.append(c)
                else:
                    rec(c)
    rec(j)
    print('texts:', len(texts), file=sys.stderr)
    for t in texts[:10]:
        print('---')
        print(t[:300].replace('\n', ' '))
else:
    print(body[:400], file=sys.stderr)
