import html, json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:/Projects/finance-apps-directory/_tmp_d365"
OUT  = r"D:/Projects/finance-apps-directory/data-site/opinions-raw/microsoft-dynamics-365-finance.json"

def load(name):
    txt = open(f"{BASE}/{name}", encoding="utf-8").read()
    txt = html.unescape(html.unescape(txt))     # reddit RSS is double-escaped; jina output is unaffected
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"\s+", " ", txt)
    return txt

SRC = {
    "f2s3of":  load("t_f2s3of.txt"),
    "1nlgm06": load("t_1nlgm06.txt"),
    "1cy2dp7": load("t_1cy2dp7.txt"),
    "tr":      html.unescape(html.unescape(open(f"{BASE}/tr_jina.txt", encoding="utf-8").read())),
    "trws":    re.sub(r"\s+", " ", html.unescape(html.unescape(open(f"{BASE}/tr_jina.txt", encoding="utf-8").read()))),
}

def extract(src_key, start, end):
    t = SRC[src_key] if src_key != "tr" else SRC["trws"]
    i = t.find(start)
    if i < 0:
        raise SystemExit(f"START NOT FOUND in {src_key}: {start!r}")
    j = t.find(end, i + len(start))
    if j < 0:
        raise SystemExit(f"END NOT FOUND in {src_key}: {end!r}")
    return t[i:j + len(end)].strip()

ENTRIES = [
    # (src, start_marker, end_marker, url, author, date, sentiment, topic)
    ("f2s3of", "The finance and operation app is worst", "optimized to mobiles!",
     "https://www.reddit.com/r/Dynamics365/comments/f2s3of/finance_and_operations_app_is_awful/",
     "/u/diabolo21", "2020-02-12", "negative", "mobile app & expense management UX"),
    ("f2s3of", "I literally left the Microsoft ecosystem", "get it into the cloud.",
     "https://www.reddit.com/r/Dynamics365/comments/f2s3of/finance_and_operations_app_is_awful/fhevhy0/",
     "/u/GAAPguru", "2020-02-12", "negative", "leaving the ecosystem, cloud compromises"),
    ("f2s3of", "Can still confirm that dynamicF", "contract one out.",
     "https://www.reddit.com/r/Dynamics365/comments/f2s3of/finance_and_operations_app_is_awful/iszmg1i/",
     "/u/browntater12", "2022-10-19", "negative", "customization & development effort"),
    ("1nlgm06", "worked as a support analyst", "ALL other accounting systems do",
     "https://www.reddit.com/r/Dynamics365/comments/1nlgm06/does_anyone_like_dynamics/",
     "/u/goldforeffort", "2025-09-19", "negative", "end-user sentiment: slow, overcomplicated"),
    ("1nlgm06", "You pay a fortune for the platform", "every time something breaks.",
     "https://www.reddit.com/r/Dynamics365/comments/1nlgm06/does_anyone_like_dynamics/nfs21pn/",
     "/u/AI_Illuminate", "2025-09-23", "negative", "cost & dependence on consultants"),
    ("1nlgm06", "hard to find better ERP for developers", "technology stack modern... Its great.",
     "https://www.reddit.com/r/Dynamics365/comments/1nlgm06/does_anyone_like_dynamics/nhk28hq/",
     "/u/Electronic_Town_9952", "2025-10-03", "positive", "developer experience & architecture"),
    ("1nlgm06", "But a few of them that have also worked with other ERPs", "customizable and easier to learn.",
     "https://www.reddit.com/r/Dynamics365/comments/1nlgm06/does_anyone_like_dynamics/nf60sbw/",
     "/u/UrbanDrift5", "2025-09-20", "positive", "easier to learn than SAP"),
    ("1nlgm06", "The first time I showed my workmate", "in a web interface!",
     "https://www.reddit.com/r/Dynamics365/comments/1nlgm06/does_anyone_like_dynamics/nim0snn/",
     "/u/MarianoVC", "2025-10-09", "positive", "queries & data export in web UI"),
    ("1nlgm06", "Been using F", "rip your hair out.",
     "https://www.reddit.com/r/Dynamics365/comments/1nlgm06/does_anyone_like_dynamics/nf6zojt/",
     "/u/josiepackard1", "2025-09-20", "mixed", "comparison with Oracle/SAP, configuration complexity"),
    ("1nlgm06", "The art of the possible", "money at it.",
     "https://www.reddit.com/r/Dynamics365/comments/1nlgm06/does_anyone_like_dynamics/nf5gqvb/",
     "/u/Thimerion", "2025-09-19", "mixed", "flexibility vs cost"),
    ("1cy2dp7", "While IMO it could never truly compete", "pure pricing standpoint.",
     "https://www.reddit.com/r/ERP/comments/1cy2dp7/what_makes_d365_fo_so_popular/l571rl0/",
     "/u/Western_Anteater_270", "2024-05-22", "mixed", "pricing vs scalability"),
    ("1cy2dp7", "It sits somewhere between highly structured systems", "scoped and controlled.",
     "https://www.reddit.com/r/ERP/comments/1cy2dp7/what_makes_d365_fo_so_popular/odniyyg/",
     "/u/Low_Association7949", "2026-04-01", "mixed", "Microsoft ecosystem, finance capabilities"),
    ("tr", "Its well suited for medium and large organizations", "licensing and user training .",
     "https://www.trustradius.com/products/microsoft-dynamics-365-finance/reviews",
     "Verified User (TrustRadius)", "2026-07-23", "mixed", "fit by company size, MS integration"),
    ("tr", "MS has done a great job making the service updates easy", "extremely well thought out and intricate.",
     "https://www.trustradius.com/products/microsoft-dynamics-365-finance/reviews",
     "Verified User (TrustRadius, technical consultant)", "2022-08-26", "positive", "reliability & service updates"),
    ("tr", "I think Microsoft Dynamics 365 Finance is well suited", "same database / g/l structure.",
     "https://www.trustradius.com/products/microsoft-dynamics-365-finance/reviews",
     "Chris Studebaker (Technical Architect, Enavate)", "2025-12-31", "mixed", "fit for large inflexible companies"),
]

records = []
for src, s, e, url, author, date, sent, topic in ENTRIES:
    q = extract(src, s, e)
    assert len(q) >= 40, f"quote too short ({len(q)}): {q[:60]}"
    records.append({
        "platform": "reddit" if src != "tr" else "trustradius",
        "url": url, "author": author, "date": date,
        "quote": q, "sentiment": sent, "topic": topic,
    })
    print(f"OK [{sent:8s}] {author} :: {q[:90]}... ({len(q)} chars)")

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)
print(f"\nWROTE {len(records)} records -> {OUT}")
