import re, io, sys, os, html as htmlmod

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE = 'D:/Projects/finance-apps-directory/site/dist/top'
SLUGS = ['top-best-budgeting-apps', 'top-free-offline-finance-trackers', 'top-crypto-tax-services']

def to_text(html):
    html = re.sub(r'<script.*?</script>', '', html, flags=re.S)
    html = re.sub(r'<style.*?</style>', '', html, flags=re.S)
    # mark structural boundaries
    html = re.sub(r'<(h[1-4])[^>]*>', '\n\n## <\\1> ', html)
    html = re.sub(r'</h[1-4]>', ' ##\n', html)
    html = re.sub(r'<li[^>]*>', '\n - ', html)
    html = re.sub(r'<p[^>]*>', '\n\n', html)
    html = re.sub(r'<br[^>]*>', '\n', html)
    html = re.sub(r'<td[^>]*>', ' | ', html)
    html = re.sub(r'<tr[^>]*>', '\n[tr] ', html)
    html = re.sub(r'<[^>]+>', '', html)
    text = htmlmod.unescape(html)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text

which = sys.argv[1]
slug = SLUGS[int(which)]
path = os.path.join(BASE, slug, 'index.html')
html = open(path, encoding='utf-8').read()
print(to_text(html))
