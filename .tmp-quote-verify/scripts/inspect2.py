import json, re, html, sys

DL = '.tmp-quote-verify/downloads/'

# --- 1. Google Play page: contexts around reviewer names ---
raw = open(DL + 'play.html', encoding='utf-8', errors='replace').read()
s = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: ' ', raw)
s = html.unescape(s)
s = re.sub(r'<[^>]+>', ' ', s)
s = re.sub(r'\s+', ' ', s)
low = s.lower()
print('#### PLAY PAGE CONTEXTS ####')
for kw in ['chase dizzie', 'canadian banks', 'blazick', 'wooten']:
    idxs = [m.start() for m in re.finditer(re.escape(kw), low)]
    print('=== KW:', repr(kw), 'hits:', len(idxs))
    for i in idxs[:3]:
        print('   ...' + s[max(0, i - 400):i + 400] + '...')
        print('   ---')
# find any ' jim ' attribution contexts
idxs = [m.start() for m in re.finditer(r' jim ', low)]
print('=== KW: " jim " hits:', len(idxs))
for i in idxs[:6]:
    print('   ...' + s[max(0, i - 250):i + 250] + '...')
    print('   ---')

# --- 2. Arctic Shift: is_submitter flags and dates ---
print()
print('#### REDDIT ARCHIVE CHECKS ####')
for tid, authors_of_interest in [
    ('1d8wlb7', ['phendyl1', 'acmagellan']),
    ('1pj9z9v', ['kittystanden', 'pepe_teh_king_prawn']),
    ('1q970ht', ['yeonjuicy', 'okayokay666-666', 'UV-resident']),
    ('17m3kfg', ['Admirable_Ad5980']),
    ('18kz602', ['davelankford']),
]:
    data = json.load(open(DL + 'arctic-' + tid + '.json', encoding='utf-8'))['data'] or []
    print('=== thread', tid, len(data), 'comments')
    for a in authors_of_interest:
        items = [it for it in data if it.get('author') == a]
        print(f'  author {a}: {len(items)} comment(s)')
        for it in items:
            body = (it.get('body') or '').replace('\n', ' / ')
            print(f"    id={it.get('id')} is_submitter={it.get('is_submitter')} created_utc={it.get('created_utc')} parent={it.get('parent_id')}")
            print(f"    body[:300]: {body[:300]}")
