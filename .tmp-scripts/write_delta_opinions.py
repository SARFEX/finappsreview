# -*- coding: utf-8 -*-
"""Write verified user opinions about Delta (investment tracker, delta.app / eToro)
collected this session. Every quote was read verbatim from the cited URL:
- Reddit threads: fetched via official reddit.com .rss feeds (same content as the thread pages)
- App Store: Apple's official customerreviews RSS feed for app id 1288676542
- Google Play: review data embedded in the play.google.com product page HTML
"""
import io, json, os

URL_BEFORE = "https://www.reddit.com/r/getdelta/comments/1p5kk38/feedback_to_the_delta_app_team_from_a_dayone_user/"
URL_ERA = "https://www.reddit.com/r/getdelta/comments/1p5t5yn/end_of_an_era/"
URL_BEFIRE = "https://www.reddit.com/r/BEFire/comments/1p8s13p/portfolio_tracker/"
URL_PRO = "https://www.reddit.com/r/getdelta/comments/190ph3f/delta_pro_trial_is_pro_worth_it/"
URL_AS = "https://itunes.apple.com/us/rss/customerreviews/id=1288676542/sortby=mosthelpful/page=1/json"
URL_GP = "https://play.google.com/store/apps/details?id=io.getdelta.android&hl=en_US&gl=US"

records = [
    {
        "platform": "reddit",
        "url": URL_BEFORE,
        "author": "u/Grouchy_Brick1810",
        "date": "2025-11-25",
        "quote": "Sad to see Delta go this route. For years it was one of the best free apps to track a portfolio, no silly limits and plenty of useful features. Now they\u2019re cutting Delta Basic down to just 10 assets, basically pushing you into paying if you want anything even slightly advanced.",
        "sentiment": "negative",
        "topic": "free tier cut to 10 assets / forced subscription",
    },
    {
        "platform": "reddit",
        "url": URL_ERA,
        "author": "u/baikunlun",
        "date": "2025-11-26",
        "quote": "So instead of developing features that people want to pay for you decided to take away features that people need. You wanted the equivalent of a Netflix subscription to have more than one exchange sync but your exchange sync has completely messed up my portfolio more than three times so I turned it off.",
        "sentiment": "negative",
        "topic": "paywall and exchange-sync reliability",
    },
    {
        "platform": "reddit",
        "url": URL_BEFORE,
        "author": "u/RatioMobile",
        "date": "2025-11-26",
        "quote": "Showing current users 10 assets while \"saving\" the rest of their data is gaslighting. Given all the problems and errors with the app it's been an ongoing struggle.",
        "sentiment": "negative",
        "topic": "10-asset free limit, app errors",
    },
    {
        "platform": "reddit",
        "url": URL_BEFIRE,
        "author": "u/Pretend_Handle_8921",
        "date": "2025-11-28",
        "quote": "I'm not willing to pay \u20ac50\u2013\u20ac100 per year just to track my investments. I really like the Delta app: it's easy to use, has a clear overview, and I love how simple it is to check the transaction history with purchase price, number of units bought, current value, and return.",
        "sentiment": "mixed",
        "topic": "usability praised, subscription price rejected",
    },
    {
        "platform": "reddit",
        "url": URL_PRO,
        "author": "u/psi49net",
        "date": "2024-01-23",
        "quote": "Honestly overall I don't regret the Pro account. I just think they should offer different prices. Someone who has the chances to manage all his transactions thanks to Api will have A LOT LESS work than others whose exchanges and brokers are not supported.. but they PAY THE SAME..",
        "sentiment": "mixed",
        "topic": "Pro subscription value for money",
    },
    {
        "platform": "appstore",
        "url": URL_AS,
        "author": "icblueice56",
        "date": "2018-01-14",
        "quote": "Love the app. I've downloaded every other crypto portfolio app in the App Store but Delta takes the prize. It's hands down the most aesthetically pleasing app to choose and makes the most sense when it comes to showing the percentage gains from each investment.",
        "sentiment": "positive",
        "topic": "design and UX",
    },
    {
        "platform": "appstore",
        "url": URL_AS,
        "author": "MikeyyyyTeee",
        "date": "2021-03-07",
        "quote": "I have found none as top quality as Delta. The interface is beautiful, the information is plentiful, nothing critical is locked behind the pro paywall, and the customer support is top notch.",
        "sentiment": "positive",
        "topic": "overall quality and customer support",
    },
    {
        "platform": "appstore",
        "url": URL_AS,
        "author": "PanthroDisco",
        "date": "2022-07-25",
        "quote": "Now out of the blue, the app has altered my transaction record - ON ITS OWN - and there\u2019s no way to revert back to previous state. If leaving me to figure this out for myself is the best support can offer, I most certainly won\u2019t be renewing my subscription.",
        "sentiment": "negative",
        "topic": "data accuracy and support for paid users",
    },
    {
        "platform": "appstore",
        "url": URL_AS,
        "author": "foxwalk",
        "date": "2023-08-02",
        "quote": "Literally less work to not use the app. This app is worthless.",
        "sentiment": "negative",
        "topic": "sync/API failures, manual workload",
    },
    {
        "platform": "googleplay",
        "url": URL_GP,
        "author": "A Google user",
        "date": "2026-08-16",
        "quote": "After initial 5 star review, downgrading to 1 star. Had two crypto portfolios, after changing the phone I can only see one of them on the free plan. So I am now forced to use a monthly subscription",
        "sentiment": "negative",
        "topic": "free plan limit after device change",
    },
    {
        "platform": "googleplay",
        "url": URL_GP,
        "author": "Richie",
        "date": "2026-11-06",
        "quote": "Decent app with good info. but very annoying that it takes what feels like a lifetime for it to construct a basic graph chart - other apps manage this task instantly",
        "sentiment": "mixed",
        "topic": "chart rendering performance",
    },
    {
        "platform": "googleplay",
        "url": URL_GP,
        "author": "Greg Hall",
        "date": "2026-05-14",
        "quote": "I love the app. It's great. But without .csv imports I just can't use it. At least not without imputing everything by hand.",
        "sentiment": "mixed",
        "topic": "missing CSV import",
    },
    {
        "platform": "googleplay",
        "url": URL_GP,
        "author": "Prashanth",
        "date": "2020-11-10",
        "quote": "The portfolio tracker made the job really easy to track my crypto investments and making decisions about trades. The interface has improved a lot and love it. The support is definitely five stars.",
        "sentiment": "positive",
        "topic": "ease of use and support",
    },
]

out_path = r"D:\Projects\finance-apps-directory\data-site\opinions-raw\delta.json"
os.makedirs(os.path.dirname(out_path), exist_ok=True)
with io.open(out_path, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("written", len(records), "->", out_path)
