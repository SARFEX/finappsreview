# -*- coding: utf-8 -*-
import json, io, re

P = r"D:\Projects\finance-apps-directory\data-site\tops-content\top-best-retirement-planning-apps.json"
raw = io.open(P, "rb").read()
d = json.loads(raw.decode("utf-8"))
rt = json.dumps(d, ensure_ascii=False, indent=1).replace("\n", "\r\n").encode("utf-8")
print("1. round-trip byte-exact:", rt == raw)

blob = json.dumps(d, ensure_ascii=False)
for bad in ["Clear freemium", "The price is real", "after this fact-check", "tooling rare",
            "The tail covers", "sites live", "is the point", "Free (Planner)",
            "best-in-class", "unbeatable", "perfect"]:
    assert bad not in blob, "LEFTOVER: " + bad
print("2. fluff/refuted wording absent: OK")

allapps = d["top3"] + d["apps"]
assert [a["slug"] for a in allapps] == d["order"], "top3+apps must equal order"
print("3. top3+apps == order (11): OK")
print("4. whyHere lens all >=50:", all(len(a["whyHere"]) >= 50 for a in allapps))

cards = {}
for f in ["personal-finance", "investments"]:
    for a in json.load(io.open(r"data-site\digest\%s.json" % f, encoding="utf-8")):
        cards[a["slug"]] = a

for a in d["apps"]:
    c = cards[a["slug"]]
    text = a["whyHere"] + " " + " ".join(a["strengths"]) + " " + a["lacked"]
    for money in re.findall(r"\$[\d.,]+", text):
        haystack = json.dumps(c, ensure_ascii=False)
        assert money in haystack or money.rstrip(".,") in haystack, (a["slug"], money)
print("5. all $ figures in apps trace to catalog cards: OK")

# platforms claims trace to cards
plats = {"portfolio-charts": ["web"], "portfolio-visualizer": ["web"], "testfolio": ["web"],
         "morningstar": ["web", "android", "ios"], "futureworth": ["ios"],
         "wealth-coach-pro": ["ios", "android"], "moneytool": ["android", "ios", "ipados", "macos"],
         "paisa": ["web"]}
for s, want in plats.items():
    assert cards[s]["platforms"] == want, (s, cards[s]["platforms"])
print("6. platform claims match cards: OK")

print("7. keys:", list(d.keys()))
print("8. bytes:", len(raw), "| valid JSON: True")
