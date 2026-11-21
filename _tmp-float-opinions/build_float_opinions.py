# Build data-site/opinions-raw/float.json from verified sources:
# - reddit quotes verified verbatim against arctic-shift archived comment bodies
# - trustpilot quotes from https://www.trustpilot.com/review/floatapp.com (+?page=2), fetched 2026-11-12
# - capterra quotes from https://www.capterra.com/p/226486/Float-Cash-Flow/reviews/, fetched 2026-11-12
import json, re, sys, datetime, os

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'D:/Projects/finance-apps-directory/_tmp-float-opinions'
OUT  = r'D:/Projects/finance-apps-directory/data-site/opinions-raw/float.json'

def load(fn):
    return json.load(open(os.path.join(BASE, fn), encoding='utf-8'))['data']

def get_comment(fn, cid):
    for r in load(fn):
        if r['id'] == cid:
            return r
    raise SystemExit('comment not found: ' + cid)

def mdstrip(t):
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)          # [text](url) -> text
    t = t.replace('\\*', '\x00').replace('**', '').replace('\x00', '*')
    t = t.replace('\\-', '-')
    t = re.sub(r'\s+', ' ', t)
    return t.strip()

def canon(t):
    """1:1 char normalization for matching: typographic -> ascii, lowercase."""
    table = str.maketrans({
        '\u2018': "'", '\u2019': "'", '\u02bc': "'",
        '\u201c': '"', '\u201d': '"',
        '\u2013': '-', '\u2014': '-', '\u2212': '-',
        '\u00a0': ' ',
    })
    return t.translate(table).lower()

def collapse_with_map(t):
    """Collapse whitespace runs to single spaces, keep index map into original."""
    out, idxmap = [], []
    i, n = 0, len(t)
    while i < n:
        if t[i].isspace():
            j = i
            while j < n and t[j].isspace():
                j += 1
            out.append(' '); idxmap.append((i, j)); i = j
        else:
            out.append(t[i]); idxmap.append((i, i + 1)); i += 1
    return ''.join(out), idxmap

def extract_verbatim(body_md, quote_approx):
    """Find quote_approx in body_md (markdown-stripped) under 1:1 normalization
    and return the EXACT source substring."""
    coll, idxmap = collapse_with_map(body_md)
    q_coll, _ = collapse_with_map(quote_approx)
    cn_coll, cn_q = canon(coll), canon(q_coll)
    pos = cn_coll.find(cn_q)
    if pos < 0:
        return None
    start = idxmap[pos][0]
    end = idxmap[pos + len(cn_q) - 1][1]
    return body_md[start:end]

def dt(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.UTC).strftime('%Y-%m-%d')

def reddit_rec(fn, cid, quote, sentiment, topic):
    c = get_comment(fn, cid)
    body = mdstrip(c['body'])
    exact = extract_verbatim(body, quote)
    if exact is None:
        raise SystemExit('QUOTE NOT VERBATIM in %s:\n want: %s\n body: %s' % (cid, quote, body[:400]))
    return {
        'platform': 'reddit',
        'url': 'https://www.reddit.com' + c['permalink'],
        'author': c['author'],
        'date': dt(c['created_utc']) + ' (comment date from arctic-shift archive of the Reddit API)',
        'quote': exact,
        'sentiment': sentiment,
        'topic': topic,
    }

TP1 = 'https://www.trustpilot.com/review/floatapp.com'
TP2 = 'https://www.trustpilot.com/review/floatapp.com?page=2'
CAP = 'https://www.capterra.com/p/226486/Float-Cash-Flow/reviews/'

def tp_rec(url, date, author, quote, sentiment, topic):
    return {'platform': 'trustpilot', 'url': url, 'author': author,
            'date': date + ' ("Date of experience" shown on the review page)',
            'quote': re.sub(r'\s+', ' ', quote).strip(), 'sentiment': sentiment, 'topic': topic}

def cap_rec(author, date, quote, sentiment, topic):
    return {'platform': 'capterra', 'url': CAP, 'author': author,
            'date': date + ' (review date shown on the Capterra page)',
            'quote': re.sub(r'\s+', ' ', quote).strip(), 'sentiment': sentiment, 'topic': topic}

