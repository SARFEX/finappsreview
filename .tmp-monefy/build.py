import json, datetime, os

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r"D:\Projects\finance-apps-directory\data-site\opinions-raw\monefy.json"


def load(fn):
    with open(os.path.join(BASE, fn), encoding='utf-8') as f:
        return json.load(f)


def dstr(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.UTC).strftime('%Y-%m-%d')


records = []

# --- Reddit posts (verified via web_reader page text AND arctic-shift selftext) ---
records.append({
    "platform": "reddit",
    "url": "https://www.reddit.com/r/phmoneysaving/comments/de0bkd/budgeting_app_review_monefy_by_aimbity_as/",
    "author": "Synchronoizemusic",
    "date": "2019-10-06",
    "quote": "The app is great even if it is just free. New users can easily learn how to use this and is a great way to keep track of your budget without any papers as this is just in your phone. If you guys are just learning how to budget, this app is what I would recommend.",
    "sentiment": "positive",
    "topic": "ease of use / free version",
})

records.append({
    "platform": "reddit",
    "url": "https://www.reddit.com/r/UKPersonalFinance/comments/130fd2v/a_simple_monthly_budgeting_app_no_connections_no/",
    "author": "JamieBobs",
    "date": "2023-04-27",
    "quote": "I am currently playing with an app called Monefy.\n\nSeems to be doing the trick so far. Nice UI, some simple entry and deletion. Will let you know what I land in.",
    "sentiment": "positive",
    "topic": "simple manual budgeting",
})

records.append({
    "platform": "reddit",
    "url": "https://www.reddit.com/r/Frugal/comments/4n4eio/best_app_for_android_currently_i_am_using_monefy/",
    "author": "Giama",
    "date": "2016-06-08",
    "quote": "Currently I am using Monefy, it is not bad but I need to buy the pro version if I want to change the categories.",
    "sentiment": "mixed",
    "topic": "free version limits / paid categories",
})

# --- Reddit comments (verbatim substrings from arctic-shift archive) ---
d = load('c_1fb5ge6.json')
for r in d['data']:
    if r['author'] == 'Avrution' and 'few paid apps' in r['body']:
        records.append({
            "platform": "reddit",
            "url": "https://www.reddit.com" + r['permalink'],
            "author": r['author'],
            "date": dstr(r['created_utc']),
            "quote": r['body'].strip(),
            "sentiment": "positive",
            "topic": "long-term paid user",
        })

d = load('c_de0bkd.json')
for r in d['data']:
    if r['author'] == 'JensDev' and 'Been using monefy' in r['body']:
        body = r['body']
        i = body.index('Been using')
        j = body.index('Love it.') + len('Love it.')
        records.append({
            "platform": "reddit",
            "url": "https://www.reddit.com" + r['permalink'],
            "author": r['author'],
            "date": dstr(r['created_utc']),
            "quote": body[i:j].strip(),
            "sentiment": "positive",
            "topic": "long-term user since 2016",
        })
    if r['author'] == 'Ok_Sentence_5376' and 'crumbled' in r['body']:
        body = r['body']
        i = body.index('I actually crumbled')
        j = body.index('moneys worth!') + len('moneys worth!')
        records.append({
            "platform": "reddit",
            "url": "https://www.reddit.com" + r['permalink'],
            "author": r['author'],
            "date": dstr(r['created_utc']),
            "quote": body[i:j].strip(),
            "sentiment": "mixed",
            "topic": "subscription / license restore",
        })

