#!/usr/bin/env python3
"""Finalize data-site/tops-content/top-hardware-wallets-staking.json:
apply fact-checker corrections (Wallet 4.0 dating), polish, add apps fact-blocks,
sync tops.json applied copy, digest card and master DB card.
All JSON writes use indent=1 + ensure_ascii=False (byte-compatible with the
generators: apply-tops-content.mjs, make-tops-digest.mjs, apps.json current state)."""
import json
import sys

ROOT = r"D:\Projects\finance-apps-directory"

PKG = ROOT + r"\data-site\tops-content\top-hardware-wallets-staking.json"
TOPS = ROOT + r"\data-site\tops.json"
DIGEST = ROOT + r"\data-site\digest\crypto.json"
DB = ROOT + r"\database\apps.json"


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data, indent=1):
    with open(path, "w", encoding="utf-8", newline="") as f:
        json.dump(data, f, ensure_ascii=False, indent=indent)


def sub1(text, old, new, where):
    n = text.count(old)
    assert n == 1, f"{where}: expected 1 occurrence of {old!r}, found {n}"
    return text.replace(old, new)


# ---------------------------------------------------------------- corrections
WHYHERE_OLD = (
    "Development is public: the LedgerHQ/ledger-live monorepo carries an MIT license, "
    "Wallet 4.0 arrived in March 2026, and further releases followed into early November 2026."
)
WHYHERE_NEW = (
    "Development is public: the LedgerHQ/ledger-live monorepo carries an MIT license, "
    "Wallet 4.0 was unveiled in late March 2026 and shipped as version 4.0.0 on April 8, 2026, "
    "and further releases followed into November 2026."
)

STRENGTH_OLD = (
    "Open source under MIT (LedgerHQ/ledger-live): Wallet 4.0 shipped in March 2026 "
    "and releases continued into early November 2026"
)
STRENGTH_NEW = (
    "Open source under MIT (LedgerHQ/ledger-live): Wallet 4.0 (4.0.0) shipped on April 8, 2026 "
    "(unveiled late March 2026) and releases continued into November 2026 (4.26.0\u20134.28.0, Nov 2\u201312)"
)

LACKED_OLD = (
    "The catalog also records app version 4.25.0, behind the newest 4.26.x\u20134.27.x builds "
    "from early November 2026."
)
LACKED_NEW = (
    "The catalog also records app version 4.25.0, behind the newest 4.26.x\u20134.28.x builds "
    "from November 2026."
)

DESC_OLD = "Wallet 4.0 shipped in March 2026."
DESC_NEW = "Wallet 4.0 (4.0.0) shipped on April 8, 2026 (unveiled in late March 2026)."

DBLONG_OLD = "(Wallet 4.0, with a refreshed interface, shipped in March 2026)"
DBLONG_NEW = (
    "(Wallet 4.0, with a refreshed interface, shipped as version 4.0.0 on April 8, 2026, "
    "after a late-March 2026 unveiling)"
)

# ------------------------------------------------------------------- polishing
INTRO_OLD = "is the only pick with desktop software"
INTRO_NEW = "is the only top-three pick with desktop software"

WHYPARA_OLD = "clear the catalog's strictest combination for the niche"
WHYPARA_NEW = "clear the catalog's combination for the niche"

WHY_ADD_AFTER = (
    "not the $129.80 previously recorded in the catalog, and the database card has been fixed."
)
WHY_ADDITION = (
    " A second pass on 13 November 2026 produced one more correction, on dating: per Ledger's "
    "release history, Wallet 4.0 was unveiled in late March 2026 and shipped as version 4.0.0 "
    "on April 8, 2026 \u2014 not in March 2026 as this page first wrote."
)

COOL_OLD = "CoolWallet is the form-factor outlier of the three: the hardware is a credit-card-sized card"
COOL_NEW = "CoolWallet differs from the other two in form factor: the hardware is a credit-card-sized card"

