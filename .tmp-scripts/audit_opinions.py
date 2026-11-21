# -*- coding: utf-8 -*-
"""Audit: every quote in sharesight.json must appear verbatim (whitespace-normalized)
in the source file it was extracted from."""
import json, re, os, html

TMP = r'C:\Users\79517\AppData\Local\Temp\shs'
OUT = r'D:\Projects\finance-apps-directory\data-site\opinions-raw\sharesight.json'

def norm(s):
    return re.sub(r'\s+', ' ', s).strip()

records = json.load(open(OUT, encoding='utf-8'))

# rebuild source pool
pool = {}
reddit_idx = {}
for f in ['x21wb7_arctic.json', 'cwrobe.json', '1ktazw3.json', '1rqfl2t.json', '1xidd4r.json']:
    d = json.load(open(os.path.join(TMP, f), encoding='utf-8'))['data']
    for x in d:
        reddit_idx[x['id']] = x
        pool['https://www.reddit.com' + x['permalink']] = norm(x['body'])
posts_idx = {x['id']: x for x in
             json.load(open(os.path.join(TMP, 'rsharesight_posts.json'), encoding='utf-8'))['data']}
for pid, p in posts_idx.items():
    pool['https://www.reddit.com' + p['permalink']] = norm(p['selftext'])

tp_files = {
    'https://www.trustpilot.com/reviews/6adfff57c3e493cfcea07e9e': 'tp_jina.md',
    'https://www.trustpilot.com/reviews/6accba1bb82493987281ff1b': 'tp_jina.md',
    'https://www.trustpilot.com/reviews/6af633ea03d8fe49dab51a66': 'tp_6af633ea03d8fe49dab51a66.md',
    'https://www.trustpilot.com/reviews/6ac5e69ae8ed50045eceaa19': 'tp_6ac5e69ae8ed50045eceaa19.md',
}
for url, fn in tp_files.items():
    pool[url] = norm(open(os.path.join(TMP, fn), encoding='utf-8').read())

app_page = norm(html.unescape(open(os.path.join(TMP, 'appstore_all.html'), encoding='utf-8')
                             .read().replace('<!-- HTML_TAG_START -->', '')
                             .replace('<!-- HTML_TAG_END -->', '')))
AS_URL = 'https://apps.apple.com/au/app/sharesight-portfolio-tracker/id6695726060?see-all=reviews'
pool[AS_URL] = app_page

gp_txt = norm(open(os.path.join(TMP, 'gplay_reviews.txt'), encoding='utf-8').read())
GP_URL = 'https://play.google.com/store/apps/details?id=com.sharesight.app&hl=en_US'
pool[GP_URL] = gp_txt

bog = norm(open(os.path.join(TMP, 'bogle_337993.txt'), encoding='utf-8').read())
pool['https://www.bogleheads.org/forum/viewtopic.php?t=337993'] = bog

fails = []
for r in records:
    src = pool.get(r['url'])
    if src is None:
        fails.append((r['author'], 'no source for url ' + r['url']))
        continue
    if r['quote'] not in src:
        fails.append((r['author'], 'quote not found verbatim in source'))

if fails:
    for f in fails:
        print('FAIL:', f)
else:
    print('AUDIT PASSED: all %d quotes found verbatim in their source files' % len(records))
