import json, io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ROOT = r'D:\Projects\finance-apps-directory'

def walk(node, path=''):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk(v, f'{path}.{k}')
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f'{path}[{i}]')
    elif isinstance(node, str):
        if re.search(r'on\s*balance|onbalance', node, re.I):
            yield path, node

print('#'*30, 'ALTERNATIVES')
alts = ["Copilot Money","EveryDollar","Mint","Monarch Money","QuickBooks","Quicken Simplifi","Rocket Money","YNAB"]
for a in alts:
    path = f'data-site/alternatives-content/{a}.json'
    d = json.load(open(os.path.join(ROOT, path), encoding='utf-8'))
    print('='*20)
    print('FILE:', path, '| top keys:', list(d.keys()))
    for p, v in walk(d):
        print(f'--[{p}]--')
        print(v)

print('#'*30, 'DATABASE CARD')
db = json.load(open(os.path.join(ROOT,'database/apps.json'), encoding='utf-8'))
if isinstance(db, dict):
    apps = db.get('apps', db)
else:
    apps = db
card = None
for a in (apps if isinstance(apps, list) else apps.items() if isinstance(apps, dict) else []):
    if isinstance(a, dict) and a.get('slug')=='onbalance':
        card = a
if card:
    print(json.dumps(card, ensure_ascii=False, indent=1))
else:
    print('not found; type:', type(apps))
    if isinstance(apps, dict):
        print(list(apps.keys())[:20])
