# Validate the finalized top package against digest cards.
import json, re, sys

sys.stdout.reconfigure(encoding="utf-8")
BASE = r"D:\Projects\finance-apps-directory\data-site"
d = json.load(open(BASE + r"\tops-content\top-offline-budget-trackers-freemium.json", encoding="utf-8"))
cards = {c["slug"]: c for c in json.load(open(BASE + r"\digest\personal-finance.json", encoding="utf-8"))}

fails = []

# 1. structure & order
assert list(d.keys()) == ["slug","title","description","intro","order","top3","faq","why",
                          "criteriaFeatures","pricingModel","apps","relatedTops","lastUpdated",
                          "datePublished","sources"], list(d.keys())
seq = d["order"]
assert [t["slug"] for t in d["top3"]] == seq[:3], "top3 order mismatch"
assert [a["slug"] for a in d["apps"]] == seq[3:], "apps order mismatch"
assert len(seq) == 13 and len(set(seq)) == 13

# 2. whyHere length >= 50 for all apps (and top3)
for item in d["top3"] + d["apps"]:
    if len(item["whyHere"]) < 50:
        fails.append(f"{item['slug']}: whyHere only {len(item['whyHere'])} chars")

# 3. corrections applied — no false Wi-Fi claims remain
whole = json.dumps(d, ensure_ascii=False)
for bad in ["or over local Wi-Fi", "or local Wi-Fi transfer", "Google Drive/Dropbox or local Wi-Fi"]:
    if bad in whole:
        fails.append(f"false Wi-Fi claim still present: {bad}")
mf = next(a for a in d["apps"] if a["slug"] == "monefy")
assert "no local Wi-Fi sync" in mf["whyHere"], "correction 1 not in whyHere"
assert "no local Wi-Fi" in mf["strengths"][2] and "Google Drive or Dropbox account" in mf["strengths"][2], "correction 2 not in strengths[2]"

# 4. removed puffery / unverified claims
for bad in ["ledger-grade", "widest platform", "veteran", "desktop-grade", "reporting engine",
            "strictest", "Android classic", "speed pick", "500K", "stores its data in the cloud",
            "storage is cloud-based", "manual-first web app", "the open-source entry"]:
    if bad.lower() in whole.lower():
        fails.append(f"puffery/unverified phrase still present: {bad}")

# 5. price tokens vs card priceDetails
def has(text, token):
    return token.lower() in text.lower()

price_expect = {
    "cashew":    ["$1.49", "$11.99", "$19.99"],
    "vento":     ["$3.99", "$29.99", "$79.99"],
    "bluecoins": [],   # card carries no number; $15.99 verified on App Store (fact-check 2026-11-13)
    "outlayr":   ["$7.99", "$49.99", "$129.99"],
    "8udget":    ["$5.99", "$59.99"],
    "money-flow": ["$1.99", "$49.99"],
    "cashjot":   ["2.99 USD", "14.99 USD", "29.99 USD"],
    "andromoney": ["$3.99", "$1.99"],
    "etrackly":  ["$1.99", "$19.99", "$3.99", "$39.99"],
    "alzex-finance": ["$4", "$6", "$9", "$29.95"],
    "trackmyrupee": ["₹499", "₹999", "90 expenses"],
}
for slug, tokens in price_expect.items():
    card_txt = cards[slug]["priceDetails"]
    items = [i for i in d["top3"] + d["apps"] if i["slug"] == slug]
    text = json.dumps(items, ensure_ascii=False)
    for t in tokens:
        if not has(card_txt, t):
            fails.append(f"{slug}: price token {t} NOT in card priceDetails (check token)")
# package-side numeric expectations (official-store formats where card uses another format)
pkg_price_expect = {
    "bluecoins": ["$15.99"],
    "cashjot": ["$2.99", "$14.99", "$29.99"],
}
for slug, tokens in pkg_price_expect.items():
    text = json.dumps([i for i in d["top3"] + d["apps"] if i["slug"] == slug], ensure_ascii=False)
    for t in tokens:
        if not has(text, t):
            fails.append(f"{slug}: price token {t} missing from package text")

# 6. ratings vs cards
rate_expect = {
    "cashew": ["4.89", "28K+"],      # card googlePlayRating 4.89, ratingsCount 28000
    "money-flow": ["4.7", "7,700"],
    "andromoney": ["130 ratings"],
    "outlayr": ["single App Store rating"],  # card appStoreRating 5, ratingsCount 1
}
for slug, tokens in rate_expect.items():
    text = json.dumps([i for i in d["top3"] + d["apps"] if i["slug"] == slug], ensure_ascii=False)
    for t in tokens:
        if t.lower() not in text.lower():
            fails.append(f"{slug}: rating token {t} missing")

# 7. platform claims
plats = {s: set(c["platforms"]) for s, c in cards.items()}
others = [s for s in seq if s != "alzex-finance"]
if any("windows" in plats[s] for s in others):
    fails.append("alzex 'only pick with a Windows version' is false")
others = [s for s in seq if s != "trackmyrupee"]
if any(plats[s] == {"web"} for s in others):
    fails.append("trackmyrupee 'only web-only entry' is false")
if plats["cashjot"] != {"ios"}: fails.append("cashjot not iOS-only")
if plats["1money"] != {"android"}: fails.append("1money not Android-only")
if not plats["money-flow"] <= {"ios","ipados","macos"}: fails.append("money-flow not Apple-only")
if plats["8udget"] != {"ios","android","macos","web"}: fails.append("8udget platform set changed")

# 8. twelve-of-thirteen native claim
native = [s for s in seq if plats[s] != {"web"}]
if len(native) != 12: fails.append(f"native-app count is {len(native)}, expected 12")

# 9. vento featured claims (card-grounded)
vt = cards["vento"]["descriptionShort"]
for token in ["SQLite", "no bank links, ads or trackers", "AES-256"]:
    if token not in vt: fails.append(f"vento card lost token: {token}")

# 10. every sentence in apps/top3 carries a fact — heuristic: no sentence shorter than 25 chars of content
for item in d["top3"] + d["apps"]:
    for field in ["whyHere", "lacked"]:
        for sent in re.split(r"(?<=[.!?])\s+", item[field]):
            if len(sent.strip()) < 25:
                fails.append(f"{item['slug']}.{field}: short/filler sentence: {sent!r}")

# 11. metadata
assert d["lastUpdated"] == "2026-11-13" and d["datePublished"] == "2026-11-08"
assert d["pricingModel"] == "freemium" and d["criteriaFeatures"] == ["offlineMode","multiCurrency","budgeting"]
assert len(d["sources"]) == 18 and len(d["faq"]) == 5

print("FAILS:", len(fails))
for f_ in fails: print(" -", f_)
if not fails:
    print("ALL CHECKS PASSED")
    print("whyHere lengths (top3+apps):", {i["slug"]: len(i["whyHere"]) for i in d["top3"] + d["apps"]})
