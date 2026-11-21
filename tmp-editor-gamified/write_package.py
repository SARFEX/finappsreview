# -*- coding: utf-8 -*-
"""Write the top-gamified-finance-apps compare-texts package from the validated draft."""
import json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, r"D:\Projects\finance-apps-directory\tmp-editor-gamified")
from texts import TEXTS

ROOT = r"D:\Projects\finance-apps-directory"

# exact expected pair set from compare-groups.json
groups = json.load(open(fr"{ROOT}\data-site\compare-groups.json", encoding="utf-8"))
g = [x for x in groups if x["top"] == "top-gamified-finance-apps"][0]
expected = {frozenset((p["a"], p["b"])) for p in g["pairs"]}
got = {frozenset((t["a"], t["b"])) for t in TEXTS}
assert expected == got, f"pair set mismatch: missing {expected - got}, extra {got - expected}"
assert len(TEXTS) == 10 == len(g["pairs"])

pkg = {"top": "top-gamified-finance-apps",
       "texts": [{"a": t["a"], "b": t["b"], "why": t["why"], "verdict": t["verdict"],
                  "keyDifferences": t["keyDifferences"], "pickAIf": t["pickAIf"],
                  "pickBIf": t["pickBIf"], "description": t["description"]} for t in TEXTS]}
out = fr"{ROOT}\data-site\compare-texts\top-gamified-finance-apps.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")

# read back and verify
back = json.load(open(out, encoding="utf-8"))
print("top:", back["top"], "| texts:", len(back["texts"]))
print("keys per text:", sorted(back["texts"][0].keys()))
print("pairs:", [f"{t['a']}|{t['b']}" for t in back["texts"]])
print("desc lengths:", [len(t["description"]) for t in back["texts"]])
