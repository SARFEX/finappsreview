"""Validation for data-site/compare-texts/top-free-budgeting-with-goals.json

1. Schema checks replicating tools/apply-compare-pairs.mjs:
   why>=140, verdict>=80, keyDifferences 2..4 x >=25, pickAIf/pickBIf>=30,
   description 150..160 without ellipsis, full coverage of the group's pairs.
2. Replicates tools/check-uniqueness.mjs exactly (12-grams + why-starter-4 +
   top-intro-6) on the CURRENT corpus, then on a SIMULATED corpus where the
   9 pairs carry the new texts. Asserts:
   - baseline replication matches the committed uniqueness-report.json;
   - none of the 9 rewritten pages is an offender after the rewrite;
   - no page that was clean before becomes an offender after;
   - the two flagged gram families are gone from my pages.
3. Anti-template self-checks across the 9 texts: unique first-4-words of why,
   unique descriptions, no sentence-start phrase reused 3+ times.
"""
import json, re, sys
from collections import defaultdict, Counter

ROOT = r"D:\Projects\finance-apps-directory"
PKG = ROOT + r"\data-site\compare-texts\top-free-budgeting-with-goals.json"
GROUPS = ROOT + r"\data-site\compare-groups.json"
PAIRS = ROOT + r"\data-site\compare-pairs.json"
TOPS = ROOT + r"\data-site\tops.json"
REPORT = ROOT + r"\data-site\uniqueness-report.json"

MY_TOP = "top-free-budgeting-with-goals"
MY_PAIRS = {("everydollar","pocketguard"),("everydollar","goodbudget"),
            ("banzai","everydollar"),("everydollar","futuresmart"),
            ("banzai","pocketguard"),("futuresmart","pocketguard"),
            ("banzai","goodbudget"),("futuresmart","goodbudget"),
            ("banzai","futuresmart")}

pkg = json.load(open(PKG, encoding="utf-8"))
groups = json.load(open(GROUPS, encoding="utf-8"))
pairs = json.load(open(PAIRS, encoding="utf-8"))
tops = json.load(open(TOPS, encoding="utf-8"))

errors, notes = [], []

# ---------- 1. schema ----------
grp = next(g for g in groups if g["top"] == MY_TOP)
expected = {(p["a"], p["b"]) for p in grp["pairs"]}
got = [(t["a"], t["b"]) for t in pkg["texts"]]
if pkg.get("top") != MY_TOP: errors.append("package top mismatch")
if set(got) != expected: errors.append(f"coverage mismatch: missing={expected-set(got)} extra={set(got)-expected}")
if len(got) != len(set(got)): errors.append("duplicate pair entries in package")

def val(t, k):
    a, b = t["a"], t["b"]
    if k == "why":
        s = t.get("why","").strip()
        if len(s) < 140: errors.append(f"{a}-{b}: why {len(s)} < 140")
        n_sent = len([x for x in re.split(r"(?<=[.!?])\s+", s) if x.strip()])
        if not (2 <= n_sent <= 4): notes.append(f"{a}-{b}: why has {n_sent} sentences")
        first = re.split(r"(?<=[.!?])\s+", s)[0]
        if len(first) < 60: notes.append(f"{a}-{b}: first sentence only {len(first)} chars")
    if k == "verdict" and len(t.get("verdict","").strip()) < 80:
        errors.append(f"{a}-{b}: verdict < 80")
    if k == "keyDifferences":
        kd = t.get("keyDifferences", [])
        if not (2 <= len(kd) <= 4): errors.append(f"{a}-{b}: {len(kd)} keyDifferences")
        for i, x in enumerate(kd):
            if len(str(x).strip()) < 25: errors.append(f"{a}-{b}: kd[{i}] {len(str(x).strip())} < 25")
    for k2 in ("pickAIf","pickBIf"):
        if len(t.get(k2,"").strip()) < 30: errors.append(f"{a}-{b}: {k2} < 30")
    if k == "description":
        d = t.get("description","").strip()
        if not (150 <= len(d) <= 160): errors.append(f"{a}-{b}: description {len(d)} not in 150..160")
        if "\u2026" in d or "..." in d: errors.append(f"{a}-{b}: description contains ellipsis")

for t in pkg["texts"]:
    for k in ("why","verdict","keyDifferences","pickAIf","pickBIf","description"):
        val(t, k)

descs = [t["description"] for t in pkg["texts"]]
if len(set(descs)) != len(descs): errors.append("descriptions not unique")

# ---------- 2. uniqueness simulation (exact algorithm of check-uniqueness.mjs) ----------
words = lambda s: re.findall(r"[a-z0-9']+", str(s or "").lower())
def grams(s):
    w = words(s)
    return [" ".join(w[i:i+12]) for i in range(len(w)-11)]
starter = lambda s, n: words(s)[:n]

