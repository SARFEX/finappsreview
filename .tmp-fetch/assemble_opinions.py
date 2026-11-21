# Assemble verified verbatim opinions for Copilot Money.
# Quotes are located in fetched source text by regex that tolerates apostrophe/quote
# variants; the recorded quote is the EXACT matched substring from the source.
import json, re, html, io, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

MOJI = {"\u0422": "'", "\u0423": "\u201c", "\u0424": "\u201d", "\u0415": "\u2026", "\u0427": "\u2014"}


def de_moji(s):
    for a, b in MOJI.items():
        s = s.replace(a, b)
    return s


def flex(template):
    """Escape a template; tolerate quote/apostrophe variants and any whitespace runs."""
    out = ""
    for ch in template:
        if ch == "'":
            out += "['\u2019\u0422]"
        elif ch == '"':
            out += '[\"\u201c\u201d\u0423\u0424]'
        elif ch == " ":
            out += r"\s+"
        else:
            out += re.escape(ch)
    return out


D = "D:/Projects/finance-apps-directory/.tmp-fetch/"
records = []


def add(platform, url, author, date, source_text, template, sentiment, topic):
    st = de_moji(source_text)
    m = re.search(flex(template), st)
    if not m:
        raise SystemExit("QUOTE NOT FOUND for %s" % author)
    qt = m.group(0)
    assert len(qt) >= 40, "too short: %s" % author
    records.append(
        {
            "platform": platform,
            "url": url,
            "author": author,
            "date": date,
            "quote": qt,
            "sentiment": sentiment,
            "topic": topic,
        }
    )
    print("OK %-18s | %d chars" % (author, len(qt)))


U1 = "https://www.reddit.com/r/copilotmoney/comments/1hye3vc/my_thoughts_of_2_and_a_half_months_after_using/"
U2 = "https://www.reddit.com/r/copilotmoney/comments/1lr9oeq/copilots_decline/"
U3 = "https://www.reddit.com/r/copilotmoney/comments/1luvwg4/actually_copilot_money_is_awesome/"

# ---- Thread 1hye3vc: post body from HTML ----
raw = open(D + "wb_1hye3vc.html", encoding="utf-8", errors="ignore").read()
raw = de_moji(raw)
b = re.search(r'post-rtjson-content" class="md[^"]*"[^>]*>(.*?)</div>', raw, re.S)
post1 = html.unescape(re.sub(r"<[^>]+>", " ", b.group(1)))
post1 = re.sub(r"\s+", " ", post1).strip()

add(
    "reddit", U1, "Inner_Difficulty_381", "2025-01-10", post1,
    "I've been using quicken classic for over 20 years and it's a great app but the mobile apps are lacking, which has led me to looking at alternatives. Copilot fits that needs so much. I love the iPhone, Mac and iPad apps! It really is a beautiful UI. However, the program itself is lacking.",
    "mixed",
    "Общее впечатление через 2,5 месяца: красивый UI, но сама программа слабее конкурентов",
)

# comments from saved JSON-LD
c1 = json.load(open(D + "wb_1hye3vc.json", encoding="utf-8"))


def find_comments(node, acc):
    for c in node:
        acc.append(c)
        if c.get("comment"):
            find_comments(c["comment"], acc)
    return acc


cmts1 = find_comments(c1.get("comment", []), [])


def get_cmt(cmts, author, prefix):
    for c in cmts:
        if c["author"]["name"] == author and de_moji(c.get("text", "")).replace("\u2019", "'").startswith(prefix.replace("\u2019", "'")):
            return c
    raise SystemExit("comment not found: %s" % author)


c = get_cmt(cmts1, "CaptnCreamer", "I've been using CoPilot for 3+ years")
add(
    "reddit", U1, "CaptnCreamer", c["dateCreated"][:10], c["text"],
    "I've been using CoPilot for 3+ years now and grandfathered in to the original yearly subscription so it works for me. I haven't had a problem with CoPilot while using it. The UI is best in class and functionality is simple imo.",
    "positive",
    "3+ года использования, UI best in class, всё устраивает",
)

c = get_cmt(cmts1, "jessbird", "Why do I have to adjust every single payee")
add(
    "reddit", U1, "jessbird", c["dateCreated"][:10], c["text"],
    "Why do I have to adjust every single payee individually? Why do I have to reach out to you guys to adjust/delete rules? This has prevented me from creating rules in the first place.",
    "negative",
    "Правила нельзя отредактировать или удалить без обращения в поддержку",
)

c = get_cmt(cmts1, "testmonkeyalpha", "I spent the past month trying various financial apps")
add(
    "reddit", U1, "testmonkeyalpha", c["dateCreated"][:10], c["text"],
    "I spent the past month trying various financial apps and copilot was on the short list due to the excellent UI design. Sadly, it just didn't meet my needs. Best I could tell there was no way to import transactions which I need to get all of 2024 in so I can build a more accurate budget.",
    "negative",
    "Нет импорта транзакций, за эту цену не хватает функциональности",
)

# ---- Thread 1lr9oeq ----
cc = json.load(open(D + "1lr9oeq_comments.json", encoding="utf-8"))


