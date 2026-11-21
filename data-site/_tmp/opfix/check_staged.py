"""Check staged packages against the validator rules (same logic as tools/check-opinions.mjs)."""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT

D = os.path.join(ROOT, "data-site", "_tmp", "opfix", "staged")
targets = json.load(open(os.path.join(ROOT, "data-site", "opinions-targets.json"), encoding="utf-8"))
target_slugs = {t["slug"] for t in targets}

def words(s):
    return re.findall(r"[a-z0-9']+", (s or "").lower())

def shingles(s, n=6):
    w = words(s)
    return {" ".join(w[i:i+n]) for i in range(len(w) - n + 1)}

problems = []
for f in sorted(os.listdir(D)):
    if not f.endswith(".json"):
        continue
    tag = f[:-5]
    pkg = json.load(open(os.path.join(D, f), encoding="utf-8"))
    if tag not in target_slugs:
        problems.append(f"{tag}: slug not in targets")
    ops = pkg["opinions"]
    if len(ops) < 6:
        problems.append(f"{tag}: ops={len(ops)} <6")
    neg = sum(1 for o in ops if o.get("sentiment") == "negative")
    pos = sum(1 for o in ops if o.get("sentiment") == "positive")
    if neg < 2:
        problems.append(f"{tag}: neg={neg} <2")
    if pos < 2:
        problems.append(f"{tag}: pos={pos} <2")
    seen = {}
    for o in ops:
        u = o.get("url") or ""
        if not u.startswith("https://"):
            problems.append(f"{tag}: not https {u[:60]}")
        if u in seen:
            problems.append(f"{tag}: dup url {u[:60]}")
        seen[u] = 1
        if not o.get("platform"):
            problems.append(f"{tag}: no platform {u[:40]}")
        if not o.get("quote") or len(str(o.get("quote")).strip()) < 40:
            problems.append(f"{tag}: quote<40 {u[:60]}")
        if o.get("sentiment") not in ("positive", "negative", "mixed", "neutral"):
            problems.append(f"{tag}: bad sentiment {u[:40]}")
    for key in ("pros", "cons"):
        arr = pkg.get(key) or []
        if len(arr) < 3:
            problems.append(f"{tag}: {key}={len(arr)} <3")
        for it in arr:
            if not it.get("text") or len(str(it["text"]).strip()) < 15:
                problems.append(f"{tag}: {key} text<15")
            if not isinstance(it.get("support"), (int, float)) or it["support"] < 1:
                problems.append(f"{tag}: {key} support<1")
            sh = shingles(it.get("text"))
            backed = any(sh & shingles(o.get("quote")) for o in ops)
            if not backed:
                problems.append(f"{tag}: {key} not backed: {str(it.get('text'))[:40]}")
    if not pkg.get("verdict") or len(pkg["verdict"].strip()) < 120:
        problems.append(f"{tag}: verdict<120")
    if re.search(r"JSON-LD", json.dumps(pkg)):
        problems.append(f"{tag}: JSON-LD in texts")

print("problems:", len(problems))
cnt = collections.Counter(p.split(":")[0] for p in problems)
for t, c in sorted(cnt.items()):
    print(f"  {t}: {c}")
for p in problems[:40]:
    print("  *", p)
