# -*- coding: utf-8 -*-
"""Final end-to-end check reading the WRITTEN package file."""
import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"D:\Projects\finance-apps-directory"
pkg = json.load(open(fr"{ROOT}\data-site\compare-texts\top-gamified-finance-apps.json", encoding="utf-8"))
pairs = json.load(open(fr"{ROOT}\data-site\compare-pairs.json", encoding="utf-8"))
tops = json.load(open(fr"{ROOT}\data-site\tops.json", encoding="utf-8"))
groups = json.load(open(fr"{ROOT}\data-site\compare-groups.json", encoding="utf-8"))
g = [x for x in groups if x["top"] == pkg["top"]][0]
MINE = {frozenset((p["a"], p["b"])) for p in g["pairs"]}

problems = []
if pkg["top"] != "top-gamified-finance-apps": problems.append("top field wrong")
if {frozenset((t["a"], t["b"])) for t in pkg["texts"]} != MINE: problems.append("pair set mismatch")

def sentences(s):
    return [p for p in re.split(r"(?<=[^\d\s])[.!?]\s+(?=[A-Z\"'])", s) if p.strip()]
def words(s): return re.findall(r"[a-z0-9']+", s.lower())
def grams(s):
    w = words(s)
    return {" ".join(w[i:i+12]) for i in range(len(w) - 11)}

corpus = []
for p in pairs:
    if frozenset((p["aSlug"], p["bSlug"])) in MINE: continue
    corpus.append(" ".join([p["why"], p["verdict"], " ".join(p.get("keyDifferences") or []),
                            p.get("pickAIf") or "", p.get("pickBIf") or ""]))
for t in tops:
    corpus.append(" ".join([t["intro"], t["why"]] + [f["a"] for f in (t.get("faq") or [])]))
cgrams = set().union(*[grams(s) for s in corpus])

seen = {}
for i, t in enumerate(pkg["texts"], 1):
    k = f"{t['a']}|{t['b']}"
    if len(t["why"].strip()) < 140: problems.append(f"{k}: why <140")
    if not (2 <= len(sentences(t["why"])) <= 4): problems.append(f"{k}: why sentences {len(sentences(t['why']))}")
    if len(t["verdict"].strip()) < 80: problems.append(f"{k}: verdict <80")
    if not (2 <= len(t["keyDifferences"]) <= 4) or any(len(x.strip()) < 25 for x in t["keyDifferences"]):
        problems.append(f"{k}: keyDifferences invalid")
    if len(t["pickAIf"].strip()) < 30 or len(t["pickBIf"].strip()) < 30: problems.append(f"{k}: pick <30")
    d = t["description"]
    if not (150 <= len(d) <= 160) or "…" in d: problems.append(f"{k}: description {len(d)}")
    text = " ".join([t["why"], t["verdict"], " ".join(t["keyDifferences"]), t["pickAIf"], t["pickBIf"]])
    for gr in grams(text):
        if gr in cgrams: problems.append(f"{k}: 12-gram collides with corpus: {gr[:60]}")
        seen.setdefault(gr, []).append(k)
for gr, ks in seen.items():
    if len(ks) > 1: problems.append(f"internal 12-gram repeat ({ks}): {gr[:60]}")

starters = [" ".join(words(t["why"])[:4]) for t in pkg["texts"]]
if len(set(starters)) != 10: problems.append(f"starters repeat: {starters}")
corp_starters = {" ".join(words(p["why"])[:4]) for p in pairs
                 if frozenset((p["aSlug"], p["bSlug"])) not in MINE}
overlap = set(starters) & corp_starters
print("starter overlap with corpus (allowed <4 same-category, 0 = clean):", overlap or "none")
print("PROBLEMS:", len(problems))
for p in problems: print(" -", p)
