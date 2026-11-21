"""Build data-site/opinions-raw/h-r-block.json by pulling quotes verbatim from fetched sources."""
import json, re, datetime, html as H

FETCH = 'D:/Projects/finance-apps-directory/.tmp-hrb/fetch'
OUT = 'D:/Projects/finance-apps-directory/data-site/opinions-raw/h-r-block.json'

def clean_rd(body):
    b = body.replace('&gt;', '>').replace('&amp;', '&')
    b = re.sub(r'\[(.+?)\]\(https?://[^)]+\)', r'\1', b)
    b = b.replace('\r\n', '\n').replace('\n', ' ')
    return re.sub(r'\s+', ' ', b).strip()

# ---------- Reddit ----------
def get_comment(tree_file, author, must_contain):
    d = json.load(open(f'{FETCH}/{tree_file}', encoding='utf-8'))
    found = []
    def walk(node):
        for item in node.get('data', []):
            if not isinstance(item, dict):
                continue
            c = item.get('data', {}) if isinstance(item.get('data'), dict) else item
            if isinstance(c, dict) and c.get('author') == author and c.get('body'):
                found.append(c)
            reps = c.get('replies')
            if isinstance(reps, dict):
                walk(reps)
    walk(d)
    for c in found:
        b = clean_rd(c['body'])
        if must_contain in b:
            return c, b
    raise SystemExit(f'COMMENT NOT FOUND: {author} / {must_contain[:50]}')

def span(text, anchor, n):
    start = text.find(anchor)
    seg = text[start:]
    parts = re.split(r'(?<=[.!?]) +', seg)
    return ' '.join(parts[:n]).strip()