# ------------------------------------------------------- tail fact-block facts
ONEKEY = {
    "slug": "onekey",
    "whyHere": (
        "OneKey qualifies on the same catalog criteria as the top three \u2014 the staking/DeFi "
        "and offline-mode tags, one-time device pricing, the crypto category and active status "
        "\u2014 and covers the most platforms in this top: the catalog lists Windows, macOS, "
        "Linux, Android, iOS and a web version. The catalog records the code as open source and "
        "lists certifications: ISO/IEC 27001, EN 18031 (EU NB certification), an EAL6+ secure "
        "element and a SlowMist audit. Devices are one-time purchases \u2014 Classic 1S about "
        "$59\u201379, Classic 1S Pure about $79, Pro about $279, Pro 2 priced in the official "
        "store \u2014 and the apps are free."
    ),
    "strengths": [
        "Open-source hardware wallets (Pro 2, Pro, Classic 1S, Classic 1S Pure) with a "
        "multi-chain app, browser extension and web version",
        "Catalog certifications: ISO/IEC 27001, EN 18031 (EU NB certification), EAL6+ secure "
        "element, SlowMist audit",
        "Supports thousands of cryptocurrencies across Bitcoin, Ethereum, Solana and other "
        "networks",
        "Free apps on desktop, mobile and web \u2014 the only entry besides Ledger Wallet with "
        "desktop builds",
    ],
    "lacked": (
        "Device prices are partly approximate in the catalog (Classic 1S \u201cabout $59\u201379\u201d; "
        "Pro 2 priced only in the official store), and facts for this entry follow catalog data "
        "without a vendor-site check in this run."
    ),
}

DCENT = {
    "slug": "d-cent-wallet",
    "whyHere": (
        "DCENT Wallet qualifies on the same catalog criteria \u2014 the staking/DeFi and "
        "offline-mode tags, one-time pricing, the crypto category and active status. The catalog "
        "describes a family of non-custodial wallets from Korea's IoTrust: the Biometric Wallet "
        "with a fingerprint sensor, the card-style DCENT S, the flagship DCENT X and a mobile "
        "software wallet, covering more than 100 blockchain networks and over 10,000 tokens. "
        "Devices are one-time purchases \u2014 DCENT S $29, Biometric Wallet $109 (regular price "
        "$159), DCENT X $230 \u2014 and the Android/iOS app is free."
    ),
    "strengths": [
        "Biometric transaction approval through the fingerprint sensor on the Biometric Wallet "
        "($109, regular price $159)",
        "More than 100 blockchain networks and over 10,000 tokens, per the catalog",
        "Entry at $29 for the card-style DCENT S; the Android/iOS app is free",
        "Deep integration with the XRP ecosystem, per the catalog description",
    ],
    "lacked": (
        "Android and iOS are the only platforms, the code is closed source, and the catalog "
        "records no app version. Facts for this entry follow catalog data and were not checked "
        "against the vendor's site in this run."
    ),
}

SECUX = {
    "slug": "secux-wallet",
    "whyHere": (
        "SecuX Wallet qualifies on the same catalog criteria \u2014 the staking/DeFi and "
        "offline-mode tags, one-time pricing, the crypto category and active status. The catalog "
        "describes a line from Taiwan's SecuX Technology \u2014 V20, W20, W10 and the NFT wallet "
        "Nifty \u2014 with a mobile app and a large secure screen, supporting more than 10,000 "
        "coins and tokens. Devices are one-time purchases \u2014 W10 $69, V20 $99, W20 $99, "
        "Nifty $199 \u2014 and the Android/iOS app is free."
    ),
    "strengths": [
        "Four devices with published prices: W10 $69, V20 $99, W20 $99, Nifty $199; the app is free",
        "Supports more than 10,000 coins and tokens, per the catalog",
        "A large secure screen and vault-class build quality, per the catalog description",
    ],
    "lacked": (
        "Android and iOS are the only platforms, the code is closed source, and the catalog dates "
        "the latest release to 2025 \u2014 the only entry here without a 2026 release. Facts follow "
        "catalog data and were not checked against the vendor's site in this run."
    ),
}


