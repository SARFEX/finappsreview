import json, re, urllib.request, urllib.parse, sys, http.cookiejar

APP = 'com.hrblock.AtHome'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
NUM = 100

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [('User-Agent', UA), ('Accept-Language', 'en-US,en;q=0.9')]

page = op.open(f'https://play.google.com/store/apps/details?id={APP}&hl=en&gl=us', timeout=40).read().decode('utf-8', errors='ignore')
sid = re.search(r'"f.sid":\s*"(-?\d+)"', page) or re.search(r'f.sid\\x22:\\x22(-?\d+)', page) or re.search(r'f.sid\\x22: (-?\d+)', page)
bl = re.search(r'"bl":"([^"]+)"', page) or re.search(r'bl\\x22:\\x22([^\\]+?)\\x22', page)
print('f.sid:', sid.group(1) if sid else None, file=sys.stderr)
print('bl:', bl.group(1) if bl else None, file=sys.stderr)

sort = 2
token = ''
for page_i in range(2):
    inner = [None, None, [2, sort], ['en', 'us'], [APP, 7], [],
             None, None, None, None, None, None, None, None,
             [None, [NUM]], None, None,
             [None, [None, {}, [1, token]], [None, []]]]
    payload = json.dumps([[['UsvDTd', json.dumps(inner), None, 'generic']]])
    params = {'rpcids': 'UsvDTd', 'sourcepath': 'store', 'f.sid': sid.group(1) if sid else '-1',
              'bl': bl.group(1) if bl else 'boq_playuiserver_20261111.01_p0',
              'hl': 'en', 'gl': 'us', 'soc-app': '121', 'soc-platform': '1', 'soc-device': '1', '_reqid': str(1000+page_i)}
    url = f'https://play.google.com/_/PlayStoreUi/data/batchexecute?{urllib.parse.urlencode(params)}'
    data = urllib.parse.urlencode({'f.req': payload}).encode()
    req = urllib.request.Request(url, data=data, headers={
        'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8',
        'Origin': 'https://play.google.com',
        'Referer': f'https://play.google.com/store/apps/details?id={APP}&hl=en&gl=us'})
    body = op.open(req, timeout=40).read().decode('utf-8', errors='ignore')
    best = None
    for ln in body.split('\n'):
        s = ln.strip()
        if len(s) > 5000 and s.startswith('['):
            best = s
            break
    print('page', page_i, 'payload:', bool(best), file=sys.stderr)
    if best:
        open(f'D:/Projects/finance-apps-directory/.tmp-hrb/fetch/gp_rpc_{page_i}.json', 'w', encoding='utf-8').write(best)
        # try to pull token for next page
        j = json.loads(best)
        toks = []
        def rec(n):
            if isinstance(n, str) and len(n) > 80 and n.startswith('~'):
                toks.append(n)
            if isinstance(n, list):
                for c in n: rec(c)
        rec(j)
        print('tokens found:', len(toks), file=sys.stderr)
        token = toks[0] if toks else ''
        if not token: break
    else:
        print(body[:400], file=sys.stderr)
        break
