import json, glob, os, re
from datetime import datetime, timezone

def ts(t):
    return datetime.fromtimestamp(t, tz=timezone.utc).strftime('%Y-%m-%d') if t else '?'

files = sorted(glob.glob('D:/Projects/finance-apps-directory/.tmp-plab/data2/c_*.json'))
files += ['D:/Projects/finance-apps-directory/.tmp-plab/1lkc4ne.json']
out = []
for f in files:
    base = os.path.basename(f)
    d = json.load(open(f, encoding='utf-8'))
    data = d.get('data') or []
    if not data:
        continue
    lid = data[0].get('link_id', '').replace('t3_', '')
    out.append(f"\n######## {base} (thread {lid}, {len(data)} comments)")
    for c in sorted(data, key=lambda x: (x.get('created_utc') or 0)):
        if c.get('author') == 'AutoModerator':
            continue
        body = c.get('body', '')
        if body in ('[removed]', '[deleted]'):
            continue
        per = c.get('permalink', '')
        sub = c.get('subreddit_name_prefixed', '')
        out.append(f"=== {ts(c.get('created_utc'))} | {sub} | u/{c.get('author')} | score {c.get('score')} | {per}")
        out.append(body[:1500])

with open('D:/Projects/finance-apps-directory/.tmp-plab/all_comments.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('written lines:', len(out))
