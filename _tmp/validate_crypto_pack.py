import json, io, re, sys, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ROOT = "D:/Projects/finance-apps-directory"
pkg = json.load(io.open(ROOT + "/data-site/compare-texts/top-crypto-tax-services.json", encoding="utf-8"))
groups = json.load(io.open(ROOT + "/data-site/compare-groups.json", encoding="utf-8"))
pairs = json.load(io.open(ROOT + "/data-site/compare-pairs.json", encoding="utf-8"))
tops = json.load(io.open(ROOT + "/data-site/tops.json", encoding="utf-8"))

g = [x for x in groups if x["top"] == "top-crypto-tax-services"][0]
cards = {c["slug"]: c for c in g["cards"]}
corpus = {s: (c["priceDetails"] + " " + c["descriptionShort"]) for s, c in cards.items()}

problems = []

# 1. structure + coverage
if pkg.get("top") != "top-crypto-tax-services":
    problems.append("pkg.top mismatch")
expected = {(p["a"], p["b"]) for p in g["pairs"]}
got = [(t["a"], t["b"]) for t in pkg["texts"]]
if len(got) != len(set(got)):
    problems.append("duplicate pair in texts")
if set(got) != expected:
    problems.append("coverage mismatch: missing=%s extra=%s" % (expected - set(got), set(got) - expected))

# 2. lengths per apply-compare-pairs.mjs + description 150-160
for t in pkg["texts"]:
    k = t["a"] + "-vs-" + t["b"]
    if len(t["why"].strip()) < 140: problems.append(k + ": why <140 (%d)" % len(t["why"]))
    if len(t["verdict"].strip()) < 80: problems.append(k + ": verdict <80 (%d)" % len(t["verdict"]))
    kd = t["keyDifferences"]
    if not (2 <= len(kd) <= 4): problems.append(k + ": keyDifferences count %d" % len(kd))
    for x in kd:
        if len(x.strip()) < 25: problems.append(k + ": KD item <25: " + x[:40])
    if len(t["pickAIf"].strip()) < 30: problems.append(k + ": pickAIf <30")
    if len(t["pickBIf"].strip()) < 30: problems.append(k + ": pickBIf <30")
    d = t["description"].strip()
    if not (150 <= len(d) <= 160): problems.append(k + ": description len %d" % len(d))
    if "…" in d or "..." in d: problems.append(k + ": description has ellipsis")
    if "…" in t["why"] or "..." in t["why"]: problems.append(k + ": why has ellipsis")

# 3. why sentence count 2-4 (rough: count .!? followed by space+capital or end)
def sentences(s):
    parts = re.split(r"(?<=[.!?])\s+", s.strip())
    return [p for p in parts if p]
for t in pkg["texts"]:
    n = len(sentences(t["why"]))
    if not (2 <= n <= 4): problems.append(t["a"] + "-vs-" + t["b"] + ": why has %d sentences" % n)

# 4. anti-template: first-4-words starters unique
def words(s): return re.findall(r"[a-z0-9']+", s.lower())
starters = {}
for t in pkg["texts"]:
    w = words(t["why"])[:4]
    starters.setdefault(" ".join(w), []).append(t["a"] + "-vs-" + t["b"])
for s, lst in starters.items():
    if len(lst) > 1: problems.append("starter x%d: '%s' -> %s" % (len(lst), s, lst))

# 5. 12-gram uniqueness vs own texts, other pairs, tops
def grams(s):
    w = words(s)
    return {" ".join(w[i:i+12]) for i in range(0, max(0, len(w) - 11))}

my_keys = {"cointracker", "koinly", "coinledger", "tokentax", "zenledger"}
own = []
for t in pkg["texts"]:
    own.append((t["a"] + "-vs-" + t["b"], grams(" ".join([t["why"], t["verdict"], " ".join(t["keyDifferences"]), t["pickAIf"], t["pickBIf"], t["description"]]))))

other = []
for p in pairs:
    ka, kb = p["aSlug"], p["bSlug"]
    if {ka, kb} <= my_keys and any({a, b} == {ka, kb} for a, b in expected):
        continue  # my old entries will be replaced
    other.append(("compare:" + "-vs-".join(sorted([ka, kb])), grams(" ".join([p.get("why", ""), p.get("verdict", ""), " ".join(p.get("keyDifferences") or []), p.get("pickAIf", ""), p.get("pickBIf", "")]))))
for t in tops:
    other.append(("top:" + t["slug"], grams(" ".join([t.get("intro", "") or "", t.get("why", "") or ""] + [f.get("a", "") for f in (t.get("faq") or [])]))))

for name, gr in own:
    for name2, gr2 in own:
        if name < name2:
            inter = gr & gr2
            if inter: problems.append("12-gram between own %s and %s: %r" % (name, name2, list(inter)[:2]))
    for name2, gr2 in other:
        inter = gr & gr2
        if inter: problems.append("12-gram %s vs %s: %r" % (name, name2, list(inter)[:2]))

# 6. fact check: amounts/counts in why+verdict must exist (comma-normalized) in the union of both cards;
#    attribution is reviewed separately per sentence
def norm(s): return re.sub(r"(\d),(?=\d{3})", r"\1", s)
for t in pkg["texts"]:
    blob = norm(t["why"] + " " + t["verdict"])
    union = norm(corpus[t["a"]] + " " + corpus[t["b"]])
    for m in re.findall(r"[\$€£][\d.,]+", blob):
        amt = m.rstrip(".,")
        if amt not in union:
            problems.append("%s: amount %s not in either card" % (t["a"] + "-vs-" + t["b"], amt))
    for m in re.findall(r"\b(\d{1,3}(?:,\d{3})+|\d{3,6})\+", blob):  # 1,000+ / 1000+ / 10,000 style
        num = m
        if num not in union:
            problems.append("%s: count %s+ not in either card" % (t["a"] + "-vs-" + t["b"], num))

# 6b. attribution audit: print every amount with the app named in its sentence
print("--- attribution audit ---")
for t in pkg["texts"]:
    for s in re.split(r"(?<=[.!?])\s+", t["why"] + " " + t["verdict"]):
        amts = re.findall(r"[\$€£][\d.,]+|\b\d{1,3}(?:,\d{3})?\+", s)
        if amts:
            apps = [n for n in ("Koinly", "CoinTracker", "CoinLedger", "TokenTax", "ZenLedger") if n.lower() in s.lower()]
            print("%s-vs-%s | %-28s | %s" % (t["a"], t["b"], ",".join(apps) or "?", amts))
print("--- end audit ---")
print()

print("desc lengths:", {t["a"] + "-vs-" + t["b"]: len(t["description"]) for t in pkg["texts"]})
print("why lengths:", {t["a"] + "-vs-" + t["b"]: len(t["why"]) for t in pkg["texts"]})
print("starters:", list(starters.keys()))
print()
if problems:
    print("PROBLEMS (%d):" % len(problems))
    for p in problems: print(" -", p)
else:
    print("ALL CHECKS PASSED")
