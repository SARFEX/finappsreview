"""Page through Google Play reviews RPC; dump full node for a hit; report authors of interest."""
import json
import re
import sys
import urllib.request
import urllib.parse

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

APP = 'com.activehours'
BASE = 'https://play.google.com/_/PlayStoreUi/data/batchexecute?rpcids=UsvDTd&hl=en&gl=us'
HEADERS = {'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8',
           'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'}

def parse_batch(text):
    start = text.find('[')
    outer = json.loads(text[start:])
    inner = json.loads(outer[0][2])
    token = outer[0][1] if len(outer) > 1 and outer[0][1] else None
    # token sometimes sits elsewhere; search serialized payload for it
    if token is None:
        m = re.search(r'\[\["wrb\.fr","UsvDTd",".*?",null,null,null,"([^"]+)"', text, re.S)
        token = m.group(1) if m else None
    reviews = []
    def walk(node):
        if isinstance(node, list):
            if len(node) >= 5 and isinstance(node[1], list) and isinstance(node[1][0], str) \
               and isinstance(node[4], str) and len(node[4]) > 20 and isinstance(node[2], int):
                reviews.append(node)
            for ch in node:
                walk(ch)
    walk(inner)
    return reviews, token

def fetch(sort, count, token, page_token_style):
    if token:
        req = f'[null,null,[2,{sort},[{count},null,null],null,[]],[{json.dumps(APP)},7],null,null,null,null,null,{json.dumps(token)}]'
    else:
        req = f'[null,null,[2,{sort},[{count},null,null],null,[]],[{json.dumps(APP)},7]]'
    body = 'f.req=' + urllib.parse.quote('[[["UsvDTd",' + json.dumps(req) + ',null,"audit1"]]]')
    r = urllib.request.Request(BASE, data=body.encode(), headers=HEADERS)
    with urllib.request.urlopen(r, timeout=60) as resp:
        return resp.read().decode('utf-8', errors='ignore')

def toks(q):
    return re.sub(r"[^\w$'’]+", ' ', q.lower()).split()

quotes = {
 'rec17 aaron steinke': "for the past week, these jokers have overdrawn my account to take repayments 5 days and then 2 weeks early, which completely screwed up the way i was able to use the app. customer service is hit and miss whether they're being honest with you or not regarding the issues you bring up with them.",
}

SORTS = [2, 1]  # try newest then helpful
seen_texts = set()
total = 0
found = None
for sort in SORTS:
    token = None
    for page in range(6):
        try:
            text = fetch(sort, 150, token, True)
        except Exception as e:
            print(f'sort={sort} page={page} fetch error: {e}')
            break
        try:
            reviews, token = parse_batch(text)
        except Exception as e:
            print(f'sort={sort} page={page} parse error: {e}')
            break
        if not reviews:
            print(f'sort={sort} page={page}: no more reviews')
            break
        total += len(reviews)
        for n in reviews:
            t = n[4][:60]
            if t in seen_texts:
                continue
            seen_texts.add(t)
            q = quotes['rec17 aaron steinke']
            tk = toks(q)
            body = re.sub(r'\s+', ' ', n[4].lower())
            if any(' '.join(tk[j:j+8]) in body for j in range(len(tk)-7)):
                found = n
                print('FOUND rec17! author:', n[1][0], 'rating:', n[2])
                print('full text:', n[4])
                break
        print(f'sort={sort} page={page}: +{len(reviews)} reviews, total={total}, token={"yes" if token else "no"}')
        if found:
            break
    if found:
        break

if not found:
    print('rec17 NOT found after paging; total unique reviews seen:', len(seen_texts))
