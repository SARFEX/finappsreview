import json, re, datetime, sys, glob, os

FETCH = 'D:/Projects/finance-apps-directory/.tmp-hrb/fetch'
OUT   = 'D:/Projects/finance-apps-directory/.tmp-hrb/digests'
os.makedirs(OUT, exist_ok=True)

def walk(node, depth=0, acc=None):
    """Recursively collect comments: node is {'data': [items]}."""
    if acc is None: acc = []
    for item in node.get('data', []):
        if not isinstance(item, dict):
            continue
        d = item.get('data', {}) if isinstance(item.get('data'), dict) else item
        if d.get('kind') == 'more' or d.get('author') is None:
            pass
        body = d.get('body')
        if body and body != '[deleted]' and d.get('author') != '[deleted]':
            acc.append({
                'author': d.get('author'),
                'utc': d.get('created_utc'),
                'score': d.get('score'),
                'body': body,
                'is_op': d.get('is_submitter'),
                'depth': depth,
            })
        reps = d.get('replies')
        if isinstance(reps, dict):
            walk(reps, depth+1, acc)
    return acc

def clean(b):
    b = re.sub(r'\[(.+?)\]\(https?://[^)]+\)', r'\1', b)
    b = b.replace('&gt;', '>').replace('&amp;', '&').replace('\n', ' ').strip()
    return b

ids = ['1bzu1mn','1i594ay','1rafgqi','1rc3an3','10u3gdl','1jwtpan','12r9zfo','f2y1fu',
       'falxuo','1sh1y14','1j1mcsd','1qbxte5','1ioov84','1085tad','1sjwjag','1qftybc']
for tid in ids:
    try:
        post = json.load(open(f'{FETCH}/post_{tid}.json', encoding='utf-8'))
        tree = json.load(open(f'{FETCH}/tree_{tid}.json', encoding='utf-8'))
    except Exception as e:
        print(tid, 'LOAD FAIL', e); continue
    p = post['data'][0]
    title = p.get('title')
    pauthor = p.get('author')
    pself = clean(p.get('selftext') or '')
    pdate = datetime.datetime.fromtimestamp(p['created_utc'], datetime.timezone.utc).strftime('%Y-%m-%d')
    sub = p.get('subreddit')
    comments = walk(tree)
    comments.sort(key=lambda c: -(c['score'] or 0))
    with open(f'{OUT}/{tid}.txt', 'w', encoding='utf-8') as f:
        f.write(f"SUB r/{sub} | POST by {pauthor} | {pdate} | score {p.get('score')}\nTITLE: {title}\nSELFTEXT: {pself[:1200]}\n{'='*80}\n")
        for c in comments:
            d = datetime.datetime.fromtimestamp(c['utc'], datetime.timezone.utc).strftime('%Y-%m-%d') if c['utc'] else '?'
            body = clean(c['body'])
            f.write(f"\n--- [{c['author']}] {d} score={c['score']} depth={c['depth']} OP={c['is_op']}\n{body[:900]}\n")
    print(tid, f'r/{sub}', f'{len(comments)} comments', '|', title[:70])
