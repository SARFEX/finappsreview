"""Page through Google Play reviews RPC with correct token placement; track dates; find rec17."""
import json
import re
import sys
import urllib.request
import urllib.parse
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

APP = 'com.activehours'
BASE = 'https://play.google.com/_/PlayStoreUi/data/batchexecute?rpcids=UsvDTd&hl=en&gl=us'
HEADERS = {'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8',
           'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'}

def parse_batch(text):
    start = text.find('[')
    outer = json.loads(text[start:])
    inner = json.loads(outer[0][2])
    token = None
    if len(inner) > 1 and isinstance(inner[-1], list) and len(inner[-1]) > 1 and isinstance(inner[-1][1], str):
        token = inner[-1][1]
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

def node_date(node):
    s = json.dumps(node)
    m = re.search(r'\b(17\d{11}|16\d{11})\b', s)  # epoch ms (2019..2027)
    if m:
        return datetime.fromtimestamp(int(m.group(1)) / 1000, tz=timezone.utc).strftime('%Y-%m-%d')
    return '?'

def fetch(sort, count, token):
    req = f'[null,null,[2,{sort},[{count},null,null],null,[]],[\\"{APP}\\",7]]'
    inner = f'[["UsvDTd","{req}",null,"{token if token else "audit1"}"]]'
    body = f'f.req={inner}'
    r = urllib.request.Request(BASE, data=body.encode(), headers=HEADERS)
    with urllib.request.urlopen(r, timeout=60) as resp:
        return resp.read().decode('utf-8', errors='ignore')

def toks(q):
    return re.sub(r"[^\w$'’]+", ' ', q.lower()).split()

REC17 = "for the past week, these jokers have overdrawn my account to take repayments 5 days and then 2 weeks early, which completely screwed up the way i was able to use the app. customer service is hit and miss whether they're being honest with you or not regarding the issues you bring up with them."
tk = toks(REC17)
grams = [' '.join(tk[j:j + 8]) for j in range(len(tk) - 7)]

seen = set()
found = None
dates = []
token = None
for page in range(12):
    try:
        text = fetch(2, 150, token)
    except Exception as e:
        print('fetch error:', e)
        break
    reviews, token = parse_batch(text)
    new = [n for n in reviews if n[4][:50] not in seen]
    for n in new:
        seen.add(n[4][:50])
        dates.append(node_date(n))
        body = re.sub(r'\s+', ' ', n[4].lower())
        if any(g in body for g in grams):
            found = n
    print(f'page {page}: +{len(new)} new (of {len(reviews)}), dates {min(dates)}..{max(dates)}, token={"yes" if token else "no"}')
    if found:
        print('FOUND rec17!')
        print('author:', found[1][0], '| rating:', found[2])
        print('date:', node_date(found))
        print('text:', found[4])
        break
    if not new or not token:
        break
if not found:
    print('rec17 not found; oldest date seen:', min(dates) if dates else '?', '; unique:', len(seen))
