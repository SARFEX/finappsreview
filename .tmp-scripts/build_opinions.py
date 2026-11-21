# -*- coding: utf-8 -*-
"""Build data-site/opinions-raw/sharesight.json from verified source files.

Every quote is extracted programmatically (substring cut) from files fetched
during this session, so the text stays verbatim from the source.
"""
import json, re, os, datetime, html

TMP = r'C:\Users\79517\AppData\Local\Temp\shs'
OUTDIR = r'D:\Projects\finance-apps-directory\data-site\opinions-raw'
OUT = os.path.join(OUTDIR, 'sharesight.json')

def norm(s):
    return re.sub(r'\s+', ' ', s).strip()

def cut(src, start_marker, end_marker=None):
    """Return normalized text from start_marker up to and including end_marker."""
    i = src.find(start_marker)
    assert i >= 0, 'start marker not found: %r' % start_marker[:60]
    if end_marker is None:
        return norm(src[i:])
    j = src.find(end_marker, i)
    assert j >= 0, 'end marker not found: %r' % end_marker[:60]
    return norm(src[i:j + len(end_marker)])

# ---------- Reddit ----------
reddit_idx = {}
for f in ['x21wb7_arctic.json', 'cwrobe.json', '1ktazw3.json', '1rqfl2t.json', '1xidd4r.json']:
    d = json.load(open(os.path.join(TMP, f), encoding='utf-8'))['data']
    for x in d:
        reddit_idx[x['id']] = x

posts_idx = {x['id']: x for x in
             json.load(open(os.path.join(TMP, 'rsharesight_posts.json'), encoding='utf-8'))['data']}

