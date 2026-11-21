import json, sys, re
sys.stdout.reconfigure(encoding='utf-8')
seen = set()
for f in sys.argv[1:]:
    raw = open(f, encoding='utf-8', errors='replace').read()
    i = raw.find('"reviews":')
    if i < 0: continue
    # extract the array by bracket matching
    start = raw.find('[', i)
    depth = 0; end = None
    for j in range(start, len(raw)):
        if raw[j] == '[': depth += 1
        elif raw[j] == ']':
            depth -= 1
            if depth == 0: end = j+1; break
    arr = json.loads(raw[start:end])
    for r in arr:
        if r['id'] in seen: continue
        seen.add(r['id'])
        title = r.get('title') or ''
        body = r.get('body') or ''
        print(f"=== {r['rating']}* | {r['user']['displayName']} | {r['createdAt'][:10]} | votes={r.get('helpfulVoteCount')}")
        print(f"TITLE: {title}")
        print(f"BODY: {body}")
        print()
    pg = raw.find('"pagination"')
    print(f"--- {f}: {len(arr)} reviews")
print('TOTAL unique:', len(seen))
