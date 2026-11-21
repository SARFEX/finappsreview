import json, re, html, os, sys
sys.stdout.reconfigure(encoding='utf-8')

BASE = r'D:/Projects/finance-apps-directory/.tmp-webull'
OUT = r'D:/Projects/finance-apps-directory/data-site/opinions-raw/webull.json'

def load(fn):
    with open(os.path.join(BASE, fn), encoding='utf-8') as f:
        return json.load(f)

# ---------- helpers ----------
def cut_after(text, end_marker):
    """verbatim substring from start up to and INCLUDING end_marker (must occur once)."""
    i = text.find(end_marker)
    assert i != -1, f'end marker not found: {end_marker!r}'
    return text[:i + len(end_marker)]

def span(text, start_marker, end_marker):
    """verbatim substring from start_marker through end_marker inclusive."""
    a = text.find(start_marker)
    assert a != -1, f'start marker not found: {start_marker!r}'
    return cut_after(text[a:], end_marker)

records = []

def add(platform, url, author, date, quote, sentiment, topic):
    records.append({
        'platform': platform,
        'url': url,
        'author': author,
        'date': date,
        'quote': quote,
        'sentiment': sentiment,
        'topic': topic,
    })

# ---------- REDDIT ----------
def reddit_comment(fn, author, body_prefix=None):
    d = load(fn)
    fallback = None
    for c in d['data']:
        if c.get('author') == author:
            body = c.get('body') or ''
            if body_prefix:
                if body.startswith(body_prefix):
                    return c, body
            else:
                return c, body
            if fallback is None:
                fallback = (c, body)
    if fallback and not body_prefix:
        return fallback
    raise AssertionError(f'{author} not found in {fn}')

def rdate(ts):
    import datetime
    return datetime.datetime.fromtimestamp(float(ts)).strftime('%Y-%m-%d')

# 1. BEACHN2000 — r/Webull "are you happy" thread
c, b = reddit_comment('as_comments.json', 'BEACHN2000')
q = cut_after(b, 'The charting is great!')
add('reddit', 'https://www.reddit.com' + c['permalink'],
    c['author'], rdate(c['created_utc']), q, 'positive', 'watchlists and charting')

# 2. I_Got_Pennies — same thread
c, b = reddit_comment('as_comments.json', 'I_Got_Pennies')
add('reddit', 'https://www.reddit.com' + c['permalink'],
    c['author'], rdate(c['created_utc']), b, 'positive', 'overall experience and returns')

# 3. Low_Dress6063 — same thread
c, b = reddit_comment('as_comments.json', 'Low_Dress6063')
add('reddit', 'https://www.reddit.com' + c['permalink'],
    c['author'], rdate(c['created_utc']), b, 'negative', 'trading restrictions')

# 4. HighCirrus — same thread (desktop praised, mobile criticized)
c, b = reddit_comment('as_comments.json', 'HighCirrus')
q = span(b, 'I prefer the WeBull desktop app', 'The mobile app, IMHO, is cluttered with junk, promos and is not intuitive.')
add('reddit', 'https://www.reddit.com' + c['permalink'],
    c['author'], rdate(c['created_utc']), q, 'mixed', 'desktop vs mobile app')

# 5. GivesCredit — r/Webull "Is it worth it?"
c, b = reddit_comment('c_1mmxel3.json', 'GivesCredit')
add('reddit', 'https://www.reddit.com' + c['permalink'],
    c['author'], rdate(c['created_utc']), b, 'negative', 'customer support')

# 6. Mammoth-Yam-8004 — r/options
c, b = reddit_comment('c_1on4q9l.json', 'Mammoth-Yam-8004', body_prefix="Don't recommend after recent glitches")
add('reddit', 'https://www.reddit.com' + c['permalink'],
    c['author'], rdate(c['created_utc']), b, 'negative', 'outage and order reliability')

# 7. Few_Scratch_2376 — r/Webull trust thread
c, b = reddit_comment('c_1copr5v.json', 'Few_Scratch_2376')
add('reddit', 'https://www.reddit.com' + c['permalink'],
    c['author'], rdate(c['created_utc']), b, 'positive', 'trust and safety of funds')

# 8. Fijijifi — r/personalfinance inactivity fee thread (OP)
opf = load('pf_posts.json')
op = next(p for p in opf['data'] if p['id'] == '1uwd6zq')
assert op['author'] == 'Fijijifi'
b = op['selftext'] or ''
q = span(b, '"On August 1, 2026', 'Elimination of the PDT Rule & Account Updates".')
add('reddit', 'https://www.reddit.com' + op['permalink'],
    op['author'], rdate(op['created_utc']), q, 'negative', 'inactivity fee')

# 9. Maybe_Awesome22 — same thread
c, b = reddit_comment('c_1uwd6zq.json', 'Maybe_Awesome22')
q = cut_after(b, 'not user friendly or intuitive in any way.')
q = q + ' ' + span(b, 'Well I got the email stating', 'Well I got the email stating they will start charging $5 a month.')
add('reddit', 'https://www.reddit.com' + c['permalink'],
    c['author'], rdate(c['created_utc']), q, 'negative', 'usability and inactivity fee')