def rd_utc(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime('%Y-%m-%d')

records = []

def add(platform, url, author, date, quote, sentiment, topic):
    assert len(quote) >= 40, (author, len(quote))
    records.append({
        'platform': platform,
        'url': url,
        'author': author,
        'date': date,
        'quote': quote,
        'sentiment': sentiment,
        'topic': topic,
    })

# --- Reddit picks: (tree_file, author, anchor substring of the quote, sentiment, topic)
RD = [
    ('tree_1ioov84.json', 'PerilousGhostt', 'Use the HRB Tax Prep App', 'positive', 'DIY app saves money, smooth process'),
    ('tree_1ioov84.json', 'CommuterChick', 'I use the software', 'positive', 'software reliability over 5 years'),
    ('tree_1i594ay.json', 'drew_eckhardt2', 'Data residency', 'positive', 'works well and cheap for a desktop user'),
    ('tree_1ioov84.json', 'Inevitable-Library-6', "I've used H&R Block for several years", 'mixed', 'long-time user seeing slower updates'),
    ('tree_1ioov84.json', 'NumerousFootball', 'Perhaps HRB is ok for simpler tax returns', 'negative', 'advanced forms and in-product help quality'),
    ('tree_1085tad.json', 'Jumpita', 'My husband and I used HR Block Expats in 2020, and it was a nightmare', 'negative', 'expat online advisor service errors'),
]

PERMALINKS = {
    '1ioov84': 'https://www.reddit.com/r/hrblock/comments/1ioov84/whats_everyones_experience_with_hrb_and_tax/',
    '1i594ay': 'https://www.reddit.com/r/tax/comments/1i594ay/why_are_you_still_using_turbotax_andor_hr_block/',
    '1sh1y14': 'https://www.reddit.com/r/hrblock/comments/1sh1y14/hr_block_online_is_useless_if_youve_ever_gone_to/',
    '1085tad': 'https://www.reddit.com/r/expats/comments/1085tad/anyone_familiar_with_hr_blocks_online_tax_filing/',
}

for tree_file, author, anchor, sentiment, topic in RD:
    tid = tree_file.replace('tree_', '').replace('.json', '')
    c, body = get_comment(tree_file, author, anchor)
    n = 3 if author == 'NumerousFootball' else (2 if author == 'Jumpita' else 3)
    quote = span(body, anchor, n)
    add('reddit', PERMALINKS[tid], author, rd_utc(c['created_utc']), quote, sentiment, topic)

# OP selftext record (Cast_Iron_Gamer)
p = json.load(open(f'{FETCH}/post_1sh1y14.json', encoding='utf-8'))['data'][0]
op_body = clean_rd(p['selftext'])
add('reddit', PERMALINKS['1sh1y14'], p['author'], rd_utc(p['created_utc']),
    span(op_body, 'Well, now their software is stuck in the Tax Pro mode', 2), 'negative',
    'online account locked in Tax Pro mode')

# ---------- Google Play ----------
h = open(f'{FETCH}/gp_hrb.html', encoding='utf-8', errors='ignore').read()
blocks = re.findall(r"AF_initDataCallback\((.*?)\);", h, re.S)
b = blocks[8]
m = re.search(r"data:(\[.*\]), sideChannel", b, re.S) or re.search(r"data:(\[.*\]),sideChannel", b, re.S)
gp = json.loads(m.group(1))[0]
GP_URL = 'https://play.google.com/store/apps/details?id=com.hrblock.AtHome&hl=en&gl=us'

def gp_find(author, anchor):
    for r in gp:
        if r[1][0] == author and anchor in r[4]:
            ts = r[5][0]
            d = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime('%Y-%m-%d')
            return r[4], d, r[2]
    raise SystemExit(f'GP review not found: {author} / {anchor[:40]}')

GP = [
    ('Connie Rich', 'The app is okay at best', 3, 'negative', 'customer support unreachable'),
    ('Steven Droddy', 'And then stated state returns would be free', 3, 'negative', "hidden fees in the 'free' edition"),
    ('A Google user', "I've used h&r block to complete and file", 2, 'positive', 'simple document-scan filing, 3 years of use'),
]
for author, anchor, nsent, sentiment, topic in GP:
    text, d, rating = gp_find(author, anchor)
    start = text.find(anchor)
    seg = text[start:]
    parts = re.split(r'(?<=[.!?]) +', seg)
    quote = ' '.join(parts[:nsent]).strip()
    add('googleplay', GP_URL, author, d, quote, sentiment, topic)

# ---------- App Store ----------
as_reviews = []
for pg in (1, 2):
    d = json.load(open(f'{FETCH}/itunes_p{pg}.json', encoding='utf-8'))
    entries = d.get('feed', {}).get('entry', [])
    if isinstance(entries, dict):
        entries = [entries]
    as_reviews.extend(entries)

AS_URL = 'https://apps.apple.com/us/app/h-r-block-tax-prep-file-taxes/id482050344'

def as_find(author, anchor):
    for e in as_reviews:
        if e['author']['name']['label'] == author and anchor in e['content']['label']:
            return e['content']['label'], e.get('updated', {}).get('label', '')[:10]
    raise SystemExit(f'AS review not found: {author} / {anchor[:40]}')

AS = [
    ('Kat A. Black', 'This app is awesome', 3, 'positive', 'free filing and low-cost pro help'),
    ('MarvinGandis', 'H&R Block Tax Prep made filing my taxes', 2, 'positive', 'fast and stress-free filing'),
    ('AJ42 Designer', 'I like the option to keep things secure', 4, 'mixed', 'good tools, tax-day server failures'),
    ('MCMcIntosh', 'They should allow you to buy Deluxe', 3, 'negative', 'forced Deluxe upgrade for HSA'),
]
for author, anchor, nsent, sentiment, topic in AS:
    text, d = as_find(author, anchor)
    text = text.replace('\n', ' ')
    start = text.find(anchor)
    seg = text[start:]
    parts = re.split(r'(?<=[.!?]) +', seg)
    quote = ' '.join(parts[:nsent]).strip()
    add('appstore', AS_URL, author, d, quote, sentiment, topic)

json.dump(records, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('WROTE', len(records), 'records to', OUT)
for r in records:
    print(r['platform'], '|', r['author'], '|', r['date'], '|', r['sentiment'], '|', len(r['quote']), 'chars')
