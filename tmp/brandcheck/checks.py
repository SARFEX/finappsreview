import json, io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ROOT = r'D:\Projects\finance-apps-directory'
paths = [
 "data-site/tops-content/top-best-multiuser-finance-apps.json",
 "data-site/tops-content/top-corporate-spend-management.json",
 "data-site/tops-content/top-crypto-tax-services.json",
 "data-site/tops-content/top-expense-report-scanners.json",
 "data-site/tops-content/top-free-offline-finance-trackers.json",
 "data-site/tops-content/top-freelance-invoicing-time-tracking.json",
 "data-site/tops-content/top-net-worth-investment-trackers.json",
 "data-site/tops-content/top-offline-business-accounting.json",
 "data-site/tops-content/top-subscription-trackers-offline.json",
 "data-site/compare-pairs.json",
 "data-site/alternatives-content/Copilot Money.json",
 "data-site/alternatives-content/EveryDollar.json",
 "data-site/alternatives-content/Mint.json",
 "data-site/alternatives-content/Monarch Money.json",
 "data-site/alternatives-content/QuickBooks.json",
 "data-site/alternatives-content/Quicken Simplifi.json",
 "data-site/alternatives-content/Rocket Money.json",
 "data-site/alternatives-content/YNAB.json",
 "site/src/content/articles/best-apps-without-bank-sync.md",
 "site/src/content/articles/crypto-portfolio-tracking.md",
 "site/src/content/articles/e2e-encryption-in-finance-apps.md",
 "site/src/content/articles/expense-tracker-how-to-choose.md",
 "site/src/content/articles/local-vs-cloud-finance-storage.md",
 "database/apps.json",
 "data-site/onbalance-mentions.json",
]

def walk(node, path=''):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk(v, f'{path}.{k}')
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f'{path}[{i}]')
    elif isinstance(node, str):
        yield path, node

patterns = {
 'OnBalance camel': re.compile(r'OnBalance|On\-Balance|On Balance'),
 'Onbalance cap mid-sentence': re.compile(r'(?<![.!?">\s:])[O]nbalance'),  # capital O not after sentence end
 'Onbalance cap any': re.compile(r'[O]nbalance'),
 'envelope': re.compile(r'envelope', re.I),
 'direction': re.compile(r'direction', re.I),
 'hyperbole': re.compile(r'revolutionary|amazing|incredible|game-?chang|supercharg|mind-?blow|ultimate|unbeatable|perfect app|the best app ever', re.I),
 'mojibake': re.compile(r'[ЧЬЫъыь]{1}(?=[a-z])|complaint Ч| Ч '),
 'category-forecast': re.compile(r'forecast per categor|per category'),
 'AI claim': re.compile(r'onbalance[^.]{0,120}\bAI\b|\bAI\b[^.]{0,120}onbalance', re.I),
 'sync-to-bank claim': re.compile(r'onbalance[^.]{0,100}bank sync|bank sync[^.]{0,100}onbalance', re.I),
}
for p in paths:
    full = os.path.join(ROOT, p)
    if p.endswith('.json'):
        data = json.load(open(full, encoding='utf-8'))
        strings = list(walk(data))
    else:
        strings = [('file', open(full, encoding='utf-8').read())]
    for pat_name, pat in patterns.items():
        for loc, s in strings:
            for m in pat.finditer(s):
                a,b = max(0,m.start()-80), min(len(s), m.end()+80)
                print(f'[{pat_name}] {p} :: {loc}')
                print('   ...', s[a:b].replace('\n',' '), '...')

# sentence-initial onbalance occurrences (allowed per typography, but count)
print('--- sentence-initial capital check done separately ---')
cnt_cap_mid = 0
cnt_cap_sent = 0
for p in paths:
    full = os.path.join(ROOT, p)
    if p.endswith('.json'):
        data = json.load(open(full, encoding='utf-8'))
        strings = list(walk(data))
    else:
        strings = [('file', open(full, encoding='utf-8').read())]
    for loc, s in strings:
        for m in re.finditer(r'[O]nbalance', s):
            a = m.start()
            prev = s[:a].rstrip()
            if prev and prev[-1] in '.!?:':
                cnt_cap_sent += 1
                print(f'SENT-INITIAL CAP: {p} :: {loc} :: ...{s[max(0,a-60):a+40]}...')
            else:
                cnt_cap_mid += 1
                print(f'MID-SENTENCE CAP: {p} :: {loc} :: ...{s[max(0,a-60):a+40]}...')
print('cap mid-sentence:', cnt_cap_mid, '| cap sentence-initial:', cnt_cap_sent)