def find2(cc, author, prefix):
    for o in cc:
        if o["author"] == author and de_moji(o["text"]).replace("\u2019", "'").startswith(prefix.replace("\u2019", "'")):
            return o
    raise SystemExit("not found %s" % author)


o = find2(cc, "drax109", "Despite all of that")
add(
    "reddit", U2, "drax109", o["date"][:10], o["text"],
    "Despite all of that, CoPilot is still the best. I wish they would actually pause trying to come out with features and concentrate on refining what they have, most people who cry about features don't even understand basic budgeting.",
    "mixed",
    "Всё ещё лучший, но просит остановить гонку фич и заняться качеством",
)

# ---- Thread 1luvwg4 ----
raw = open(D + "wb_1luvwg4.html", encoding="utf-8", errors="ignore").read()
i = raw.find('"@type":"Comment"')
s = raw.rfind("<script", 0, i)
e = raw.find("</script>", i)
chunk = raw[s:e][raw[s:e].find(">") + 1 :]
for a, b2 in MOJI.items():
    chunk = chunk.replace(a, b2)
d3 = json.loads(chunk)
it3 = [x for x in d3 if x.get("@type") == "DiscussionForumPosting"][0]
cmts3 = find_comments(it3.get("comment", []), [])
b3 = re.search(r'post-rtjson-content" class="md[^"]*"[^>]*>(.*?)</div>', raw, re.S)
post3 = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", b3.group(1)))).strip()

add(
    "reddit", U3, "victoryknocks1000", "2025-07-08", post3,
    "this subreddit is so overly negative. copilot money is awesome. it's the best personal finance app there is and has the best UI design in the game.",
    "positive",
    "Лучшее приложение личных финансов и лучший UI на рынке",
)

c = get_cmt(cmts3, "iamagiviman", "Yes I love it")
add(
    "reddit", U3, "iamagiviman", c["dateCreated"][:10], c["text"],
    "Yes I love it. Honestly I've never paid so much attention to my finances since I've started using it. Their UI and UX change the game. It's already worth it and I've recommended to so many friends",
    "positive",
    "Стоит своих денег, рекомендует друзьям",
)

# ---- App Store (iTunes customer reviews RSS, app id 1447330651) ----
A1 = "https://itunes.apple.com/us/rss/customerreviews/page=1/id=1447330651/sortby=mostrecent/json"
A2 = "https://itunes.apple.com/us/rss/customerreviews/page=2/id=1447330651/sortby=mostrecent/json"
A3 = "https://itunes.apple.com/us/rss/customerreviews/page=3/id=1447330651/sortby=mostrecent/json"
A4 = "https://itunes.apple.com/us/rss/customerreviews/page=4/id=1447330651/sortby=mostrecent/json"
apprev = json.load(open(D + "copilot_as_all.json", encoding="utf-8"))


def get_app(author, needle):
    for r in apprev:
        if r["author"] == author and needle.replace("\u2019", "'") in r["content"].replace("\u2019", "'"):
            return r
    raise SystemExit("app review not found %s" % author)


r = get_app("Ahhnndrew", "Then I found Copilot")
add(
    "appstore", A4, "Ahhnndrew", r["date"], r["content"],
    "Then I found Copilot and it has truly transformed my finances. I stay in budget now, I have achieved savings goals, and have almost eliminated the debt that I have. None of which would be possible without Copilot keeping an eye on my money 24/7.",
    "positive",
    "Реальные результаты: держится в бюджете, цели по сбережениям, почти погасил долги",
)

r = get_app("AJBeastro", "My wife and I have been using this app")
add(
    "appstore", A2, "AJBeastro", r["date"], r["content"],
    "My wife and I have been using this app for over half a year now and I love that we can easily review all of our bank accounts, investments, and loans all in one place.",
    "positive",
    "Все семейные счета, инвестиции и кредиты в одном месте",
)

r = get_app("kudwn", "I have never seen transaction auto-categorization")
add(
    "appstore", A3, "kudwn", r["date"], r["content"],
    "I have never seen transaction auto-categorization perform as terribly as this. Apps I used 15 years ago did it better. There is no excuse in the age of AI.",
    "negative",
    "Автокатегоризация ужасна, нет переименования получателей",
)

r = get_app("Play On 04", "Poor support.")
add(
    "appstore", A1, "Play On 04", r["date"], r["content"],
    "Poor support. Used to get real humans to answer quickly now it takes DAYS to respond. The company has just gone downhill.",
    "negative",
    "Поддержка деградирует, повторяющиеся ошибки, не стоит оплаты",
)

r = get_app("Scott.KT", "I really wanted to use Copilot")
add(
    "appstore", A4, "Scott.KT", r["date"], r["content"],
    "I really wanted to use Copilot and tried to make it work, but there were too many little annoyances that finally made me give up.",
    "negative",
    "Мелкие раздражающие проблемы заставили отказаться от приложения",
)

out = "D:/Projects/finance-apps-directory/data-site/opinions-raw/copilot-money.json"
json.dump(records, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("WROTE", len(records), "records ->", out)
from collections import Counter
print("sentiments:", Counter(r["sentiment"] for r in records))
print("platforms:", Counter(r["platform"] for r in records))
