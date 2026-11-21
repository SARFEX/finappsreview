# Read-only replica of tools/apply-alternatives.mjs validation for the Xero package.
import json, re, sys

ROOT = "D:/Projects/finance-apps-directory"
pkg = json.load(open(ROOT + "/data-site/alternatives-content/Xero.json", encoding="utf-8"))
apps = json.load(open(ROOT + "/database/apps.json", encoding="utf-8"))
targets = json.load(open(ROOT + "/data-site/alternatives-targets.json", encoding="utf-8"))
by_slug = {a["slug"]: a for a in apps}

problems = []
tag = pkg.get("target") or "Xero.json"

target = next((t for t in targets if t.get("name") == pkg.get("targetName")
               or (pkg.get("targetSlug") and t.get("slug") == pkg.get("targetSlug"))), None)
if not target:
    problems.append("target not found in alternatives-targets.json")
if not pkg.get("urlKey") or not re.fullmatch(r"[a-z0-9-]{2,60}", pkg["urlKey"]):
    problems.append(f"urlKey invalid: {pkg.get('urlKey')}")

alts = pkg.get("alternatives") or []
if not (6 <= len(alts) <= 12):
    problems.append(f"alternatives count {len(alts)} not in 6..12")
slugs = [a["slug"] for a in alts]
if len(set(slugs)) != len(slugs):
    problems.append("duplicate slugs in alternatives")
for s in slugs:
    app = by_slug.get(s)
    if not app:
        problems.append(f"slug outside database: {s}")
    elif app.get("status") == "discontinued":
        problems.append(f"discontinued slug: {s}")
    elif pkg.get("targetSlug") and s == pkg["targetSlug"]:
        problems.append(f"alternative equals target: {s}")
for a in alts:
    if not a.get("blurb") or len(a["blurb"].strip()) < 60:
        problems.append(f"blurb too short: {a.get('slug')} ({len(a.get('blurb','').strip())})")
    if not a.get("bestFor") or len(a["bestFor"].strip()) < 15:
        problems.append(f"bestFor too short: {a.get('slug')} ({len(a.get('bestFor','').strip())})")

t_len = len(pkg.get("title") or "")
d_len = len(pkg.get("description") or "")
i_len = len((pkg.get("intro") or "").strip())
if not (15 <= t_len <= 70): problems.append(f"title length {t_len} not in 15..70")
if not (70 <= d_len <= 170): problems.append(f"description length {d_len} not in 70..170")
if i_len < 200: problems.append(f"intro length {i_len} < 200")

faq = pkg.get("faq")
if faq is not None:
    if not (3 <= len(faq) <= 6):
        problems.append(f"faq count {len(faq)} not in 3..6")
    else:
        for it in faq:
            if len(it.get("q", "")) < 15: problems.append(f"faq q too short: {it.get('q','')}")
            if len(it.get("a", "")) < 40: problems.append(f"faq a too short: {it.get('q','')}")

# onbalance rule (target is business-accounting -> not personal, must NOT be enforced)
tc = by_slug.get(pkg.get("targetSlug") or "", {})
personal = (tc.get("category") in ("budgeting", "personal-finance")) or pkg.get("targetName") == "Mint"
ob = by_slug.get("onbalance")
if ob and ob.get("status") != "discontinued" and personal and "onbalance" not in slugs:
    problems.append("onbalance rule violated (personal target without onbalance)")

# keyword / tone spot-checks
all_text = " ".join([pkg.get("title",""), pkg.get("description",""), pkg.get("intro","")]
                    + [a["blurb"] + " " + a["bestFor"] for a in alts]
                    + [i["q"] + " " + i["a"] for i in (faq or [])])
for kw in ["Xero alternatives", "free", "offline", "open-source"]:
    print(f"keyword '{kw}': {all_text.lower().count(kw.lower())} occurrence(s)")
for bad in ["shocking", "you won't believe", "game-changing", "#1", "best-kept secret", "insane"]:
    if bad.lower() in all_text.lower():
        problems.append(f"clickbait phrase found: {bad}")

print(f"title={t_len} desc={d_len} intro={i_len} alts={len(alts)} faq={len(faq or [])}")
if problems:
    print("PROBLEMS:")
    for p in problems: print(" -", p)
    sys.exit(1)
print("ALL CHECKS PASSED (read-only replica of tools/apply-alternatives.mjs rules)")
