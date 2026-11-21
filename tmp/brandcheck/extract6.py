import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ROOT = r'D:\Projects\finance-apps-directory'
arts = [
 "site/src/content/articles/best-apps-without-bank-sync.md",
 "site/src/content/articles/crypto-portfolio-tracking.md",
 "site/src/content/articles/e2e-encryption-in-finance-apps.md",
 "site/src/content/articles/expense-tracker-how-to-choose.md",
 "site/src/content/articles/local-vs-cloud-finance-storage.md",
]
for a in arts:
    txt = open(os.path.join(ROOT, a), encoding='utf-8').read()
    print('#'*30)
    print('FILE:', a, '| length:', len(txt))
    # print paragraphs (blocks separated by blank lines) containing onbalance
    blocks = re.split(r'\n\s*\n', txt)
    n = 0
    for b in blocks:
        if re.search(r'on\s*balance|onbalance', b, re.I):
            n += 1
            print(f'----- block {n} -----')
            print(b.strip())
    if n == 0:
        print('NO ONBALANCE MENTIONS')
