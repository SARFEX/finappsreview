import json, io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ROOT = r'D:\Projects\finance-apps-directory'

pairs = ["onbalance-vs-wave","onbalance-vs-freshbooks","onbalance-vs-gnucash","onbalance-vs-manager","onbalance-vs-frappe-books","onbalance-vs-xero","onbalance-vs-quickbooks-solopreneur","onbalance-vs-zipbooks","onbalance-vs-kashoo","onbalance-vs-moneybook","onbalance-vs-tallyprime","onbalance-vs-pohoda","onbalance-vs-fanurio","bluecoins-vs-onbalance","monefy-vs-onbalance","fingrom-vs-onbalance","money-manager-ex-vs-onbalance","kubera-vs-onbalance","monarch-money-vs-onbalance","empower-personal-dashboard-vs-onbalance","copilot-money-vs-onbalance","onbalance-vs-ramp","brex-vs-onbalance","onbalance-vs-sap-concur","bakuraku-vs-onbalance"]
with open(os.path.join(ROOT,'data-site/compare-pairs.json'), encoding='utf-8') as f:
    data = json.load(f)

# find the structure
if isinstance(data, dict):
    print('dict keys:', list(data.keys())[:10])
    items = data.get('pairs', data)
else:
    items = data
if isinstance(items, list):
    index = {}
    for p in items:
        if isinstance(p, dict) and p.get('slug'):
            index[p['slug']] = p
    print('total pairs:', len(items))
    for slug in pairs:
        p = index.get(slug)
        print('='*20)
        if not p:
            print('MISSING', slug); continue
        print('PAIR:', slug)
        for field in ['description','why','verdict','keyDifferences']:
            v = p.get(field)
            if v is None: continue
            if isinstance(v, list):
                for i, x in enumerate(v):
                    print(f'[{field}[{i}]] {x}')
            else:
                print(f'[{field}] {v}')
else:
    print('unexpected', type(items))
