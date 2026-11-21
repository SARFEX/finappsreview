"""Build data-site/opinions-raw/turbotax.json from parsed sources.

Every quote is produced as an exact slice of text extracted from the source
page (parsed in earlier steps and saved under %TEMP%), so quotes are verbatim.
The script re-checks each quote against the extracted source text before
writing the file.
"""
import json
import os
import sys

TMP = r'C:\Users\79517\AppData\Local\Temp'

tt_parsed = json.load(open(os.path.join(TMP, 'tt_parsed.json'), encoding='utf-8'))  # tt2 (sdr8n9), tt3 (1x25pf)
tt4 = json.load(open(os.path.join(TMP, 'tt4_parsed.json'), encoding='utf-8'))       # 1rt3md5 post
appstore = json.load(open(os.path.join(TMP, 'appstore_reviews.json'), encoding='utf-8'))
gplay = json.load(open(os.path.join(TMP, 'gplay_reviews.json'), encoding='utf-8'))
tp = json.load(open(os.path.join(TMP, 'tp_reviews.json'), encoding='utf-8'))
g2 = json.load(open(os.path.join(TMP, 'g2_reviews.json'), encoding='utf-8'))


def get_comment(file, author, startswith):
    for f in tt_parsed:
        if f['file'] == file:
            for c in f['comments']:
                if c['author'] == author and c['text'].startswith(startswith):
                    return c
    raise SystemExit('comment not found: %s %s' % (author, startswith))


def slice_between(full, start_marker, end_marker):
    i = full.index(start_marker)
    j = full.index(end_marker, i) + len(end_marker)
    return full[i:j]


URL_TT2 = ('https://web.archive.org/web/20250328032533/https://www.reddit.com/'
           'r/personalfinance/comments/sdr8n9/should_i_use_turbotax/')
URL_TT4 = ('https://web.archive.org/web/20260314165042/https://www.reddit.com/'
           'r/personalfinance/comments/1rt3md5/turbotax_full_service_secret_service/')
URL_AS = 'https://apps.apple.com/us/app/turbotax-file-your-tax-return/id940247939'
URL_GP = 'https://play.google.com/store/apps/details?id=com.intuit.turbotax.mobile&hl=en_US&gl=US'
URL_TP = ('https://web.archive.org/web/20260304124608/'
          'https://www.trustpilot.com/review/turbotax.intuit.com')
URL_G2 = ('https://web.archive.org/web/20251117115016/'
          'https://www.g2.com/products/turbotax-business/reviews')

records = []

# ---- Reddit tt2 (r/personalfinance, "Should I use Turbotax?", archived 2025-03-28) ----
c = get_comment('tt2.html', 'addicuss', 'Turbo tax is insanely overpriced')
records.append({
    'platform': 'reddit', 'url': URL_TT2, 'author': c['author'],
    'date': '3 years ago (relative date shown on archived page, snapshot 2025-03-28)',
    'quote': slice_between(c['text'], 'Turbo tax is insanely overpriced', 'much much cheaper'),
    'sentiment': 'negative', 'topic': 'pricing / value vs cheaper alternatives'})

c = get_comment('tt2.html', 'RockitTopit', 'Apples to apples')
records.append({
    'platform': 'reddit', 'url': URL_TT2, 'author': c['author'],
    'date': '3 years ago (relative date shown on archived page, snapshot 2025-03-28)',
    'quote': slice_between(c['text'], 'Apples to apples', "doesn't actually do anything for you."),
    'sentiment': 'negative', 'topic': 'pricing and audit-protection upsell'})

c = get_comment('tt2.html', 'Desi_Stig', 'I have had a chance to use their Audit Defense')
records.append({
    'platform': 'reddit', 'url': URL_TT2, 'author': c['author'],
    'date': '3 years ago (relative date shown on archived page, snapshot 2025-03-28)',
    'quote': slice_between(c['text'], 'I have had a chance', 'and sorted it all out.'),
    'sentiment': 'positive', 'topic': 'Audit Defense service experience'})

c = get_comment('tt3.html', 'meatmacho', 'I generally like turbotax')
records.append({
    'platform': 'reddit',
    'url': ('https://web.archive.org/web/20250128185059/https://www.reddit.com/'
            'r/personalfinance/comments/1x25pf/turbotax_worth_using/'),
    'author': c['author'],
    'date': '11 years ago (relative date shown on archived page, snapshot 2025-01-28)',
    'quote': slice_between(c['text'], 'I generally like turbotax', "his office's pile."),
    'sentiment': 'positive', 'topic': 'general satisfaction with DIY filing'})