recs = []

# ---------------- Reddit (5) ----------------
recs.append(reddit_rec('th_9zzo1h.json', 'eadn1by',
    "I used Excel for cash flow forecasting for a few years and it was great but I ended up moving to Float because I was paranoid that I'd make a mistake, copy the wrong formula and overspend.\n\nI really wouldn't run a company's accounts from Excel though.",
    'positive', 'moved from Excel to Float for cash flow forecasting at a tech startup'))

recs.append(reddit_rec('th_lq2z51.json', 'gpp6ssg',
    "If you're curious, we're ending up somewhere between Dryrun (fucking stellar, amazing forecasting capability) and Float (simpler, fewer options).",
    'mixed', 'choosing between Dryrun and Float for cash flow forecasting (Float: simpler, fewer options)'))

recs.append(reddit_rec('th_1g5nf8x.json', 'lsiwebq',
    "One client I worked with use a software called Float Cash Flow Forecasting which seemed to do the job. However if you really want to get to grips with understanding your cash flow, then creating it and managing it in excel would be my choice.",
    'mixed', 'client used Float for cash flow forecasting; commenter still prefers a hand-built Excel model'))

recs.append(reddit_rec('th_1cqovns.json', 'l41a2zz',
    "I primarily use Float and Syft (syftapps.com) for cash flow and KPI's. Both pretty reasonably priced and have live connections into your qbo account.",
    'positive', 'a QBO ProAdvisor\'s primary cash flow tools: Float and Syft (live QBO connections, reasonable price)'))

recs.append(reddit_rec('th_1iyel6o.json', 'mevr9qh',
    "Float – Great for cash flow forecasting with team-based labeling. Works with QuickBooks & Xero.",
    'positive', 'listed as an option for Xero departmental budgeting / multi-team expense tracking'))

# ---------------- Trustpilot (8) ----------------
recs.append(tp_rec(TP2, '2019-02-17', '',
    "The QB integration is nice, but how Float handles actual income and expenses versus budgets is useless for day-to-day or week-to-week forecasting. For example, budgeting income can be very specific in Float, with multiple streams possible to enter by date and amount projected. However, when actual income comes in, Float spreads the allocation of that income across every income budget you have.",
    'negative', 'actual-vs-budget allocation spreads income across all budget streams, breaking intramonth forecast accuracy (review titled "Don\'t use for day-to-day or week-to-week forecasting")'))

recs.append(tp_rec(TP1, '2020-11-30', '',
    "This service was purchased by an ex employee prior to leaving the company, never used and cancelled once identified, full payments taken by Float and when raised with Floats JG told she's sorry we missed the reminder and closed the complaint. Be very aware of this company's ethics. So disappointing.",
    'negative', 'billing of a cancelled, never-used subscription and complaint handling (review titled "No use, no refund policy.")'))

recs.append(tp_rec(TP1, '2023-11-22', '',
    "Useful for forecasting but changing your monthly budget can be a pain if you have variable outgoings - definitely more suited for organisations with regular cashflow.",
    'mixed', 'works well for regular cashflow; painful budget edits for variable outgoings (review titled "Useful if you have regular cashflow…")'))

recs.append(tp_rec(TP1, '2024-02-14', '',
    "I tried a bunch of cash flow apps and it was immediatley clear that this is the one, head and shoulders. It just pulled all the right data, minimal setup - up and running in moments.",
    'positive', 'preferred over other cash flow apps after trial; fast setup (review titled "immediately knew this was the one..."; typo "immediatley" is in the original)'))

recs.append(tp_rec(TP1, '2023-11-22', '',
    "Wish i had had this years ago. It makes day to day forecasting so straightforward. Yes, you can spend weeks building your own models in spreadsheets, but with Float you don't have to, and neither do you have the doubt that there is a 'nit' in the calculation.",
    'positive', 'replaces hand-built spreadsheet models with less doubt about calculation errors'))

