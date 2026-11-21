import re
with open(r'D:\Projects\finance-apps-directory\_tmp-fc-xero\simplifi_home.html', encoding='utf-8', errors='replace') as f:
    h = f.read()
print('len:', len(h))
for pat in ['14,000', '20,000', '$2.99', '$3.99', '$5.99', '$6.99', 'money-back', '34-day', 'trial']:
    idxs = [m.start() for m in re.finditer(re.escape(pat), h)][:4]
    for i in idxs:
        chunk = re.sub(r'<[^>]+>', ' ', h[max(0,i-100):i+120])
        print(pat, '::', ' '.join(chunk.split())[:190])
    if not idxs:
        print(pat, ':: NOT FOUND')