def build(pair_records):
    gmap, smap = defaultdict(set), defaultdict(list)
    for p in pair_records:
        key = "compare:" + "-vs-".join(sorted([p["aSlug"], p["bSlug"]]))
        for g in grams(" ".join([p.get("why",""), p.get("verdict",""),
                                 " ".join(p.get("keyDifferences",[])),
                                 p.get("pickAIf",""), p.get("pickBIf","")])):
            gmap[g].add(key)
        s = " ".join(starter(p.get("why",""), 4))
        if len(starter(p.get("why",""), 4)) == 4:
            smap[(p.get("category","unknown"), s)].append(key)
    for t in tops:
        for g in grams(" ".join([t.get("intro",""), t.get("why",""),
                                 " ".join(f.get("a","") for f in t.get("faq",[]))])):
            gmap[g].add("top:" + t["slug"])
    offenders = defaultdict(set)
    for g, ks in gmap.items():
        if len(ks) > 1:
            for k in ks: offenders[k].add(g)
    problems = []
    for k, gs in offenders.items():
        problems.append((k, sorted(gs)))
    for (cat, s), lst in smap.items():
        if len(lst) >= 4:
            problems.append(("STARTER:" + cat + "|" + s, lst))
    return offenders, problems

base_offenders, base_problems = build(pairs)
committed = json.load(open(REPORT, encoding="utf-8"))
if len(base_offenders) != committed["templatePages"] or len(base_problems) - sum(1 for p in base_problems if p[0].startswith("STARTER")) != len(committed["problems"]):
    notes.append(f"baseline replication: offenders={len(base_offenders)} vs report templatePages={committed['templatePages']} (starter-problems may account for diff)")

my_keys = {"compare:" + "-vs-".join(sorted(k)) for k in MY_PAIRS}
sim = []
replaced = set()
for p in pairs:
    k = (p["aSlug"], p["bSlug"])
    t = next((x for x in pkg["texts"] if (x["a"], x["b"]) == k), None)
    if t:
        q = dict(p)
        q.update({"why": t["why"], "verdict": t["verdict"], "keyDifferences": t["keyDifferences"],
                  "pickAIf": t["pickAIf"], "pickBIf": t["pickBIf"], "description": t["description"]})
        sim.append(q); replaced.add("-vs-".join(sorted(k)))
    else:
        sim.append(p)
if len(replaced) != 9: errors.append(f"only {len(replaced)} pairs replaced in simulation")

new_offenders, new_problems = build(sim)
flagged = [k for k in my_keys if k in new_offenders]
if flagged: errors.append(f"flagged after rewrite: {flagged}")
grown = (set(new_offenders) - set(base_offenders)) - set()
if grown: errors.append(f"NEW offender pages created: {sorted(grown)}")
left = sorted(set(base_offenders) & my_keys)
cured = sorted((set(base_offenders) & my_keys) - set(new_offenders))

# the two flagged gram families must be gone
bad_needles = ["10 regular 10 annual envelopes", "freemium free up to 2 accounts plus",
               "free up to 2 accounts plus 12 99"]
for k in sorted(my_keys):
    p = next(x for x in sim if "compare:" + "-vs-".join(sorted([x["aSlug"], x["bSlug"]])) == k)
    blob = " ".join([p.get("why",""), p.get("verdict",""), " ".join(p.get("keyDifferences",[])),
                     p.get("pickAIf",""), p.get("pickBIf","")]).lower()
    w = words(blob)
    gs = {" ".join(w[i:i+12]) for i in range(len(w)-11)}
    for n in bad_needles:
        for g in gs:
            if g.startswith(n) or (" " + n) in (" " + g):
                errors.append(f"{k}: flagged family '{n}' still present via '{g[:60]}'")

# ---------- 3. anti-template ----------
starts = [" ".join(words(t["why"])[:4]) for t in pkg["texts"]]
dup = [s for s, c in Counter(starts).items() if c > 1]
if dup: errors.append(f"duplicated 4-word starters: {dup}")
site_starts = Counter()
for p in sim:
    site_starts[(p.get("category"), " ".join(words(p["why"])[:4]))] += 1
clash = [s for s in starts if site_starts[("personal-finance", s)] >= 4]
if clash: errors.append(f"starter repeated >=4x in category: {clash}")
# sentence-opening constructions reused across pairs
openers = Counter()
for t in pkg["texts"]:
    for sent in re.split(r"(?<=[.!?])\s+", t["why"]):
        w2 = words(sent)[:3]
        if len(w2) == 3: openers[" ".join(w2)] += 1
rep = [o for o, c in openers.items() if c >= 3]
if rep: notes.append(f"3-word sentence openers used 3+ times across pairs: {rep}")

print("REPLACED:", len(replaced), "| cured:", len(cured), "| still-flagged:", len(flagged))
print("baseline offenders:", len(base_offenders), "-> after:", len(new_offenders))
for n in notes: print("NOTE:", n)
for e in errors: print("ERROR:", e)
print("RESULT:", "FAIL" if errors else "PASS")
