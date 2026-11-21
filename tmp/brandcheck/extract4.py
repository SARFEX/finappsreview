import json, io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ROOT = r'D:\Projects\finance-apps-directory'
pairs = ["onbalance-vs-wave","onbalance-vs-freshbooks","onbalance-vs-gnucash","onbalance-vs-manager","onbalance-vs-frappe-books","onbalance-vs-xero","onbalance-vs-quickbooks-solopreneur","onbalance-vs-zipbooks","onbalance-vs-kashoo","onbalance-vs-moneybook","onbalance-vs-tallyprime","onbalance-vs-pohoda","onbalance-vs-fanurio","bluecoins-vs-onbalance","monefy-vs-onbalance","fingrom-vs-onbalance","money-manager-ex-vs-onbalance","kubera-vs-onbalance","monarch-money-vs-onbalance","empower-personal-dashboard-vs-onbalance","copilot-money-vs-onbalance","onbalance-vs-ramp","brex-vs-onbalance","onbalance-vs-sap-concur","bakuraku-vs-onbalance"]
with open(os.path.join(ROOT,'data-site/compare-pairs.json'), encoding='utf-8') as f:
    data = json.load(f)
index = {}
for i,p in enumerate(data):
    key = f"{p.get('aSlug')}-vs-{p.get('bSlug')}"
    index[key] = (i,p)
for slug in pairs:
    i,p = index.get(slug, (None,None))
    print('='*25)
    if not p:
        print('MISSING', slug); continue
    print(f'PAIR: {slug} (index {i})')
    for field in ['description','why','verdict','keyDifferences','pickAIf','pickBIf','faq']:
        v = p.get(field)
        if v is None: continue
        if isinstance(v, list):
            for j, x in enumerate(v):
                print(f'[{field}[{j}]] {x}')
        elif isinstance(v, dict):
            print(f'[{field}] ' + json.dumps(v, ensure_ascii=False))
        else:
            print(f'[{field}] {v}')
