#!/usr/bin/env python3
"""Validate the rewritten top-debt-payoff-apps-freemium compare-texts package.

Checks:
  A. Package schema + slugs match compare-groups.json pairs.
  B. Per-pair constraints from the ask (lengths, sentence counts, KD items, picks, description).
  C. Anti-template: unique first-4-words of `why` across the 10 pairs.
  D. 12-gram collision simulation replicating tools/check-uniqueness.mjs:
     corpus = compare-pairs.json with the 10 rewritten texts applied + tops.json.
  E. Starter rule (>=4 pairs of one category with same 4-word `why` starter) on the simulated corpus.
"""
import json
import re
import sys
from collections import Counter, defaultdict

ROOT = r"D:\Projects\finance-apps-directory"
PKG = ROOT + r"\data-site\compare-texts\top-debt-payoff-apps-freemium.json"
GROUPS = ROOT + r"\data-site\compare-groups.json"
PAIRS = ROOT + r"\data-site\compare-pairs.json"
TOPS = ROOT + r"\data-site\tops.json"

problems = []
notes = []

with open(PKG, encoding="utf-8") as f:
    pkg = json.load(f)
with open(GROUPS, encoding="utf-8") as f:
    groups = json.load(f)
with open(PAIRS, encoding="utf-8") as f:
    pairs = json.load(f)
with open(TOPS, encoding="utf-8") as f:
    tops = json.load(f)

# --- A. schema + slugs ---
assert pkg["top"] == "top-debt-payoff-apps-freemium", "top mismatch"
group = [g for g in groups if g["top"] == pkg["top"]][0]
expected = [(p["a"], p["b"]) for p in group["pairs"]]
got = [(t["a"], t["b"]) for t in pkg["texts"]]
if got != expected:
    problems.append(f"pair order/slugs mismatch: {got} != {expected}")
for i, t in enumerate(pkg["texts"]):
    missing = [k for k in ("a", "b", "why", "verdict", "keyDifferences", "pickAIf", "pickBIf", "description") if k not in t]
    if missing:
        problems.append(f"text[{i}] ({t.get('a')}-{t.get('b')}): missing keys {missing}")

# --- B. per-pair constraints ---
def sentences(s):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'])", s.strip())
    return [p for p in parts if p.strip()]

first4 = []
descs = []
for i, t in enumerate(pkg["texts"]):
    tag = f"{t['a']}-vs-{t['b']}"
    why, verdict = t["why"], t["verdict"]
    ns = len(sentences(why))
    if not (2 <= ns <= 4):
        problems.append(f"{tag}: why has {ns} sentences (need 2-4)")
    if len(why) < 140:
        problems.append(f"{tag}: why is {len(why)} chars (<140)")
    if len(verdict) < 80:
        problems.append(f"{tag}: verdict is {len(verdict)} chars (<80)")
    kd = t["keyDifferences"]
    if not (2 <= len(kd) <= 4):
        problems.append(f"{tag}: {len(kd)} keyDifferences (need 2-4)")
    for j, item in enumerate(kd):
        if len(item) < 25:
            problems.append(f"{tag}: keyDifferences[{j}] is {len(item)} chars (<25)")
    if len(t["pickAIf"]) < 30:
        problems.append(f"{tag}: pickAIf is {len(t['pickAIf'])} chars (<30)")
    if len(t["pickBIf"]) < 30:
        problems.append(f"{tag}: pickBIf is {len(t['pickBIf'])} chars (<30)")
    d = t["description"]
    if not (150 <= len(d) <= 160):
        problems.append(f"{tag}: description is {len(d)} chars (need 150-160)")
    if "\u2026" in d or "..." in d:
        problems.append(f"{tag}: description contains ellipsis")
    descs.append((tag, d))
    first4.append((tag, " ".join(re.findall(r"[a-z0-9']+", why.lower())[:4])))
    notes.append(f"{tag}: why={len(why)}c/{ns}s, verdict={len(verdict)}c, kd={len(kd)}, desc={len(d)}c")