recs.append(tp_rec(TP2, '2019-05-13', '',
    "Business critical, excellent software, worth its weight in gold. I've previously tried to manage cashflow in Excel via exports from Freeagent and it's just miserable: time consuming and inaccurate. The new Float is everything I could have hoped for in a cash flow planning tool and more.",
    'positive', 'replaced FreeAgent-to-Excel cashflow exports; invoice payment dates and daily breakdown highlighted (review titled "Business critical")'))

recs.append(tp_rec(TP2, '2019-03-05', '',
    "This is a simply phenomenal tool for cash flow projections, management, and understanding. I was using a google doc to follow cash flow issues, and it was a mess. Within a few minutes of getting set up in Float App, I had more insights into our current financial situation than ever before.",
    'positive', 'switch from a Google doc for QBO cash flow projections; trial experience (review titled "Simply phenomenal tool for cash flow projection from QBO")'))

recs.append(tp_rec(TP2, '2017-08-17', 'Simon Zaiko (name signed in the review text; Finance Director, JDZ Electrical)',
    "Once you have taken the time and effort to load all of your invoices and bills into Xero with the correct payment terms (which you should do anyway), Float will give you an accurate picture of how much cash you will have on hand, and in the future. I find the interface very easy to use and the scenario planning is a really useful tool if you need to demonstrate the financial capacity to banks or investors.",
    'positive', '12+ months of use for a construction company; scenario planning for banks/investors (review titled "Xero Cashlow Made Easy")'))

# ---------------- Capterra (4) ----------------
recs.append(cap_rec('Alexandra K. (Bookkeeper/Finance Team Member, Accounting, 2-10 employees)', '2022-10-11',
    "Historical graphs show actuals, not a great way to see variance. And forecast planning based on numbers not per headcount or any other fancier features. But for the price point this is a straightforward great tool.",
    'mixed', 'good value for small businesses, but limited variance views and no headcount-based planning (review titled "Cheaper less powerful tool but gets the job done"; Capterra-labeled incentivized review)'))

recs.append(cap_rec('Geoff P. (CEO, Airlines/Aviation; used a free trial)', '2020-05-08',
    "In this time of covid 19 I feel the cash flow display is way to long its showing 20 months and I only want it to show 6, maybe it does it but I can find how to shorten it. At this time I have given up on the reporting section maybe I will come back to it later.",
    'negative', 'found the reporting section too hard to use and gave up on it; videos and display length criticized (review titled "First time using Cash Flow Forecasting")'))

recs.append(cap_rec('Adam H. (CEO, Internet; 2+ years of use)', '2019-05-07',
    "We use Float every day and is the best Cash Flow software we tried when evaluating - it gets slow but regular updates and the support team are relatively responsive. It's not cheap but we feel the ROI is completely worth it.",
    'mixed', 'daily use for 2+ years; praises ROI and support, notes slow updates and high price (review titled "Big time and money saver - Daily cashflow particularly useful")'))

recs.append(cap_rec('Marcus E. (Verified LinkedIn User; Founder, Marketing and Advertising, self-employed)', '2020-06-30',
    "I've found it a little confusing getting to grips with budgets vs actual forecasts... some aspects of the interface could be a little clearer. It's also a little frustrating being limited on editing the expense categories",
    'negative', 'budgets vs actuals confusing; expense category editing limited (review titled "This is one of the most useful tools we have" - overall rating 4/5, quote is from its Cons section)'))

# ---------------- validate ----------------
for r in recs:
    assert set(r) == {'platform', 'url', 'author', 'date', 'quote', 'sentiment', 'topic'}, r
    assert r['platform'] in ('reddit', 'appstore', 'googleplay', 'trustpilot', 'g2', 'capterra', 'forum'), r
    assert r['sentiment'] in ('positive', 'negative', 'mixed', 'neutral'), r
    assert len(r['quote']) >= 40, ('quote too short', r['quote'])

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(recs, f, ensure_ascii=False, indent=2)

from collections import Counter
print('records:', len(recs), '->', OUT)
print('by platform:', dict(Counter(r['platform'] for r in recs)))
print('by sentiment:', dict(Counter(r['sentiment'] for r in recs)))
print('min quote len:', min(len(r['quote']) for r in recs))
