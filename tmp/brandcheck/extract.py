import json, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ROOT = r'D:\Projects\finance-apps-directory'

def load(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return json.load(f)

# --- tops ---
print('='*30, 'TOPS', '='*30)
tops = [
 ("data-site/tops-content/top-best-multiuser-finance-apps.json", ['order#4']),
 ("data-site/tops-content/top-corporate-spend-management.json", ['order#4']),
 ("data-site/tops-content/top-crypto-tax-services.json", ['meta']),
 ("data-site/tops-content/top-expense-report-scanners.json", ['meta']),
 ("data-site/tops-content/top-free-offline-finance-trackers.json", ['top3#1','order#1']),
 ("data-site/tops-content/top-freelance-invoicing-time-tracking.json", ['meta']),
 ("data-site/tops-content/top-net-worth-investment-trackers.json", ['order#3']),
 ("data-site/tops-content/top-offline-business-accounting.json", ['top3#1','order#1']),
 ("data-site/tops-content/top-subscription-trackers-offline.json", ['meta']),
]
for path, _locs in tops:
    d = load(path)
    print('#'*5, path)
    print('TOP-LEVEL KEYS:', list(d.keys()))
    # print structure of one item to understand
    for key in ('items','apps','entries','list','picks'):
        if key in d:
            print('items key:', key, 'len', len(d[key]))
            print('sample item keys:', list(d[key][0].keys()))
            break
    else:
        print(json.dumps(d, ensure_ascii=False)[:800])
