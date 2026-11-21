import json, io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ROOT = r'D:\Projects\finance-apps-directory'

def load(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return json.load(f)

def walk(node, path=''):
    """yield (path, stringvalue) for all strings containing 'onbalance' (ci)."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk(v, f'{path}.{k}')
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f'{path}[{i}]')
    elif isinstance(node, str):
        if re.search(r'on\s*balance|onbalance', node, re.I):
            yield path, node

tops = [
 "data-site/tops-content/top-best-multiuser-finance-apps.json",
 "data-site/tops-content/top-corporate-spend-management.json",
 "data-site/tops-content/top-crypto-tax-services.json",
 "data-site/tops-content/top-expense-report-scanners.json",
 "data-site/tops-content/top-free-offline-finance-trackers.json",
 "data-site/tops-content/top-freelance-invoicing-time-tracking.json",
 "data-site/tops-content/top-net-worth-investment-trackers.json",
 "data-site/tops-content/top-offline-business-accounting.json",
 "data-site/tops-content/top-subscription-trackers-offline.json",
]
for path in tops:
    d = load(path)
    print('#'*20)
    print('FILE:', path)
    for p, v in walk(d):
        print(f'--[{p}]--')
        print(v)
