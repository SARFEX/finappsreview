"""List dup groups per non-reddit platform, with quote heads and dates for manual page mapping."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

plan = {}
if os.path.exists(os.path.join(ROOT, "data-site", "_tmp", "opfix", "url_plan.json")):
    plan = json.load(open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "url_plan.json"), encoding="utf-8"))

for slug in sorted(os.listdir(OPS_DIR)):
    if not slug.endswith(".json"):
        continue
    tag = slug[:-5]
    pkg = load_pkg(tag)
    for url, idxs in dup_groups(pkg).items():
        key = str(url)
        if any(str(i) in plan.get(tag, {}) and plan[tag][str(i)].get("url") for i in idxs):
            continue
        print(f"== {tag} | {url}")
        for i in idxs:
            o = pkg["opinions"][i]
            print(f"   [{i}] {o.get('date')} | {o.get('platform')} | {qhead(o['quote'],70)}")