# ---- Reddit tt4 (r/personalfinance post, 2026-03-13) ----
post = tt4[0]['post']
records.append({
    'platform': 'reddit', 'url': URL_TT4, 'author': post['author'], 'date': '2026-03-13',
    'quote': slice_between(post['body'], 'I was 90% finished', 'up to that point!!!'),
    'sentiment': 'negative', 'topic': 'Full Service upsell and losing access to own data'})

# ---- App Store (live page fetched 2026-11-11) ----
def appstore_rec(rid, start_marker, end_marker, sentiment, topic):
    for r in appstore:
        if r['id'] == rid:
            return {
                'platform': 'appstore', 'url': URL_AS, 'author': r.get('reviewerName'),
                'date': r['date'][:10],
                'quote': slice_between(r['contents'], start_marker, end_marker),
                'sentiment': sentiment, 'topic': topic}
    raise SystemExit('appstore review not found ' + rid)

records.append(appstore_rec('9576089592', 'TurboTax is the way to go!',
                            'easy to follow format.', 'positive',
                            'ease of use, 8-year user, refund speed'))
records.append(appstore_rec('12226481379', 'This year they have automatically upgraded me',
                            'on the website.', 'negative',
                            'forced upgrade to paid Live edition'))

# ---- Google Play (live page fetched 2026-11-11) ----
def gplay_rec(author, date, start_marker, end_marker, sentiment, topic):
    for r in gplay:
        if r.get('author') == author and r['date'] == date:
            return {
                'platform': 'googleplay', 'url': URL_GP, 'author': r['author'],
                'date': r['date'],
                'quote': slice_between(r['text'], start_marker, end_marker),
                'sentiment': sentiment, 'topic': topic}
    raise SystemExit('gplay review not found ' + author)

records.append(gplay_rec('Santi', '2022-03-13', 'TurboTax is a wonderful app',
                         "they're no longer with IRS Free File.", 'mixed',
                         'praise for UX, criticism of free-filing advertising'))
records.append(gplay_rec('Golden Willich', '2022-10-17', "I've used Turbo Tax for decades",
                         "deceiving in it's price displayed.", 'negative',
                         'app UX regression and misleading upsell'))

# ---- Trustpilot (archived 2026-03-04) ----
def tp_rec(name, start_marker, end_marker, sentiment, topic):
    for r in tp:
        if r['name'] == name and r['text'] and r['text'].startswith(start_marker[:30]):
            return {
                'platform': 'trustpilot', 'url': URL_TP, 'author': r['name'],
                'date': r['published'][:10],
                'quote': slice_between(r['text'], start_marker, end_marker),
                'sentiment': sentiment, 'topic': topic}
    raise SystemExit('trustpilot review not found ' + name)

records.append(tp_rec('Amanda Marsh', 'TurboTax is the absolute worst!!!', 'I wish I did!',
                      'negative', 'customer support and refund issues'))
records.append(tp_rec('Mitch', 'Turbo Tax used to be ok', 'not be misled.',
                      'negative', 'pricing, recommends FreeTaxUSA'))

# ---- G2 (archived 2025-11-17) ----
for r in g2:
    if r.get('author') == 'Cole G.':
        records.append({
            'platform': 'g2', 'url': URL_G2, 'author': r['author'], 'date': r['date'],
            'quote': slice_between(r['like_best'], 'TurboTax for business',
                                   'hired a tax professional.'),
            'sentiment': 'positive', 'topic': 'ease of use for business taxes, value'})

out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                       'data-site', 'opinions-raw')
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, 'turbotax.json')

# ---- verification: every quote must be a substring of its extracted source text ----
def source_text(rec):
    if rec['platform'] == 'reddit':
        if rec['author'] == records[4]['author']:
            return [post['body']]
        pool = []
        for f in tt_parsed:
            pool += [c['text'] for c in f['comments']]
        return pool
    if rec['platform'] == 'appstore':
        return [r['contents'] for r in appstore]
    if rec['platform'] == 'googleplay':
        return [r['text'] for r in gplay]
    if rec['platform'] == 'trustpilot':
        return [r['text'] for r in tp]
    if rec['platform'] == 'g2':
        return [r['like_best'] for r in g2] + [r['recommendations'] for r in g2]
    return []

problems = []
for rec in records:
    if len(rec['quote']) < 40:
        problems.append(('too short', rec['author'], rec['quote']))
    pool = source_text(rec)
    if not any(rec['quote'] in t for t in pool if t):
        problems.append(('not verbatim', rec['author'], rec['quote']))

if problems:
    for p in problems:
        print('PROBLEM:', p)
    raise SystemExit('verification failed')

with open(out_path, 'w', encoding='utf-8') as fh:
    json.dump(records, fh, ensure_ascii=False, indent=1)
print('OK, written', len(records), 'records to', out_path)
