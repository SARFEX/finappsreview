import re, json, datetime

h = open('D:/Projects/finance-apps-directory/.tmp-hrb/fetch/gp_hrb.html', encoding='utf-8', errors='ignore').read()
blocks = re.findall(r"AF_initDataCallback\((.*?)\);", h, re.S)
b = blocks[8]
m = re.search(r"data:(\[.*\]), sideChannel", b, re.S) or re.search(r"data:(\[.*\]),sideChannel", b, re.S)
data = json.loads(m.group(1))

def dump(node, depth=0, maxdepth=6):
    if depth > maxdepth:
        return
    if isinstance(node, list):
        for i, el in enumerate(node):
            print('  ' * depth + f'[{i}] ' + (json.dumps(el, ensure_ascii=False)[:180] if not isinstance(el, list) else f'list({len(el)})'))
            dump(el, depth + 1, maxdepth)

dump(data, maxdepth=4)
