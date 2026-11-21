import re

base = 'D:/Projects/finance-apps-directory/site/dist/top/'
slugs = ['top-best-multiuser-finance-apps','top-best-cashflow-forecast-apps','top-best-bill-reminder-apps','top-best-ai-finance-assistants','top-best-retirement-planning-apps','top-best-credit-score-apps']
out = open('D:/Projects/finance-apps-directory/_tmp_ban_risk/checks3.txt','w',encoding='utf-8')

for slug in slugs:
    r = open(base + slug + '/index.html', encoding='utf-8', errors='replace').read()
    txt = re.sub(r'<[^>]+>', ' ', r)
    txt = re.sub(r'\s+', ' ', txt)
    out.write('='*25 + slug + '\n')
    # robots / canonical
    rob = re.findall(r'<meta name="robots"[^>]*>', r)
    can = re.findall(r'<link rel="canonical"[^>]*>', r)
    out.write(f'robots: {rob} canonical: {can}\n')
    # fake-first-person testing claims
    for pat in [r'we tested', r'we tried', r'hands-on test', r'our testing', r'we spent', r'we reviewed', r'we checked']:
        n = len(re.findall(pat, txt, re.I))
        if n: out.write(f'  first-person "{pat}": {n}\n')
        for m in re.finditer(pat, txt, re.I):
            out.write('    ctx: ...' + txt[max(0,m.start()-120):m.end()+120] + '...\n')
    # affiliate-ish hrefs
    hrefs = re.findall(r'<a\s[^>]*href="([^"]+)"', r)
    aff = [h for h in hrefs if re.search(r'(tag=|aff|utm_medium=affiliate|go\.|track|ref=|partner)', h, re.I)]
    ext = sorted(set(h for h in hrefs if h.startswith('http')))
    if aff: out.write(f'  affiliate-like hrefs: {aff[:10]}\n')
    out.write(f'  external domains: {len(set(re.findall(r"https?://([^/\"]+)", " ".join(ext))))} -> {sorted(set(re.findall(r"https?://([^/\"]+)", " ".join(ext))))[:25]}\n')
    # rel=sponsored/nofollow on external
    nf = len(re.findall(r'rel="[^"]*nofollow[^"]*"', r))
    sp = len(re.findall(r'rel="[^"]*sponsored[^"]*"', r))
    out.write(f'  nofollow links: {nf}, sponsored: {sp}\n')
out.close()
print('ok')
