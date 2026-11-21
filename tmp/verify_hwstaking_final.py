#!/usr/bin/env python3
"""Verify the finalized top-hardware-wallets-staking package:
1) all four edited files parse; stale dating strings gone, corrected strings present
2) port of tools/apply-tops-content.mjs validation rules for this package
3) tail fact-block facts cross-checked against database/apps.json + digest card
"""
import json
import re

ROOT = r"D:\Projects\finance-apps-directory"
PKG = ROOT + r"\data-site\tops-content\top-hardware-wallets-staking.json"
TOPS = ROOT + r"\data-site\tops.json"
DIGEST = ROOT + r"\data-site\digest\crypto.json"
DB = ROOT + r"\database\apps.json"

fails = []
oks = []


def check(name, cond, detail=""):
    (oks if cond else fails).append(f"{name}" + (f" — {detail}" if detail and not cond else ""))


pkg = json.load(open(PKG, encoding="utf-8"))
tops = json.load(open(TOPS, encoding="utf-8"))
digest = json.load(open(DIGEST, encoding="utf-8"))
db = json.load(open(DB, encoding="utf-8"))

# ---- 1. stale / corrected strings -----------------------------------------
stale = ["Wallet 4.0 shipped in March 2026", "Wallet 4.0 arrived in March 2026",
         "shipped in March 2026"]
for path, data in [("pkg", pkg), ("tops[top]", next(t for t in tops if t["slug"] == "top-hardware-wallets-staking"))]:
    s = json.dumps(data, ensure_ascii=False)
    for st in stale:
        check(f"{path}: no stale {st!r}", st not in s)

led = next(t for t in pkg["top3"] if t["slug"] == "ledger-live-2")
check("pkg.whyHere has unveiled+April 8", "unveiled in late March 2026 and shipped as version 4.0.0 on April 8, 2026" in led["whyHere"])
check("pkg.strengths[2] corrected", led["strengths"][2] == "Open source under MIT (LedgerHQ/ledger-live): Wallet 4.0 (4.0.0) shipped on April 8, 2026 (unveiled late March 2026) and releases continued into November 2026 (4.26.0\u20134.28.0, Nov 2\u201312)")
check("pkg.lacked 4.28", "4.26.x\u20134.28.x builds from November 2026" in led["lacked"])
check("pkg.why second-pass sentence", "A second pass on 13 November 2026" in pkg["why"])
check("pkg.intro scoped to top-three", "only top-three pick with desktop software" in pkg["intro"])
check("pkg.why no 'strictest'", "strictest" not in pkg["why"])
check("pkg.coolwallet polish", "differs from the other two in form factor" in next(t for t in pkg["top3"] if t["slug"] == "coolwallet")["whyHere"])

dcard = next(c for c in digest if c["slug"] == "ledger-live-2")
check("digest card corrected", dcard["descriptionShort"].endswith("Wallet 4.0 (4.0.0) shipped on April 8, 2026 (unveiled in late March 2026)."))
dbcard = next(a for a in db if a["slug"] == "ledger-live-2")
check("db short corrected", "Wallet 4.0 (4.0.0) shipped on April 8, 2026 (unveiled in late March 2026)." in dbcard["descriptionShort"])
check("db long corrected", "shipped as version 4.0.0 on April 8, 2026, after a late-March 2026 unveiling" in dbcard["descriptionLong"])
check("db long no stale", "shipped in March 2026" not in dbcard["descriptionLong"])

top = next(t for t in tops if t["slug"] == "top-hardware-wallets-staking")
tled = next(t3 for t3 in top["top3"] if t3["slug"] == "ledger-live-2")
check("tops.top3 synced to pkg", tled == led)
check("tops.intro synced", top["intro"] == pkg["intro"])
check("tops.why synced", top["why"] == pkg["why"])

# ---- 2. validator port (tools/apply-tops-content.mjs) ----------------------
check("order length 5..25", 5 <= len(pkg["order"]) <= 25, str(len(pkg["order"])))
check("order unique", len(set(pkg["order"])) == len(pkg["order"]))
by_slug = {a["slug"]: a for a in db}
for s in pkg["order"]:
    check(f"order slug in DB: {s}", s in by_slug)
    check(f"order slug not discontinued: {s}", by_slug.get(s, {}).get("status") != "discontinued")
check("top3 has 3", len(pkg["top3"]) == 3)
for i, t3 in enumerate(pkg["top3"]):
    check(f"top3[{i}] matches order[{i}]", pkg["order"][i] == t3["slug"])
    check(f"top3 {t3['slug']} whyHere >= 40", len(t3["whyHere"].strip()) >= 40, str(len(t3["whyHere"].strip())))
    check(f"top3 {t3['slug']} strengths >= 2", isinstance(t3["strengths"], list) and len(t3["strengths"]) >= 2)
    check(f"top3 {t3['slug']} lacked >= 15", len(t3["lacked"].strip()) >= 15)
    check(f"top3 {t3['slug']} in DB", t3["slug"] in by_slug)
