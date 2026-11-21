import json, re, sys, glob, os

BASE = r"D:\Projects\finance-apps-directory\data-site"
PKG = os.path.join(BASE, "tops-content", "top-net-worth-investment-trackers.json")
SELF = "top-net-worth-investment-trackers"

fail = []
ok = []

# ---------- load package ----------
with open(PKG, encoding="utf-8") as f:
    pkg = json.load(f)
ok.append("package JSON parses")

# ---------- protected fields ----------
exp_order = ["kubera","monarch-money","empower-personal-dashboard","onbalance",
             "copilot-money","quicken-simplifi","moneywiz","capitally","origin"]
if pkg["slug"] == SELF: ok.append("slug unchanged")
else: fail.append(f"slug changed: {pkg['slug']}")
if pkg["order"] == exp_order: ok.append("order unchanged (9 slugs)")
else: fail.append("order changed!")
if [t["slug"] for t in pkg["top3"]] == exp_order[:3]: ok.append("top3 slugs unchanged")
else: fail.append("top3 slugs changed!")
if pkg["criteriaFeatures"] == ["netWorth","investmentTracking"]: ok.append("criteriaFeatures unchanged")
else: fail.append("criteriaFeatures changed!")
if pkg["pricingModel"] == "subscription": ok.append("pricingModel unchanged")
else: fail.append("pricingModel changed!")
if pkg["title"] == "Best net worth and investment trackers": ok.append("title unchanged")
else: fail.append("title changed!")
for fld, exp in [("relatedTops", ["top-free-trading-portfolio-analytics","top-crypto-tax-services","top-subscription-trackers-offline"]),
                 ("lastUpdated","2026-11-08"), ("datePublished","2026-11-08")]:
    got = [r["slug"] for r in pkg[fld]] if isinstance(exp, list) else pkg[fld]
    (ok if got == exp else fail).append(f"{fld} {'unchanged' if got==exp else 'CHANGED: %s' % got}")
app_slugs = [a["slug"] for a in pkg["apps"]]
if app_slugs == ["copilot-money","quicken-simplifi","moneywiz","capitally","origin","onbalance"]:
    ok.append("apps array present with 6 cards")
else: fail.append(f"apps array changed: {app_slugs}")

# ---------- description length (characters) ----------
d = pkg["description"]
dlen = len(d)
(ok if 70 <= dlen <= 170 else fail).append(f"description length = {dlen} chars (need 70-170): {d!r}")

# ---------- word counts ----------
def words(s):
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)  # strip md link targets
    toks = re.split(r"\s+", s.strip())
    return [t for t in toks if re.search(r"[0-9A-Za-z]", t)]

iw = len(words(pkg["intro"]))
(ok if iw >= 200 else fail).append(f"intro word count = {iw} (need >= 200)")

first_sent = re.split(r"(?<=[.!?])\s+", pkg["intro"])[0]
ok.append(f"intro first sentence ({len(words(first_sent))} words): {first_sent[:120]}...")

nfaq = len(pkg["faq"])
(ok if 3 <= nfaq <= 5 else fail).append(f"faq count = {nfaq} (need 3-5)")
for i, item in enumerate(pkg["faq"], 1):
    aw = len(words(item["a"]))
    (ok if 40 <= aw <= 80 else fail).append(f"faq#{i} answer words = {aw} (need 40-80) | q: {item['q'][:60]}")

for t in pkg["top3"]:
    has = all(t.get(k) for k in ("whyHere","strengths","lacked"))
    (ok if has else fail).append(f"top3[{t['slug']}] has whyHere/strengths({len(t['strengths'])})/lacked")
    ww = len(words(t["whyHere"]))
    ok.append(f"top3[{t['slug']}] whyHere words = {ww}")

wy = len(words(pkg["why"]))
ok.append(f"why word count = {wy}")

# ---------- forbidden content ----------
bad_terms = ["gambl","casino","betting"," sports bet","wager","lottery","slang"]
low = json.dumps(pkg, ensure_ascii=False).lower()
hits = [t for t in bad_terms if t in low]
(ok if not hits else fail).append(f"forbidden-term scan: {'clean' if not hits else hits}")

# ---------- 12-gram uniqueness scan ----------
N = 12
def norm(s):
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return s.split()

def grams(texts):
    toks = norm(" ".join(texts))
    return {" ".join(toks[i:i+N]) for i in range(len(toks)-N+1)}

def strings_of(x, acc):
    if isinstance(x, str): acc.append(x)
    elif isinstance(x, list):
        for v in x: strings_of(v, acc)
    elif isinstance(x, dict):
        for k, v in x.items():
            if k in ("slug","lastUpdated","datePublished","category","note","criteria","pricingModel"): continue
            strings_of(v, acc)
    return acc

mine = grams(strings_of({k: pkg[k] for k in ("description","intro","why","faq","top3")}, []))

def load_json_any(p):
    with open(p, encoding="utf-8") as f:
        try: return json.load(f)
        except Exception: return {"_raw": f.read()}

corpus = {}   # label -> gram set
self_old = {} # label -> gram set (my own old texts, reported separately)

# tops.json entries except self
tops = load_json_any(os.path.join(BASE, "tops.json"))
for t in tops:
    label = "tops.json:" + t.get("slug", "?")
    if t.get("slug") == SELF:
        self_old[label] = grams(strings_of(t, []))
    else:
        corpus[label] = grams(strings_of(t, []))

# tops-content files except self
for p in glob.glob(os.path.join(BASE, "tops-content", "*.json")):
    b = os.path.basename(p)[:-5]
    if b == SELF: continue
    corpus["tops-content:" + b] = grams(strings_of(load_json_any(p), []))

# compare-texts files
for p in glob.glob(os.path.join(BASE, "compare-texts", "*.json")):
    b = os.path.basename(p)[:-5]
    corpus["compare-texts:" + b] = grams(strings_of(load_json_any(p), []))

# articles.json / alternatives
for name in ("articles.json", "alternatives.json"):
    p = os.path.join(BASE, name)
    if os.path.exists(p):
        j = load_json_any(p)
        docs = j if isinstance(j, list) else [j]
        for k, doc in enumerate(docs):
            slug = doc.get("slug", f"#{k}") if isinstance(doc, dict) else f"#{k}"
            label = name + ":" + str(slug)
            corpus[label] = grams(strings_of(doc, []))
for p in glob.glob(os.path.join(BASE, "alternatives-content", "*.json")):
    b = "alternatives-content:" + os.path.basename(p)[:-5]
    corpus[b] = grams(strings_of(load_json_any(p), []))

coll = {}
for label, g in corpus.items():
    inter = mine & g
    if inter:
        coll[label] = sorted(inter)

print(f"corpus size: {len(corpus)} other documents")
if coll:
    for label, inter in coll.items():
        for g in inter:
            fail.append(f"12-GRAM COLLISION with {label}: '{g}'")
else:
    ok.append("12-gram uniqueness: no shared 12-grams with any other document in the corpus")

for label, g in self_old.items():
    inter = mine & g
    if inter:
        print(f"NOTE self-overlap vs old text in {label} ({len(inter)} 12-grams):")
        for gname in sorted(inter):
            print("   -", gname)
    else:
        print(f"NOTE self-overlap vs old text in {label}: none")

print("\n--- PASS ---")
for o in ok: print(" OK:", o)
print("--- FAIL ---")
for f_ in fail: print(" FAIL:", f_)
print(f"\nRESULT: {'ALL CHECKS PASSED' if not fail else str(len(fail))+' FAILURES'}")
sys.exit(1 if fail else 0)
