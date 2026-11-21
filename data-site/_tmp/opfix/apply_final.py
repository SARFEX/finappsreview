"""Final apply: plan assignments + special assignments + quote update + deletions.
Rule for stragglers: first pending index keeps the group's original url; the rest are
deleted (their source reviews became unverifiable at any distinct URL)."""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

STAGE = os.path.join(ROOT, "data-site", "_tmp", "opfix", "staged")
os.makedirs(STAGE, exist_ok=True)
plan = json.load(open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "url_plan.json"), encoding="utf-8"))

SPECIAL_ASSIGN = {
    ("ynab", 15): "https://news.ycombinator.com/item?id=39275766",
    ("bluecoins", 12): "https://xdaforums.com/t/app-4-1-editors-choice-bluecoins-finance-budget.3359769/",
    ("tangem-wallet", 19): "https://bitcointalk.org/index.php?topic=5545902.0",
    ("brex", 3): "https://www.trustpilot.com/review/brex.com",
    ("clearscore", 14): "https://www.trustpilot.com/review/clearscore.com",
    ("freetaxusa", 0): "https://www.trustpilot.com/review/www.freetaxusa.com",
    ("ledger-live-2", 15): "https://www.trustpilot.com/review/www.ledger.com",
    ("moomoo", 8): "https://www.trustpilot.com/review/moomoo.com?page=2",
    ("paypal", 2): "https://web.archive.org/web/20260105065245/https://www.trustpilot.com/review/www.paypal.com",
    ("turbotax", 6): "https://web.archive.org/web/20260304124608/https://www.trustpilot.com/review/turbotax.intuit.com",
    ("ledger-live-2", 1): "https://www.reddit.com/r/ledgerwallet/comments/1hlhk1g/my_experience_with_ledger/",
    ("pocketsmith", 5): "https://www.reddit.com/r/mintuit/comments/18tl8lv/after_further_evaluation_im_paying_for/",
    ("bobby", 3): "https://www.reddit.com/r/iosapps/comments/18ip927/best_app_on_2023_for_tracking_subscriptions/kdezrdl/",
    ("bluecoins", 11): "https://xdaforums.com/posts/66879903/",
    ("moomoo", 10): "https://www.trustpilot.com/reviews/67fee79aef0e74069f5a6377",
    ("ledger-live-2", 13): "https://www.trustpilot.com/reviews/6987aeb8d582d0587d9ec5b7",
    ("ledger-live-2", 14): "https://www.trustpilot.com/reviews/6984ab714ef419f393db35ab",
    ("ledger-live-2", 16): "https://www.trustpilot.com/reviews/6975f227485e5485ddc1e32c",
}
# quote updated to the current verbatim comment text (comment was edited on reddit)
QUOTE_UPDATE = {
    ("bobby", 3): "I use Bobby - don\u2019t think they have a macOS app though.",
}


def fix_scheme(u):
    if u.startswith("http://") and "web.archive.org" in u:
        return "https://" + u[len("http://"):]
    return u


EXTRA_DELETE = {"clearscore": [15], "ledger-live-2": [0], "moomoo": [1], "monarch-money": [7], "paypal": [3], "turbotax": [7]}


def main():
    report = {"assigned": 0, "special": 0, "deleted": [], "quote_updated": [], "still_dup": [], "kept_at_base": []}
    for slug in sorted(os.listdir(OPS_DIR)):
        if not slug.endswith(".json"):
            continue
        tag = slug[:-5]
        pkg = load_pkg(tag)
        ops = pkg["opinions"]
        # per-group decisions for still-pending groups
        delete_idx = set(EXTRA_DELETE.get(tag, []))
        for url, idxs in dup_groups(pkg).items():
            pend = [i for i in idxs if not plan.get(tag, {}).get(str(i), {}).get("url")
                    and (tag, i) not in SPECIAL_ASSIGN]
            if not pend:
                continue
            # first pending keeps original url (scheme-fixed), rest deleted
            delete_idx.update(pend[1:])
            report["kept_at_base"].append(f"{tag}:{pend[0]} <- {url[:70]}")
        new_ops = [o for i, o in enumerate(ops) if i not in delete_idx]
        pos = {}
        for k, i in enumerate([i for i in range(len(ops)) if i not in delete_idx]):
            pos[i] = k
        for o in new_ops:
            o["url"] = fix_scheme(o.get("url") or "")
        for i_str, r in (plan.get(tag) or {}).items():
            i = int(i_str)
            if i in delete_idx or i not in pos:
                continue
            if r.get("url"):
                new_ops[pos[i]]["url"] = r["url"]
                report["assigned"] += 1
        for (t, i), u in SPECIAL_ASSIGN.items():
            if t == tag and i not in delete_idx and i in pos:
                new_ops[pos[i]]["url"] = u
                report["special"] += 1
        for (t, i), q in QUOTE_UPDATE.items():
            if t == tag and i not in delete_idx and i in pos:
                new_ops[pos[i]]["quote"] = q
                report["quote_updated"].append(f"{tag}:{i}")
        for i in sorted(delete_idx):
            report["deleted"].append(f"{tag}:{i}")
        pkg["opinions"] = new_ops
        seen = collections.Counter(o.get("url") for o in new_ops)
        dups = [u for u, c in seen.items() if c > 1]
        if dups:
            report["still_dup"].append(f"{tag}: {dups[:3]}")
        save_pkg(tag, pkg, STAGE)
        report["deleted"].extend([])  # keep order stable
    json.dump(report, open(os.path.join(ROOT, "data-site", "_tmp", "opfix", "final_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in report.items()}, ensure_ascii=False, indent=1))
    print("still_dup:", report["still_dup"])


if __name__ == "__main__":
    main()
