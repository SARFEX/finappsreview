import re, json

h = open('D:/Projects/finance-apps-directory/.tmp-hrb/fetch/gp_hrb.html', encoding='utf-8', errors='ignore').read()

blocks = re.findall(r"AF_initDataCallback\((\{.*?\})\);", h, re.S)
print('blocks:', len(blocks))
target = None
for b in blocks:
    m = re.search(r"'data':(\[.*\]), 'sideChannel'", b, re.S) or re.search(r"'data':(\[.*\]),'sideChannel'", b, re.S)
    key = re.search(r"key:\s*'([^']+)'", b)
    if not m:
        continue
    raw = m.group(1)
    has_awful = 'Awful. I usually file' in raw
    print(key.group(1) if key else '?', len(raw), 'HAS_REVIEW' if has_awful else '')
    if has_awful:
        target = raw

if target:
    data = json.loads(target)
    def find_path(node, needle, path=()):
        if isinstance(node, str):
            if 'Awful. I usually file' in node:
                return path
            return None
        if isinstance(node, list):
            for i, c in enumerate(node):
                r = find_path(c, needle, path + (i,))
                if r is not None:
                    return r
        return None
    p = find_path(data, 'Awful. I usually file')
    print('path to Awful review text:', p)
    if p:
        # walk up to the review object: try ancestors
        node = data
        for i in p:
            node = node[i]
        for up in range(1, 8):
            anc = data
            for i in p[:-up]:
                anc = anc[i]
            print('-' * 60, 'ancestor -%d type=%s len=%s' % (up, type(anc).__name__, len(anc) if isinstance(anc, (list, str)) else ''))
            if isinstance(anc, list):
                for idx, el in enumerate(anc):
                    s = json.dumps(el, ensure_ascii=False)
                    print(idx, s[:220])
