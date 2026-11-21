"""Randomly select 3 quotes per opinions file. Fixed seed for reproducibility."""
import json, random, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = pathlib.Path(r"D:\Projects\finance-apps-directory\data-site\opinions")
FILES = ["manager.json", "onbalance.json", "bluecoins.json", "monarch-money.json"]
SEED = 20261119
rng = random.Random(SEED)

out = []
for fname in FILES:
    data = json.loads((BASE / fname).read_text(encoding="utf-8"))
    ops = data["opinions"]
    idxs = sorted(rng.sample(range(len(ops)), 3))
    print(f"=== {fname} (slug={data['slug']}, total={len(ops)}) seed={SEED} idx={idxs}")
    for i in idxs:
        op = ops[i]
        print(f"  [{i}] {op['platform']} | {op['author']} | {op['url']}")
        print(f"      quote: {op['quote'][:120]}{'...' if len(op['quote'])>120 else ''}")
        out.append({"file": fname, "idx": i, "op": op})

pathlib.Path(r"D:\Projects\finance-apps-directory\.tmp-quote-verify\selected.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\nTotal selected: {len(out)}")
