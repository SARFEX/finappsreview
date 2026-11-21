"""Convert index-based overrides to quote-head-based (robust to staged index shifts)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

STAGE = os.path.join(ROOT, "data-site", "_tmp", "opfix", "staged")
ov = json.load(open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "backing_overrides.json"), encoding="utf-8"))
out = {}
missing = []
for tag, mp in ov.items():
    pkg = json.load(open(os.path.join(STAGE, tag + ".json"), encoding="utf-8"))
    orig = json.load(open(os.path.join(OPS_DIR, tag + ".json"), encoding="utf-8"))
    newmp = {}
    for prefix, idx in mp.items():
        ref = None
        if idx < len(orig["opinions"]):
            ref = qhead(orig["opinions"][idx].get("quote"), 45)
        if not ref and idx < len(pkg["opinions"]):
            ref = qhead(pkg["opinions"][idx].get("quote"), 45)
        if ref:
            newmp[prefix] = ref
        else:
            missing.append(f"{tag}:{prefix}")
    out[tag] = newmp
json.dump(out, open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "backing_overrides.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("converted. missing refs:", missing)


def resolve_ref(ops, ref):
    for i, o in enumerate(ops):
        if ref and ref in norm(o.get("quote") or ""):
            return i
    return None
