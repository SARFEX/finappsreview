# -*- coding: utf-8 -*-
"""Read-only validation of the drafted gamified compare texts before writing the package.
Mirrors tools/apply-compare-pairs.mjs limits + tools/check-uniqueness.mjs 12-gram & starter rules
against the existing corpus (compare-pairs.json minus this group's 10 keys, plus tops.json pages)."""
import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, r"D:\Projects\finance-apps-directory\tmp-editor-gamified")
from texts import TEXTS

ROOT = r"D:\Projects\finance-apps-directory"
GROUP = "top-gamified-finance-apps"
MINE = {"fortune-city", "hunter-vault", "roostermoney", "gimi", "modak"}

problems = []

def sentences(s):
    # split on .!? followed by whitespace+capital, ignoring decimals like $15.99 / €2.99
    parts = re.split(r"(?<=[^\d\s])[.!?]\s+(?=[A-Z\"'])", s)
    return [p.strip() for p in parts if p.strip()]

# --- structural checks (mirror apply script) ---
for i, t in enumerate(TEXTS, 1):
    k = f"{t['a']}|{t['b']}"
    why, v = t["why"], t["verdict"]
    if len(why.strip()) < 140: problems.append(f"{i} {k}: why <140 ({len(why.strip())})")
    if len(v.strip()) < 80: problems.append(f"{i} {k}: verdict <80 ({len(v.strip())})")
    kd = t["keyDifferences"]
    if not (2 <= len(kd) <= 4): problems.append(f"{i} {k}: keyDifferences count {len(kd)}")
    for x in kd:
        if len(x.strip()) < 25: problems.append(f"{i} {k}: KD <25 chars: {x[:40]}")
    if len(t["pickAIf"].strip()) < 30: problems.append(f"{i} {k}: pickAIf <30")
    if len(t["pickBIf"].strip()) < 30: problems.append(f"{i} {k}: pickBIf <30")
    d = t["description"]
    if not (150 <= len(d) <= 160): problems.append(f"{i} {k}: description {len(d)} chars (need 150-160): {d}")
    if "…" in d or "..." in d: problems.append(f"{i} {k}: description has ellipsis")
    n = len(sentences(why))
    if not (2 <= n <= 4): problems.append(f"{i} {k}: why has {n} sentences (need 2-4)")
    for f in (why, v, " ".join(kd), t["pickAIf"], t["pickBIf"], d):
        if "…" in f: problems.append(f"{i} {k}: ellipsis char in body text")

# --- corpus for uniqueness ---
pairs = json.load(open(fr"{ROOT}\data-site\compare-pairs.json", encoding="utf-8"))
tops = json.load(open(fr"{ROOT}\data-site\tops.json", encoding="utf-8"))
keyOf = lambda a, b: {a, b}
corpus = []
for p in pairs:
    if keyOf(p["aSlug"], p["bSlug"]) in [keyOf(t["a"], t["b"]) for t in TEXTS] and \
       p["aSlug"] in MINE and p["bSlug"] in MINE:
        continue  # replaced by my new texts
    corpus.append(("compare:" + "-vs-".join(sorted([p["aSlug"], p["bSlug"]])),
                   " ".join([p["why"], p["verdict"], " ".join(p.get("keyDifferences") or []),
                            p.get("pickAIf") or "", p.get("pickBIf") or ""])))
for t in tops:
    corpus.append(("top:" + t["slug"], " ".join([t["intro"], t["why"]] +
                   [f["a"] for f in (t.get("faq") or [])])))

def words(s): return re.findall(r"[a-z0-9']+", s.lower())
def grams(s):
    w = words(s)
    return {" ".join(w[i:i+12]) for i in range(len(w) - 11)}

corpus_grams = {}
for k, s in corpus:
    for g in grams(s):
        corpus_grams.setdefault(g, []).append(k)

# within-package 12-gram repeats
seen = {}
for i, t in enumerate(TEXTS, 1):
    text = " ".join([t["why"], t["verdict"], " ".join(t["keyDifferences"]), t["pickAIf"], t["pickBIf"]])
    for g in grams(text):
        seen.setdefault(g, []).append(i)
for g, idxs in seen.items():
    if len(idxs) > 1:
        problems.append(f"12-gram repeated inside package ({idxs}): {g[:70]}")
# package vs corpus
for i, t in enumerate(TEXTS, 1):
    text = " ".join([t["why"], t["verdict"], " ".join(t["keyDifferences"]), t["pickAIf"], t["pickBIf"]])
    for g in grams(text):
        if g in corpus_grams:
            problems.append(f"text {i} ({t['a']}|{t['b']}) 12-gram also on {corpus_grams[g][:3]}: {g[:70]}")

# --- starter rule ---
starters_pkg = [" ".join(words(t["why"])[:4]) for t in TEXTS]
if len(set(starters_pkg)) != 10:
    problems.append(f"package starters not all distinct: {starters_pkg}")
corp_starters = {}
for p in pairs:
    if p["aSlug"] in MINE and p["bSlug"] in MINE: continue
    w = words(p["why"])
    if len(w) >= 4:
        corp_starters.setdefault(" ".join(w[:4]), []).append(p.get("category"))
for t in TEXTS:
    s = " ".join(words(t["why"])[:4])
    if s in corp_starters:
        print(f"NOTE starter matches existing page(s) {corp_starters[s]}: '{s}'")

# --- descriptions unique ---
descs = [t["description"] for t in TEXTS]
if len(set(descs)) != 10: problems.append("descriptions not all distinct")

# --- superlative scan (manual review aid) ---
for i, t in enumerate(TEXTS, 1):
    for f in ("why", "verdict", "pickAIf", "pickBIf", "description"):
        for m in re.findall(r"\b(best|cheapest|most\b|#1|top-rated|leading|superior|the only)\b", getattr(t, f) if False else t[f], re.I):
            print(f"REVIEW superlative '{m}' in text {i} field {f}")

print(f"why lengths: {[len(t['why']) for t in TEXTS]}")
print(f"description lengths: {[len(t['description']) for t in TEXTS]}")
print(f"starters: {starters_pkg}")
print()
print("first sentences:")
for i, t in enumerate(TEXTS, 1):
    print(f"  {i} [{t['a']} vs {t['b']}] {sentences(t['why'])[0]}")
print()
print(f"PROBLEMS: {len(problems)}")
for p in problems: print(" -", p)
