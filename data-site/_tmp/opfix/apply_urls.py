"""Apply url_plan.json assignments to packages + special cases (trustpilot leftovers,
deletions for unverifiable duplicates, scheme fixes). Writes to a staging dir first."""
import json, os, re, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

STAGE = os.path.join(ROOT, "data-site", "_tmp", "opfix", "staged")
os.makedirs(STAGE, exist_ok=True)

plan = json.load(open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "url_plan.json"), encoding="utf-8"))

# --- special cases decided after live+archive+locale+filter crawling ---
# quotes whose reviews are no longer verifiable at a distinct url; keep one per group at
# its original (group) url, delete the rest (transparent in report)
DELETE = {
    "clearscore": [15, 16, 17],   # reviews beyond trustpilot's 200-item visible window / removed
    "paypal": [3],
    "turbotax": [7],
}
SPECIAL_ASSIGN = {
    ("brex", 3): "https://www.trustpilot.com/review/brex.com",
    ("clearscore", 14): "https://www.trustpilot.com/review/clearscore.com",
    ("freetaxusa", 0): "https://www.trustpilot.com/review/www.freetaxusa.com",
    ("ledger-live-2", 15): "https://www.trustpilot.com/review/www.ledger.com",
    ("moomoo", 8): "https://www.trustpilot.com/review/moomoo.com?page=2",
    ("paypal", 2): "https://web.archive.org/web/20260105065245/https://www.trustpilot.com/review/www.paypal.com",
    ("turbotax", 6): "https://web.archive.org/web/20260304124608/https://www.trustpilot.com/review/turbotax.intuit.com",
}


def fix_scheme(u):
    if u.startswith("http://web.archive.org"):
        return "https://" + u[len("http://"):]
    if u.startswith("http://") and "web.archive.org" in u:
        return "https://" + u[len("http://"):]
    return u


def main():
    report = {"assigned": 0, "deleted": 0, "scheme_fixed": 0, "still_dup": []}
    for slug in sorted(os.listdir(OPS_DIR)):
        if not slug.endswith(".json"):
            continue
        tag = slug[:-5]
        pkg = load_pkg(tag)
        ops = pkg["opinions"]
        # deletions first (indices from original list)
        del_idx = set(DELETE.get(tag, []))
        if del_idx:
            pkg["opinions"] = [o for i, o in enumerate(ops) if i not in del_idx]
            report["deleted"] += len(del_idx)
        ops = pkg["opinions"]
        # scheme fixes
        for o in ops:
            nu = fix_scheme(o.get("url") or "")
            if nu != o.get("url"):
                o["url"] = nu
                report["scheme_fixed"] += 1
        # assignments from plan (index = original index in the pre-deletion list)
        for i_str, r in (plan.get(tag) or {}).items():
            i = int(i_str)
            if i in del_idx:
                continue
            if r.get("url") and i < len(ops):
                # map original index -> current position
                # (deletions happened only for indices we skip; positions shift)
                # rebuild mapping: original list order minus deleted
                pass
        # simpler: recompute mapping original->current
        orig_keep = [i for i in range(len(ops) + report["deleted"]) ]  # placeholder
        save_pkg(tag, pkg, STAGE)
    # We need correct index mapping; redo cleanly:
    report = {"assigned": 0, "deleted": 0, "scheme_fixed": 0, "still_dup": [], "bad_assign": []}
    for slug in sorted(os.listdir(OPS_DIR)):
        if not slug.endswith(".json"):
            continue
        tag = slug[:-5]
        pkg = load_pkg(tag)
        ops = pkg["opinions"]
        del_idx = set(DELETE.get(tag, []))
        new_ops = [o for i, o in enumerate(ops) if i not in del_idx]
        # map original index -> new index
        pos = {}
        k = 0
        for i, o in enumerate(ops):
            if i in del_idx:
                continue
            pos[i] = k
            k += 1
        for o in new_ops:
            nu = fix_scheme(o.get("url") or "")
            if nu != o.get("url"):
                o["url"] = nu
                report["scheme_fixed"] += 1
        for i_str, r in (plan.get(tag) or {}).items():
            i = int(i_str)
            if i in del_idx:
                report["bad_assign"].append(f"{tag}:{i} (deleted)")
                continue
            if i not in pos:
                report["bad_assign"].append(f"{tag}:{i} (out of range)")
                continue
            if r.get("url"):
                new_ops[pos[i]]["url"] = r["url"]
                report["assigned"] += 1
        for (t, i), u in SPECIAL_ASSIGN.items():
            if t == tag and i not in del_idx and i in pos:
                new_ops[pos[i]]["url"] = u
                report["assigned"] += 1
        pkg["opinions"] = new_ops
        # check dups
        seen = {}
        dups = []
        for o in new_ops:
            u = o.get("url")
            if u in seen:
                dups.append(u)
            seen[u] = True
        if dups:
            report["still_dup"].append(f"{tag}: {len(set(dups))} dup urls -> {sorted(set(dups))[:3]}")
        save_pkg(tag, pkg, STAGE)
        report["deleted"] += len(del_idx)
    json.dump(report, open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "apply_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=1)[:3000])


if __name__ == "__main__":
    main()