# --- Google Play (verbatim from rendered play.google.com listing pages) ---
records.append({
    "platform": "googleplay",
    "url": "https://play.google.com/store/apps/details?id=com.monefy.app.lite&hl=en_US",
    "author": "Daniel S",
    "date": "2026-07-24",
    "quote": "Fantastic no-nonsense app to track your expenses. I\u2019ve been using it for close to 10 years at this point and I love the simplicity and clean UI. I\u2019m adding all transactions manually, none of the automatic import options are accurate enough, in any app out there so I don\u2019t bother with that.",
    "sentiment": "positive",
    "topic": "simplicity / manual tracking",
})
records.append({
    "platform": "googleplay",
    "url": "https://play.google.com/store/apps/details?id=com.monefy.app.lite&hl=en_US",
    "author": "Neven Mazi\u0107",
    "date": "2025-02-24",
    "quote": "The developers fixed the lag so I am changing my 1 star review to a 4 star review. I have been using this app for almost 8 years and I really like it. I don\u2019t really budget with it, just track my expenses. The app is easy to use and set up and I really appreciate the cloud synch feature.",
    "sentiment": "positive",
    "topic": "cloud sync / long-term use",
})
records.append({
    "platform": "googleplay",
    "url": "https://play.google.com/store/apps/details?id=com.monefy.app.lite&hl=en_US",
    "author": "Tyler Daniels",
    "date": "2026-08-22",
    "quote": "I just installed this app back I forgot I had purchased the pro version many years ago now I remember why I uninstalled it. icons are very lacking and widget design is bad. I don\u2019t want the logo or control buttons I just want widget that shows balance of this account or that account",
    "sentiment": "negative",
    "topic": "widgets / UI design",
})
records.append({
    "platform": "googleplay",
    "url": "https://play.google.com/store/apps/details?id=com.monefy.app.lite&hl=en_GB",
    "author": "DJ Maxx",
    "date": "2026-03-31",
    "quote": "Wish they would support recurring transfers. Update 3 stars: When I go in to edit a past Transfer, the origin and target accounts are reset and have to manually specify them. That\u2019s difficult when I can\u2019t recall what the previous accounts were exactly.",
    "sentiment": "mixed",
    "topic": "transfers editing",
})

# --- App Store (verbatim from iTunes customerreviews RSS) ---
def ios(fn, author, substr_start, substr_end=None, store='us'):
    d = load(fn)
    for e in d['feed']['entry']:
        if not isinstance(e, dict) or 'im:name' in e:
            continue
        a = e.get('author', {}).get('name', {}).get('label', '')
        if a == author:
            content = e['content']['label'].replace('\n', ' ')
            i = content.index(substr_start)
            if substr_end:
                j = content.index(substr_end, i) + len(substr_end)
            else:
                j = len(content)
            url = 'https://itunes.apple.com/%s/rss/customerreviews/id=1212024409/sortby=mostrecent/json' % store
            return {
                "platform": "appstore",
                "url": url,
                "author": a,
                "date": e['updated']['label'][:10],
                "quote": content[i:j].strip(),
            }
    raise SystemExit("review by %s not found in %s" % (author, fn))


records.append({**ios('ios_us.json', 'Seeker of Darkness', "I\u2019ve been using this app", "manual hands on functionality."),
                "sentiment": "positive", "topic": "manual hands-on tracking"})
records.append({**ios('ios_us.json', 'Macgenie', "I had decided to track", "iPhone dock."),
                "sentiment": "positive", "topic": "habit-forming simplicity"})
records.append({**ios('ios_us.json', 'StacyJH7', "I used to use this app", "better than this app now."),
                "sentiment": "negative", "topic": "switch to subscription"})
records.append({**ios('ios_us.json', 'GageM;73', "Doesn\u2019t seem bad", "This isn\u2019t it for sure."),
                "sentiment": "negative", "topic": "paywall of basic features"})
records.append({**ios('ios_gb.json', 'GGL1332', "2 years ago I switched devices", "going to scam you.", store='gb'),
                "sentiment": "negative", "topic": "lifetime license erased / support silence"})
records.append({**ios('ios_gb.json', 'jkfdyopmbv', "All of my expense data", "It\u2019s disappointing", store='gb'),
                "sentiment": "negative", "topic": "data loss"})

order = {"reddit": 0, "googleplay": 1, "appstore": 2}
records.sort(key=lambda r: (order[r['platform']], r['date']))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

from collections import Counter
print("TOTAL:", len(records))
print("PLATFORMS:", dict(Counter(r['platform'] for r in records)))
print("SENTIMENT:", dict(Counter(r['sentiment'] for r in records)))
for r in records:
    q = r['quote'].replace('\n', ' ')
    print("- [%s] %s (%s) %s | %s..." % (r['platform'], r['author'], r['date'], r['sentiment'], q[:90]))
