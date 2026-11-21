import json, re, glob, os, sys

BASE = r"D:\Projects\finance-apps-directory\data-site"
GROUP = "top-free-trading-portfolio-analytics"
W = 12

def norm_tokens(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return s.split()

def grams(tokens, w=W):
    return set(tuple(tokens[i:i+w]) for i in range(len(tokens)-w+1))

def sentences(s):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9$])", s.strip())
    return [p for p in parts if p]

# --- load group texts ---
path = os.path.join(BASE, "compare-texts", GROUP + ".json")
data = json.load(open(path, encoding="utf-8"))
texts = data["texts"]
errors, notes = [], []

# --- per-pair constraint checks ---
for t in texts:
    pid = f"compare:{t['a']}-vs-{t['b']}"
    why, verdict = t["why"], t["verdict"]
    kds = t["keyDifferences"]
    pa, pb, desc = t["pickAIf"], t["pickBIf"], t["description"]
    if not (140 <= len(why)): errors.append(f"{pid}: why too short ({len(why)})")
    ns = len(sentences(why))
    if not (2 <= ns <= 4): errors.append(f"{pid}: why has {ns} sentences")
    if len(verdict) < 80: errors.append(f"{pid}: verdict too short ({len(verdict)})")
    if not (2 <= len(kds) <= 4): errors.append(f"{pid}: {len(kds)} keyDifferences")
    for i, kd in enumerate(kds):
        if len(kd) < 25: errors.append(f"{pid}: kd[{i}] too short ({len(kd)})")
    if len(pa) < 30: errors.append(f"{pid}: pickAIf too short ({len(pa)})")
    if len(pb) < 30: errors.append(f"{pid}: pickBIf too short ({len(pb)})")
    if not (150 <= len(desc) <= 160): errors.append(f"{pid}: description length {len(desc)}")
    if "…" in desc or "..." in desc: errors.append(f"{pid}: description contains ellipsis")

# --- first-4-words check on why openers ---
openers = [tuple(norm_tokens(t["why"])[:4]) for t in texts]
dups = [o for i, o in enumerate(openers) if o in openers[:i]]
if dups:
    errors.append(f"duplicate why openers (first 4 words): {dups}")
else:
    notes.append("why openers first-4-words: all 9 distinct")

# --- slugs match the group pairs ---
groups = json.load(open(os.path.join(BASE, "compare-groups.json"), encoding="utf-8"))
grp = [g for g in groups if g["top"] == GROUP][0]
expected = [(p["a"], p["b"]) for p in grp["pairs"]]
actual = [(t["a"], t["b"]) for t in texts]
if expected != actual:
    errors.append(f"pair order mismatch:\n expected {expected}\n actual   {actual}")
else:
    notes.append("pairs and order match compare-groups.json (slugs unchanged)")

# --- 12-gram cross-page check (methodology of uniqueness-report.json) ---
# corpus: every compare-texts pair page + every tops-content top page
pages = {}
for f in glob.glob(os.path.join(BASE, "compare-texts", "*.json")):
    d = json.load(open(f, encoding="utf-8"))
    for t in d["texts"]:
        pid = f"compare:{t['a']}-vs-{t['b']}"
        parts = [t.get("why",""), t.get("verdict",""), t.get("pickAIf",""), t.get("pickBIf",""), t.get("description","")]
        parts += t.get("keyDifferences", [])
        pages[pid] = norm_tokens(" ".join(parts))
for f in glob.glob(os.path.join(BASE, "tops-content", "*.json")):
    d = json.load(open(f, encoding="utf-8"))
    pid = f"top:{d.get('slug', os.path.basename(f)[:-5])}"
    pages[pid] = norm_tokens(json.dumps(d, ensure_ascii=False))

gram_index = {}
for pid, toks in pages.items():
    for g in grams(toks):
        gram_index.setdefault(g, set()).add(pid)

my_pages = [f"compare:{t['a']}-vs-{t['b']}" for t in texts]
hits = []
for mp in my_pages:
    toks = pages[mp]
    for g in grams(toks):
        others = gram_index.get(g, set()) - {mp}
        if others:
            hits.append((mp, g, sorted(others)))

if hits:
    for mp, g, others in hits:
        errors.append(f"12-gram clash on {mp}: {' '.join(g)!r} also on {others[:4]}{'...' if len(others)>4 else ''}")
else:
    notes.append(f"12-gram cross-page check: 0 clashes across {len(pages)} pages ({len(my_pages)} mine)")

print("== notes ==")
for n in notes: print(" +", n)
print("== errors ==" if errors else "== errors: none ==")
for e in errors: print(" -", e)
sys.exit(1 if errors else 0)