def main():
    changed = []

    # 1) master DB card -------------------------------------------------------
    db = load(DB)
    card = next(a for a in db if a["slug"] == "ledger-live-2")
    card["descriptionShort"] = sub1(card["descriptionShort"], DESC_OLD, DESC_NEW, "db.descriptionShort")
    card["descriptionLong"] = sub1(card["descriptionLong"], DBLONG_OLD, DBLONG_NEW, "db.descriptionLong")
    save(DB, db, indent=1)
    changed.append("database/apps.json: ledger-live-2 descriptionShort+descriptionLong")

    # 2) digest card ----------------------------------------------------------
    dg = load(DIGEST)
    dcard = next(c for c in dg if c["slug"] == "ledger-live-2")
    dcard["descriptionShort"] = sub1(dcard["descriptionShort"], DESC_OLD, DESC_NEW, "digest.descriptionShort")
    save(DIGEST, dg, indent=1)
    changed.append("data-site/digest/crypto.json: ledger-live-2 descriptionShort")

    # 3) package --------------------------------------------------------------
    pkg = load(PKG)
    led = next(t for t in pkg["top3"] if t["slug"] == "ledger-live-2")
    led["whyHere"] = sub1(led["whyHere"], WHYHERE_OLD, WHYHERE_NEW, "pkg.whyHere")
    led["strengths"][2] = sub1(led["strengths"][2], STRENGTH_OLD, STRENGTH_NEW, "pkg.strengths[2]")
    led["lacked"] = sub1(led["lacked"], LACKED_OLD, LACKED_NEW, "pkg.lacked")

    cool = next(t for t in pkg["top3"] if t["slug"] == "coolwallet")
    cool["whyHere"] = sub1(cool["whyHere"], COOL_OLD, COOL_NEW, "pkg.coolwallet.whyHere")

    pkg["intro"] = sub1(pkg["intro"], INTRO_OLD, INTRO_NEW, "pkg.intro")

    why = sub1(pkg["why"], WHYPARA_OLD, WHYPARA_NEW, "pkg.why")
    why = sub1(why, WHY_ADD_AFTER, WHY_ADD_AFTER + WHY_ADDITION, "pkg.why addition")
    pkg["why"] = why

    # apps fact-blocks: top3 duplicated verbatim (top-best-budgeting-apps.json
    # convention) + tail three from catalog data; required by
    # tools/apply-tops-content.mjs lines 96-110.
    top3_by_slug = {t["slug"]: t for t in pkg["top3"]}
    apps = [top3_by_slug[s] for s in pkg["order"][:3]]
    apps += [ONEKEY, DCENT, SECUX]
    pkg["apps"] = apps

    pkg["criteriaCategory"] = "crypto"
    pkg["lastUpdated"] = "2026-11-13"
    pkg["sources"] = [
        "https://shop.ledger.com/pages/ledger-wallet",
        "https://github.com/LedgerHQ/ledger-live",
        "https://github.com/LedgerHQ/ledger-live/releases",
        "https://support.ledger.com/article/What-s-new-in-Ledger-Live",
        "https://tangem.com/en/pricing/",
        "https://tangem.com",
        "https://www.coolwallet.io",
        "https://blog.coolwallet.io",
    ]
    save(PKG, pkg, indent=1)
    changed.append("data-site/tops-content/top-hardware-wallets-staking.json: package finalized")

    # 4) tops.json applied copy: same three texts + intro/why polish ----------
    tops = load(TOPS)
    top = next(t for t in tops if t["slug"] == "top-hardware-wallets-staking")
    tled = next(t3 for t3 in top["top3"] if t3["slug"] == "ledger-live-2")
    tled["whyHere"] = sub1(tled["whyHere"], WHYHERE_OLD, WHYHERE_NEW, "tops.whyHere")
    tled["strengths"][2] = sub1(tled["strengths"][2], STRENGTH_OLD, STRENGTH_NEW, "tops.strengths[2]")
    tled["lacked"] = sub1(tled["lacked"], LACKED_OLD, LACKED_NEW, "tops.lacked")
    top["intro"] = sub1(top["intro"], INTRO_OLD, INTRO_NEW, "tops.intro")
    twhy = sub1(top["why"], WHYPARA_OLD, WHYPARA_NEW, "tops.why")
    twhy = sub1(twhy, WHY_ADD_AFTER, WHY_ADD_AFTER + WHY_ADDITION, "tops.why addition")
    top["why"] = twhy
    save(TOPS, tops, indent=1)
    changed.append("data-site/tops.json: top3[ledger-live-2] + intro + why synced")

    for c in changed:
        print("OK:", c)


if __name__ == "__main__":
    sys.exit(main())