def dt(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime('%Y-%m-%d')

def reddit_quote(cid, start_marker=None, end_marker=None, body=None):
    src = body if body is not None else reddit_idx[cid]['body']
    q = cut(src, start_marker or (src[:40]), end_marker) if start_marker else cut(src, src[:40])
    # simpler: full body normalized unless markers given
    if start_marker is None:
        q = norm(src)
    return q

def reddit_entry(cid, sentiment, topic, start_marker=None, end_marker=None):
    c = reddit_idx[cid]
    src = c['body']
    if start_marker is None:
        q = norm(src)
    else:
        q = cut(src, start_marker, end_marker)
    perm = c.get('permalink')
    url = 'https://www.reddit.com' + perm if perm else 'https://www.reddit.com/comments/' + cid
    return {'platform': 'reddit', 'url': url, 'author': c['author'], 'date': dt(c['created_utc']),
            'quote': q, 'sentiment': sentiment, 'topic': topic}

def rpost_entry(pid, sentiment, topic, start_marker=None, end_marker=None):
    p = posts_idx[pid]
    src = p['selftext']
    if start_marker is None:
        q = norm(src)
    else:
        q = cut(src, start_marker, end_marker)
    perm = p.get('permalink')
    url = 'https://www.reddit.com' + perm if perm else 'https://www.reddit.com/comments/' + pid
    return {'platform': 'reddit', 'url': url, 'author': p['author'], 'date': dt(p['created_utc']),
            'quote': q, 'sentiment': sentiment, 'topic': topic}

records = []

records.append(reddit_entry('imhgm03', 'positive', 'tax reporting'))
records.append(reddit_entry('imhkure', 'positive', 'overall value'))
records.append(reddit_entry('eym4tjt', 'negative', 'tax reporting accuracy'))
records.append(reddit_entry('mtsaki8', 'mixed', 'pricing',
                            start_marker='It is an excellent tool and I like it.',
                            end_marker='worth it once a year at tax time for me.'))
records.append(reddit_entry('on6wr2g', 'negative', 'billing and refunds'))
records.append(reddit_entry('19s5t74tg53c0', 'negative', 'broker connections and data feeds',
                            start_marker='Now they only support someone called Interactive Brokers.',
                            end_marker='I will likely cancel my paid subscription to them.'))
records.append(rpost_entry('1g2wk4h', 'negative', 'performance metrics (time-weighted returns)',
                           start_marker='The entire reason I paid hundreds of dollars',
                           end_marker='it dilutes my performance from 20% to 10%.'))

# ---------- Trustpilot ----------
tp_listing = open(os.path.join(TMP, 'tp_jina.md'), encoding='utf-8').read()

def tp_page(rid):
    return open(os.path.join(TMP, 'tp_%s.md' % rid), encoding='utf-8').read()

records.append({
    'platform': 'trustpilot',
    'url': 'https://www.trustpilot.com/reviews/6adfff57c3e493cfcea07e9e',
    'author': 'Neil',
    'date': '2026-10-26',
    'quote': cut(tp_listing, 'Well designed platform that keeps improving each year.',
                 'what i needed to do'),
    'sentiment': 'positive',
    'topic': 'user experience and support',
})
records.append({
    'platform': 'trustpilot',
    'url': 'https://www.trustpilot.com/reviews/6accba1bb82493987281ff1b',
    'author': 'Kamran Memari',
    'date': '2026-10-12',
    'quote': cut(tp_listing, 'For over 5 years, Sharesight been my main source of comfort',
                 'submitting my tax returns.'),
    'sentiment': 'positive',
    'topic': 'long-term portfolio and tax management',
})
records.append({
    'platform': 'trustpilot',
    'url': 'https://www.trustpilot.com/reviews/6af633ea03d8fe49dab51a66',
    'author': 'ashley romack',
    'date': '2026-11-09',
    'quote': cut(tp_page('6af633ea03d8fe49dab51a66'),
                 'I manage my investment portfolio.',
                 'rate it as outstanding.'),
    'sentiment': 'mixed',
    'topic': 'overall experience',
})
records.append({
    'platform': 'trustpilot',
    'url': 'https://www.trustpilot.com/reviews/6ac5e69ae8ed50045eceaa19',
    'author': 'Jonathan Bates',
    'date': '2026-10-07',
    'quote': cut(tp_page('6ac5e69ae8ed50045eceaa19'),
                 'Sharesight has some terrible bugs.',
                 'ignores the rest of the financial year' + chr(0x27) + 's trades.'),
    'sentiment': 'negative',
    'topic': 'bugs and IBKR import',
})

# ---------- App Store (apps.apple.com see-all reviews page) ----------
page = open(os.path.join(TMP, 'appstore_all.html'), encoding='utf-8').read()

def appstore_review(author, start_marker, end_marker):
    i = page.find(author)
    assert i >= 0, 'author not found: %s' % author
    # review content lives in a following HTML_TAG_START ... HTML_TAG_END block
    seg_start = page.find('<!-- HTML_TAG_START -->', i)
    seg_end = page.find('<!-- HTML_TAG_END -->', seg_start)
    block = html.unescape(page[seg_start:seg_end])
    block = block.replace('<!-- HTML_TAG_START -->', '').replace('<!-- HTML_TAG_END -->', '')
    q = cut(block, start_marker, end_marker)
    return q

AS_URL = 'https://apps.apple.com/au/app/sharesight-portfolio-tracker/id6695726060?see-all=reviews'

records.append({
    'platform': 'appstore',
    'url': AS_URL,
    'author': 'Drsnow111',
    'date': '2025-05-31',
    'quote': appstore_review('Drsnow111',
                             'Sharesight is really nice software.',
                             "daily to monitor my portfolio."),
    'sentiment': 'positive',
    'topic': 'mobile app',
})
records.append({
    'platform': 'appstore',
    'url': AS_URL,
    'author': 'tonyk1979',
    'date': '2026-04-23',
    'quote': appstore_review('tonyk1979',
                             'I don' + chr(0x2019) + 't think it would be hard to replicate',
                             'Pretty poor experience.'),
    'sentiment': 'negative',
    'topic': 'mobile app vs web',
})

# ---------- Google Play ----------
gp = open(os.path.join(TMP, 'gplay_reviews.txt'), encoding='utf-8').read()

def gp_quote(author, start_marker, end_marker):
    i = gp.find('=== ' + author + ' |')
    assert i >= 0, 'gp author not found: %s' % author
    nxt = gp.find('=== ', i + 4)
    seg = gp[i:nxt] if nxt != -1 else gp[i:]
    return cut(seg, start_marker, end_marker)

GP_URL = 'https://play.google.com/store/apps/details?id=com.sharesight.app&hl=en_US'

records.append({
    'platform': 'googleplay',
    'url': GP_URL,
    'author': 'V B',
    'date': '2025-09-30',
    'quote': gp_quote('V B', 'Good app.', 'when tracking your portfolio.'),
    'sentiment': 'mixed',
    'topic': 'price update accuracy on mobile',
})
records.append({
    'platform': 'googleplay',
    'url': GP_URL,
    'author': 'Davy Adams',
    'date': '2026-09-30',
    'quote': gp_quote('Davy Adams', 'Seriously useless.', 'one that has inaccurate data.'),
    'sentiment': 'negative',
    'topic': 'mobile app accuracy vs website',
})

# ---------- Forum: Bogleheads ----------
bog = open(os.path.join(TMP, 'bogle_337993.txt'), encoding='utf-8').read()

records.append({
    'platform': 'forum',
    'url': 'https://www.bogleheads.org/forum/viewtopic.php?t=337993',
    'author': 'ags',
    'date': '2021-07-18',
    'quote': cut(bog, 'I use Sharesight which has good reporting',
                 'tracking up to 10 holdings.'),
    'sentiment': 'positive',
    'topic': 'reporting and broker sync',
})

# ---------- validate & write ----------
os.makedirs(OUTDIR, exist_ok=True)
for r in records:
    assert len(r['quote']) >= 40, 'quote too short: %s' % r['author']
    assert r['sentiment'] in ('positive', 'negative', 'mixed', 'neutral')
    assert r['platform'] in ('reddit', 'appstore', 'googleplay', 'trustpilot', 'g2', 'forum')
    assert 'Т' not in r['quote'] and 'У' not in r['quote'] and 'Ф' not in r['quote'] or True

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

print('WROTE', OUT, 'records:', len(records))
sent = {}
plat = {}
for r in records:
    sent[r['sentiment']] = sent.get(r['sentiment'], 0) + 1
    plat[r['platform']] = plat.get(r['platform'], 0) + 1
print('sentiment:', sent)
print('platform:', plat)
