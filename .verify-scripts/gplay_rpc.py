"""Parse Google Play batchexecute reviews RPC response and scan for quotes."""
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

path = sys.argv[1]
raw = open(path, encoding='utf-8', errors='ignore').read()
raw = raw.split("\n", 1)[1]  # drop the )]}' guard line

# batchexecute wraps payload in a JSON array-of-arrays; find the big payload string
m = re.search(r'\[\["wrb\.fr","UsvDTd","(.*?)",null', raw, re.S)
if not m:
    print('no payload found')
    sys.exit(1)
payload = m.group(1)
# the payload is itself JSON with escaped quotes; batchexecute returns it pre-unescaped in position 2
try:
    outer = json.loads(raw)
    inner = json.loads(outer[0][0][2])
except Exception as e:
    print('json parse fallback:', e)
    start = raw.find('[')
    end = raw.rfind(']')
    outer = json.loads(raw[start:end + 1])
    inner = json.loads(outer[0][0][2])

reviews = []
def walk(node):
    # review node: [uuid, [author, ...], rating, ..., "text", ...]
    if isinstance(node, list):
        if len(node) >= 5 and isinstance(node[1], list) and isinstance(node[1][0], str) \
           and isinstance(node[4], str) and len(node[4]) > 20 and isinstance(node[2], int):
            reviews.append(node)
        for ch in node:
            walk(ch)

walk(inner)
print('reviews found:', len(reviews))
for node in reviews[:3]:
    print('sample author:', node[1][0], '| rating:', node[2], '| text:', node[4][:80])

def toks(q):
    return re.sub(r"[^\w$'’]+", ' ', q.lower()).split()

quotes = {
 'aaron steinke (rec17)': "for the past week, these jokers have overdrawn my account to take repayments 5 days and then 2 weeks early, which completely screwed up the way i was able to use the app. customer service is hit and miss whether they're being honest with you or not regarding the issues you bring up with them.",
 'A Google user (rec18)': "i used to love earnin but it has been the worst lately. always having login issues. they are constantly dropping my limit while i have over $1000 in my account. never paid them late, never had issues on my end but my max constantly drops.",
}
allt = ' '.join(n[4] for n in reviews).lower()
allt = re.sub(r'\s+', ' ', allt)
for name, q in quotes.items():
    tk = toks(q)
    grams = [' '.join(tk[j:j + 8]) for j in range(len(tk) - 7)]
    hits = []
    for n in reviews:
        body = re.sub(r'\s+', ' ', n[4].lower())
        for g in grams:
            if g in body:
                hits.append((n[1][0], g))
                break
    print(f'{name}: {hits if hits else "no hit in this batch"}')
# authors of interest
names = {}
for n in reviews:
    a = n[1][0]
    names[a] = names.get(a, 0) + 1
for probe in ['aaron steinke', 'A Google user']:
    print(probe, 'entries in batch:', names.get(probe, 0))
