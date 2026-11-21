import json, re
from collections import defaultdict

ROOT = r"D:\Projects\finance-apps-directory"
pkg = json.load(open(ROOT + r"\data-site\tops-content\top-expense-report-scanners.json", encoding="utf-8"))
tops = json.load(open(ROOT + r"\data-site\tops.json", encoding="utf-8"))
pairs = json.load(open(ROOT + r"\data-site\compare-pairs.json", encoding="utf-8"))

ok = True
def chk(name, cond, detail=""):
    global ok
    print(("PASS" if cond else "FAIL"), "|", name, ("| " + str(detail) if detail else ""))
    if not cond: ok = False

# 1) forbidden fields unchanged (values recorded from the file as read before editing)
chk("slug unchanged", pkg["slug"] == "top-expense-report-scanners")
chk("order unchanged", pkg["order"] == ["expensify","ramp","sap-concur","dext","shoeboxed","veryfi","sparkreceipt","autoentry","wellybox","smart-receipts","foreceipt","receipt-ai"])
chk("top3 slugs unchanged", [t["slug"] for t in pkg["top3"]] == ["expensify","ramp","sap-concur"])
chk("criteriaFeatures unchanged", pkg["criteriaFeatures"] == ["receiptScanning","expenseReports"])
chk("pricingModel unchanged", pkg["pricingModel"] == "")

# 2) description 70-170 chars
d = pkg["description"]
chk("description 70-170 chars", 70 <= len(d) <= 170, f"len={len(d)}")

# 3) intro >= 200 words
iw = re.findall(r"[A-Za-z0-9']+", pkg["intro"])
chk("intro >= 200 words", len(iw) >= 200, f"words={len(iw)}")

# 4) faq 3-5, answers 40-80 words
chk("faq count 3-5", 3 <= len(pkg["faq"]) <= 5, f"n={len(pkg['faq'])}")
for i, f in enumerate(pkg["faq"], 1):
    w = re.findall(r"[A-Za-z0-9']+", f["a"])
    chk(f"faq#{i} answer 40-80 words", 40 <= len(w) <= 80, f"words={len(w)} starts={f['a'][:52]!r}")

# 5) 12-gram collision check — replica of tools/check-uniqueness.mjs gram logic
words = lambda s: re.findall(r"[a-z0-9']+", str(s or "").lower())
def grams(s):
    w = words(s)
    return [tuple(w[i:i+12]) for i in range(len(w) - 11)]

gram_pages = defaultdict(set)
def add(key, text):
    for g in grams(text):
        gram_pages[g].add(key)

for p in pairs:
    key = "compare:" + "-vs-".join(sorted([p["aSlug"], p["bSlug"]]))
    add(key, " ".join([p.get("why",""), p.get("verdict",""), *(p.get("keyDifferences") or []), p.get("pickAIf",""), p.get("pickBIf","")]))
for t in tops:
    add("top:" + t["slug"], " ".join([t.get("intro",""), t.get("why",""), *[f["a"] for f in (t.get("faq") or [])]]))

ME = "top:top-expense-report-scanners"
mine = " ".join([pkg["intro"], pkg["why"], *[f["a"] for f in pkg["faq"]]])
coll = defaultdict(list)
for g in set(grams(mine)):
    for page in gram_pages.get(g, ()):
        if page != ME:
            coll[page].append(" ".join(g))
chk("no shared 12-grams (new texts vs all other pages)", not coll, {k: v[:3] for k, v in coll.items()})

# 6) intro starter (first 6 words) not shared by other tops
starter = " ".join(words(pkg["intro"])[:6])
same = [t["slug"] for t in tops if t["slug"] != pkg["slug"] and " ".join(words(t.get("intro",""))[:6]) == starter]
chk("intro starter unique among tops", not same, f"starter={starter!r} shared_with={same}")

print("\nRESULT:", "ALL PASS" if ok else "HAS FAILURES")
