import re, io, sys, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE = 'D:/Projects/finance-apps-directory/site/dist/top'
SLUGS = ['top-best-budgeting-apps', 'top-free-offline-finance-trackers', 'top-crypto-tax-services']

def strip_html(html):
    html = re.sub(r'<script.*?</script>', '', html, flags=re.S)
    html = re.sub(r'<style.*?</style>', '', html, flags=re.S)
    return html

for slug in SLUGS:
    path = os.path.join(BASE, slug, 'index.html')
    html = open(path, encoding='utf-8').read()
    h = strip_html(html)
    print('=====', slug, ' bytes:', len(html))
    for m in re.finditer(r'<(h[1-4])[^>]*>(.*?)</\1>', h, flags=re.S):
        txt = re.sub(r'<[^>]+>', '', m.group(2)).strip()
        print(m.start(), m.group(1), ':', txt[:120])
    print()
