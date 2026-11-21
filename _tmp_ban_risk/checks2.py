import re

base = 'D:/Projects/finance-apps-directory/site/dist/top/'
out = open('D:/Projects/finance-apps-directory/_tmp_ban_risk/checks2.txt', 'w', encoding='utf-8')

# 1) retirement page: last-updated / date metadata
raw = open(base + 'top-best-retirement-planning-apps/index.html', encoding='utf-8', errors='replace').read()
out.write('=== retirement page: date-related strings ===\n')
for pat in ['Last updated', 'dateModified', 'datePublished', 'Reviewed by']:
    for m in re.finditer(pat, raw):
        out.write(f'[{pat}] ...' + raw[max(0,m.start()-100):m.end()+100].replace('\n',' ') + '...\n')
for m in re.finditer(r'<meta[^>]*(updated|modified|published|time)[^>]*>', raw, re.I):
    out.write('meta: ' + m.group(0)[:250] + '\n')
# does any other page have dateModified?
out.write('\n=== dateModified across the 6 pages ===\n')
for slug in ['top-best-multiuser-finance-apps','top-best-cashflow-forecast-apps','top-best-bill-reminder-apps','top-best-ai-finance-assistants','top-best-retirement-planning-apps','top-best-credit-score-apps']:
    r = open(base + slug + '/index.html', encoding='utf-8', errors='replace').read()
    dm = re.findall(r'"dateModified"\s*:\s*"([^"]+)"', r)
    dp = re.findall(r'"datePublished"\s*:\s*"([^"]+)"', r)
    lu = re.findall(r'Last updated[:\s<]*([^<·\n]{0,40})', r)
    out.write(f'{slug}: dateModified={dm} datePublished={dp} lastUpdated={lu[:1]}\n')

# 2) creditscore: EarnIn limit variants
out.write('\n=== creditscore: EarnIn limit figures in context ===\n')
raw2 = open(base + 'top-best-credit-score-apps/index.html', encoding='utf-8', errors='replace').read()
txt = re.sub(r'<[^>]+>', ' ', raw2)
txt = re.sub(r'\s+', ' ', txt)
for needle in ['$100 per day', '$750 per pay period', '$200 a day', '$1,000 per pay period']:
    idxs = [m.start() for m in re.finditer(re.escape(needle), txt)]
    out.write(f'--- "{needle}": {len(idxs)} occurrence(s)\n')
    for i in idxs:
        out.write('    ...' + txt[max(0,i-160):i+160] + '...\n')

# 3) structured data present?
out.write('\n=== JSON-LD blocks per page ===\n')
for slug in ['top-best-multiuser-finance-apps','top-best-cashflow-forecast-apps','top-best-bill-reminder-apps','top-best-ai-finance-assistants','top-best-retirement-planning-apps','top-best-credit-score-apps']:
    r = open(base + slug + '/index.html', encoding='utf-8', errors='replace').read()
    types = re.findall(r'"@type"\s*:\s*"([^"]+)"', r)
    out.write(f'{slug}: {types[:10]}\n')

# 4) internal links count (doorway signal) per page
out.write('\n=== <a href> counts per page ===\n')
for slug in ['top-best-multiuser-finance-apps','top-best-cashflow-forecast-apps','top-best-bill-reminder-apps','top-best-ai-finance-assistants','top-best-retirement-planning-apps','top-best-credit-score-apps']:
    r = open(base + slug + '/index.html', encoding='utf-8', errors='replace').read()
    links = re.findall(r'<a\s[^>]*href="([^"]+)"', r)
    internal = [h for h in links if h.startswith('/') or 'fin' in h.lower() and 'http' not in h]
    ext = [h for h in links if h.startswith('http')]
    out.write(f'{slug}: total={len(links)} internal={len(internal)} external={len(ext)}\n')

out.close()
print('ok')