c = Counter(x[1] for x in first4)
for starter, n in c.items():
    if n > 1:
        problems.append(f"first-4-words repeated {n}x: '{starter}'")
cd = Counter(d for _, d in descs)
for d, n in cd.items():
    if n > 1:
        problems.append(f"description repeated {n}x")

# --- D/E. uniqueness simulation (replicates tools/check-uniqueness.mjs) ---
words = lambda s: re.findall(r"[a-z0-9']+", str(s or "").lower())
grams_of = lambda s: [" ".join(w[i:i+12]) for w in [words(s)] for i in range(0, max(0, len(w) - 11))]

new_texts = {}
for t in pkg["texts"]:
    key = "compare:" + "-vs-".join(sorted([t["a"], t["b"]]))
    new_texts[key] = " ".join([t["why"], t["verdict"], " ".join(t["keyDifferences"]), t["pickAIf"], t["pickBIf"]])

page_text = {}
page_cat = {}
for p in pairs:
    key = "compare:" + "-vs-".join(sorted([p["aSlug"], p["bSlug"]]))
    if key in new_texts:
        page_text[key] = new_texts[key]
    else:
        page_text[key] = " ".join([p.get("why", ""), p.get("verdict", ""), " ".join(p.get("keyDifferences") or []), p.get("pickAIf", ""), p.get("pickBIf", "")])
    page_cat[key] = p.get("category", "unknown")
for t in tops:
    key = "top:" + t["slug"]
    page_text[key] = " ".join([t.get("intro", ""), t.get("why", ""), " ".join((f.get("a", "") for f in t.get("faq") or []))])

grams = defaultdict(set)
for key, txt in page_text.items():
    for g in grams_of(txt):
        grams[g].add(key)

my_keys = set(new_texts)
collisions = []
for g, keys in sorted(grams.items()):
    if len(keys) > 1:
        hit = keys & my_keys
        if hit:
            for k in sorted(hit):
                others = sorted(keys - {k})
                collisions.append((k, g, others[:4], len(keys)))

baseline_offenders_my = set()
old_grams = defaultdict(set)
old_page = {}
for p in pairs:
    key = "compare:" + "-vs-".join(sorted([p["aSlug"], p["bSlug"]]))
    old_page[key] = " ".join([p.get("why", ""), p.get("verdict", ""), " ".join(p.get("keyDifferences") or []), p.get("pickAIf", ""), p.get("pickBIf", "")])
for t in tops:
    old_page["top:" + t["slug"]] = " ".join([t.get("intro", ""), t.get("why", ""), " ".join((f.get("a", "") for f in t.get("faq") or []))])
for key, txt in old_page.items():
    for g in grams_of(txt):
        old_grams[g].add(key)
for g, keys in old_grams.items():
    if len(keys) > 1 and (keys & my_keys):
        baseline_offenders_my |= keys & my_keys

starters = defaultdict(list)
for key, txt in page_text.items():
    if key.startswith("compare:"):
        s4 = " ".join(words(txt)[:4])
        if len(words(s4)) == 4:
            starters[(page_cat[key], s4)].append(key)
for (cat, s4), keys in starters.items():
    if len(keys) >= 4:
        hit = my_keys & set(keys)
        if hit:
            problems.append(f"starter rule: {len(keys)} pairs in '{cat}' start '{s4}...' incl. mine: {sorted(hit)}")

print("== per-pair stats ==")
for n in notes:
    print(" ", n)
print()
print("== baseline (old texts): my flagged pages ==", sorted(baseline_offenders_my))
print()
print("== simulated post-apply collisions involving my pages ==", len(collisions))
for k, g, others, n in collisions:
    print(f"  {k} :: '{g}' :: with {n-1} pages, e.g. {others}")
print()
print("== RESULT:", "FAIL" if problems or collisions else "PASS", "==")
for p in problems:
    print("PROBLEM:", p)
sys.exit(1 if (problems or collisions) else 0)