# 10. PilotPerkins — r/Daytrading OP
d = load('pids.json')
op = next(p for p in d['data'] if p['id'] == '1vel9z6')
b = op['selftext'] or ''
q = span(b, 'I\u2019ve never felt like a company', 'denied exit on the sell side until I used Webull.')
add('reddit', 'https://www.reddit.com/r/Daytrading/comments/1vel9z6/is_webull_a_scam_or_a_good_platform_my_experience/',
    op['author'], rdate(op['created_utc']), q, 'negative', 'order fills and exits')

# 11. analsuxs — r/personalfinance OP
op2 = next(p for p in opf['data'] if p['id'] == '1x7455a')
assert op2['author'] == 'analsuxs'
b = op2['selftext'] or ''
q = span(b, 'I\u2019ve been trading on Webull', 'but i want to feel safer having a larger sum of money with a United States owned brokerage instead.')
q = re.sub(r'\s+', ' ', q).strip()  # collapse newlines introduced by the span, keep words intact
add('reddit', 'https://www.reddit.com' + op2['permalink'],
    op2['author'], rdate(op2['created_utc']), q, 'mixed', 'ownership and trust')

# ---------- APP STORE ----------
as_feed_url = 'https://itunes.apple.com/us/rss/customerreviews/id=1179213067/sortby=mostrecent/json'
entries = load('as1.json')['feed']['entry']

def app_review(author):
    for e in entries:
        if e['author']['name']['label'] == author:
            return e
    raise AssertionError('not found: ' + author)

def adate(e):
    return e['updated']['label'][:10]

# 12. Manikese
e = app_review('Manikese')
add('appstore', as_feed_url, e['author']['name']['label'], adate(e), e['content']['label'], 'positive', 'charting and analytics')

# 13. Amaka Nnajiofor
e = app_review('Amaka Nnajiofor')
add('appstore', as_feed_url, e['author']['name']['label'], adate(e), e['content']['label'], 'positive', 'ease of use for beginners')

# 14. Fmdjfjgdidkdjfifjfjcifjf
e = app_review('Fmdjfjgdidkdjfifjfjcifjf')
add('appstore', as_feed_url, e['author']['name']['label'], adate(e), e['content']['label'], 'negative', 'withdrawals and support')

# 15. RNmtbr
e = app_review('RNmtbr')
q = cut_after(e['content']['label'], 'and they are on the list of options that trade in those hours.')
add('appstore', as_feed_url, e['author']['name']['label'], adate(e), q, 'mixed', 'extended-hours options trading')

# ---------- TRUSTPILOT (Wayback snapshot) ----------
tp_url = 'https://web.archive.org/web/20251212230011/https://www.trustpilot.com/review/webull.com'
tp_html = open(os.path.join(BASE, 'tp_wb.html'), encoding='utf-8', errors='replace').read()
arts = re.split(r'<article', tp_html)[1:]

def tp_review(name, date_iso, start_marker, end_marker=None):
    """Extract verbatim review text from the archived Trustpilot page.
    The page contains each review twice (carousel card + main card); pick the longest extract."""
    best = None
    for a in arts:
        if f'aria-label="Info for {html.escape(name)}"' not in a:
            continue
        dt = re.search(r'datetime="([^"]+)"', a)
        assert dt and dt.group(1).startswith(date_iso), (name, dt.group(1) if dt else None)
        t = re.sub(r'<[^>]+>', ' ', a)
        t = html.unescape(t)
        t = re.sub(r'\s+', ' ', t)
        i = t.find(start_marker)
        if i == -1:
            continue
        seg = t[i:]
        for stop in ['See more', 'Date of experience']:
            j = seg.find(stop)
            if j != -1:
                seg = seg[:j]
        seg = seg.strip()
        if end_marker and end_marker in seg:
            seg = cut_after(seg, end_marker)
        if best is None or len(seg) > len(best):
            best = seg
    assert best, 'reviewer not found or marker missing: ' + name
    return best

# 16. D Paul (5★)
q = tp_review('D Paul', '2025-11-21', 'I personally think Webull is the best brokerage app',
              end_marker='It gives you every piece of data or information you can possibly ask for in one platform.')
add('trustpilot', tp_url, 'D Paul', '2025-11-21', q, 'positive', 'platform data and tools')

# 17. J Morgan (1★)
q = tp_review('J Morgan', '2025-10-20', 'I wish I could give them zero stars. Friday',
              end_marker='Do not use this company!')
add('trustpilot', tp_url, 'J Morgan', '2025-10-20', q, 'negative', 'outage and customer service')

# 18. Billy Fain (1★)
q = tp_review('Billy Fain', '2025-10-24', 'I have been around this game for over twenty years',
              end_marker="like that fixes everything. It doesn't.")
add('trustpilot', tp_url, 'Billy Fain', '2025-10-24', q, 'negative', 'customer support')

# 19. Gone Gom (1★)
q = tp_review('Gone Gom', '2025-11-04', 'Its a fraud firm trying to dupe customers.',
              end_marker='goes down in case of shorting')
add('trustpilot', tp_url, 'Gone Gom', '2025-11-04', q, 'negative', 'order execution')

# ---------- WRITE ----------
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

print('records:', len(records))
from collections import Counter
print(Counter(r['platform'] for r in records))
print(Counter(r['sentiment'] for r in records))
print('---- quotes for verification ----')
for r in records:
    print('###', r['platform'], '|', r['author'], '|', r['date'], '|', r['sentiment'])
    print(r['quote'])
    print()