check("title 10..70", 10 <= len(pkg["title"]) <= 70, str(len(pkg["title"])))
check("description 70..170", 70 <= len(pkg["description"]) <= 170, str(len(pkg["description"])))
check("intro >= 120", len(pkg["intro"].strip()) >= 120)
check("faq 3..6", 3 <= len(pkg["faq"]) <= 6)
for i, item in enumerate(pkg["faq"]):
    check(f"faq[{i}] q >= 15", len(item["q"]) >= 15)
    check(f"faq[{i}] a >= 40", len(item["a"]) >= 40)

cats = open(ROOT + r"\site\src\data\categories.ts", encoding="utf-8").read()
m = re.search(r"FEATURE_LABELS[^=]*=\s*\{([\s\S]*?)\n\}", cats)
valid_features = set(re.findall(r"([a-zA-Z]+)\s*:", m.group(1)))
for f in pkg["criteriaFeatures"]:
    check(f"feature key valid: {f}", f in valid_features)

check("apps array present", isinstance(pkg.get("apps"), list))
app_slugs = [a["slug"] for a in pkg["apps"]]
check("apps unique", len(set(app_slugs)) == len(app_slugs))
for a in pkg["apps"]:
    check(f"apps {a['slug']} in DB", a["slug"] in by_slug)
    check(f"apps {a['slug']} in order", a["slug"] in pkg["order"])
    check(f"apps {a['slug']} whyHere >= 50", len(a["whyHere"].strip()) >= 50, str(len(a["whyHere"].strip())))
    check(f"apps {a['slug']} strengths >= 2", len(a["strengths"]) >= 2)
    check(f"apps {a['slug']} lacked >= 15", len(a["lacked"].strip()) >= 15)
for s in pkg["order"]:
    check(f"apps covers order slug {s}", s in app_slugs)
check("apps top3 entries verbatim", all(pkg["apps"][i] == pkg["top3"][i] for i in range(3)))

# onbalance rule
ob = by_slug.get("onbalance")
if ob and ob.get("status") != "discontinued" and "onbalance" not in pkg["order"]:
    feats = pkg.get("criteriaFeatures", top.get("criteria", {}).get("features", []))
    fit_feats = all(f in (ob.get("features") or []) for f in feats)
    fit_price = (pkg.get("pricingModel") or top["criteria"]["pricingModel"]) == ob.get("pricingModel")
    fit_cat = (pkg.get("criteriaCategory") or top["criteria"]["category"]) == ob.get("category")
    check("onbalance rule satisfied", not (fit_feats and fit_price and fit_cat),
          f"feats={fit_feats} price={fit_price} cat={fit_cat}")

for df in ("lastUpdated", "datePublished"):
    if df in pkg:
        check(f"{df} ISO format", re.fullmatch(r"\d{4}-\d{2}-\d{2}", pkg[df]) is not None)

# ---- 3. tail fact cross-check vs catalog -----------------------------------
def card(slug):
    return next(c for c in digest if c["slug"] == slug)

ok1 = card("onekey")
check("onekey platforms == 6 incl web", ok1["platforms"] == ["windows", "macos", "linux", "android", "ios", "web"])
check("onekey openSource", ok1["openSource"] is True)
dbok = by_slug["onekey"]
check("onekey certs match text", dbok["certifications"] == ["ISO/IEC 27001", "EN 18031 (EU NB certification)", "EAL6+ (secure element)", "SlowMist audit"])
check("onekey priceDetails source", "Classic 1S" in dbok["priceDetails"] and "Pro 2" in dbok["priceDetails"])

dc = card("d-cent-wallet")
check("dcent platforms mobile only", dc["platforms"] == ["android", "ios"])
check("dcent openSource false", dc["openSource"] is False)
dbdc = by_slug["d-cent-wallet"]
check("dcent priceDetails match text", all(x in dbdc["priceDetails"] for x in ["$230", "$109", "$159", "$29"]))
check("dcent latestVersion None", dbdc.get("latestVersion") is None)

sx = card("secux-wallet")
check("secux platforms mobile only", sx["platforms"] == ["android", "ios"])
check("secux openSource false", sx["openSource"] is False)
check("secux yearLatestRelease 2025", sx["yearLatestRelease"] == 2025)
dbsx = by_slug["secux-wallet"]
check("secux priceDetails match text", all(x in dbsx["priceDetails"] for x in ["$69", "$99", "$199"]))
check("secux latestVersion firmware v1.83", dbsx.get("latestVersion") == "firmware v1.83 (V20/W20/W10)")

# tangem/ledger/coolwallet card agreement for apps duplication sanity
check("digest tangem family pack 144.80", "$144.80" in card("tangem-wallet")["priceDetails"])

print(f"PASS {len(oks)} / FAIL {len(fails)}")
for f in fails:
    print("FAIL:", f)
if not fails:
    print("ALL CHECKS PASSED")
