import json, urllib.request, urllib.parse, sys

APP = 'com.hrblock.AtHome'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'

def fetch(sort, token=None):
    inner = [None, None, [2, sort], ['en', 'us'], [APP, 7], []]
    if token:
        inner[4] = [APP, 7, token, 100]
    payload = json.dumps([[['UsvDTd', json.dumps(inner), None, 'generic']]])
    qs = urllib.parse.urlencode({
        'rpcids': 'UsvDTd',
        'sourcepath': 'store',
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
        'X-Goog-Api-Key': 'AIzaSyDgh3O96g6R Law'.replace(' Law', ''),
    })
    body = urllib.request.urlopen(req, timeout=40).read().decode('utf-8', errors='ignore')
    return body

for sort in (2, 3, 1):
    b = fetch(sort)
    data_line = None
    for ln in b.split('\n'):
        s = ln.strip()
        if len(s) > 5000 and s.startswith('[[') or (len(s) > 5000 and s.startswith('[')):
            data_line = s
            break
    print('sort', sort, 'dataline', 'YES len %d' % len(data_line) if data_line else 'NONE', file=sys.stderr)
    if data_line:
        open('D:/Projects/finance-apps-directory/.tmp-hrb/fetch/gp_rpc_sort%d.json' % sort, 'w', encoding='utf-8').write(data_line)
        break
    else:
        print(b[:300], file=sys.stderr)
