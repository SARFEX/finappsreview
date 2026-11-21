# -*- coding: utf-8 -*-
"""Rewrite tops-content/top-subscription-trackers-offline.json (texts only).
Forbidden to change: slug, order, top3[].slug, criteriaFeatures, pricingModel.
Also kept as-is: title, sources."""
import json

PATH = r"D:\Projects\finance-apps-directory\data-site\tops-content\top-subscription-trackers-offline.json"

with open(PATH, encoding="utf-8") as f:
    old = json.load(f)

description = (
    "Bobby, Cashew and PayClear lead ten freemium subscription trackers that work "
    "offline: manual entry, on-device data, no bank logins."
)

intro = (
    "Bobby, Cashew and PayClear are the best subscription trackers with offline mode: "
    "all three log renewals by hand, keep data on the device without any bank login, and "
    "sell their paid tiers as one-time unlocks — $0.99–$2.99, $19.99 lifetime and $7.99 "
    "— rather than monthly fees. Each earns the place differently. Bobby is the validated "
    "specialist: CNBC Select named it 'Best free service', the lemsubs Reddit roundup puts "
    "it #1 among iPhone trackers with a 35/40 rubric score, and since 2016 it has collected "
    "4.75 stars across 8,029 App Store ratings. Cashew is the auditable all-rounder: "
    "GPL-3.0 source code, Android, iOS and web builds, and the group's largest user base — "
    "roughly 28,000 Google Play ratings averaging 4.89 stars, a scale band no other pick "
    "here reaches. PayClear is the cross-platform privacy option, covering Android, iOS and "
    "iPadOS with reminders stated to work offline and a five-service free tier. Seven more "
    "freemium apps cleared the same formal filter — Vento, CashJot, ManageSubs, Outflow, "
    "Outlayr, Finny and Subsmind — because each is a personal-finance app carrying both "
    "subscription tracking and an offline mode in the catalog. Ranking inside the ten "
    "weighs platform coverage, free-tier limits, reminder quality and proven adoption, "
    "placing apps that need no account at all above ones that merely tolerate offline use. "
    "Prices and availability were re-verified against official App Store and Google Play "
    "listings plus the CNBC Select, lemsubs and subtracker.io roundups in November 2026. "
    "Bank-linked auto-detectors such as Rocket Money and browser-based TrackMySubs were "
    "assessed and set aside for failing that offline test, which is what separates this "
    "list from a general best-subscription-tracker roundup."
)

why = (
    "This page answers a narrow practical question: which subscription trackers keep "
    "working when the network does not. The catalog's own criteria were kept unchanged — a "
    "freemium personal-finance app must carry both subscriptionTracking and offlineMode — "
    "and the filter was run over the entire catalog, returning exactly the ten apps ranked "
    "below. Ordering inside the set is editorial: apps that need no account and no sync at "
    "all rank above those that merely tolerate offline use, with platform coverage, "
    "free-tier limits, reminder quality and measurable adoption as tie-breakers. "
    "Auto-detecting services were assessed and rejected on the same criterion: Rocket "
    "Money (more than 10 million users) reads recurring charges out of bank feeds, and "
    "TrackMySubs runs in the browser only, while self-hosted Wallos is free rather than "
    "freemium and the one-time-priced Rebills ($1.99) sells no free tier. onbalance was "
    "checked separately and excluded because the catalog lists no subscription-tracking "
    "feature for it."
)

top3 = [
    {
        "slug": "bobby",
        "whyHere": (
            "The proven specialist of the group and the only pick here with major-outlet "
            "validation: CNBC Select named Bobby 'Best free service', and the lemsubs "
            "roundup ranks it #1 among iPhone subscription trackers with a 35/40 rubric "
            "score after finding it in roughly 70% of sampled r/iphone threads. Every "
            "subscription is typed in by hand and stays on the device or in the user's "
            "iCloud — no registration, no bank connection — and day-to-day tracking needs "
            "no network. It is also the longest-serving app here: on the App Store since "
            "2016 from the Dutch studio Yummygum, now at 4.75 stars from 8,029 ratings, "
            "with Pro sold as one-time in-app purchases of $0.99–$2.99 (the All-in-one "
            "Pack v2 costs $2.99) instead of a subscription."
        ),
        "strengths": [
            "Fully offline workflow: manual entry, storage on the device or in personal iCloud, no bank links and no account",
            "One-time pricing: Pro unlocks cost $0.99–$2.99 once (All-in-one Pack v2 at $2.99) with no recurring fee; the free core covers a limited number of subscriptions",
            "Multi-currency entries with monthly/yearly spend totals and renewal reminders; 4.75★ from 8,029 App Store ratings for an app listed since 2016",
        ],
        "lacked": (
            "iOS only — no Android or web build — and the free tier caps how many "
            "subscriptions you can track before a Pro unlock."
        ),
    },
    {
        "slug": "cashew",
        "whyHere": (
            "The open-source all-rounder: a GPL-3.0 Flutter app that runs on Android, iOS "
            "and the web, stores data locally with sync through a Google account kept "
            "optional — the public source code makes the local-storage claim auditable. It "
            "has the largest user base in this ranking (the catalog puts it in the "
            "100k–1M install band): 4.89 stars across roughly 28,000 Google Play ratings "
            "plus 4.9 on the US App Store. Subscriptions sit alongside budget cycles, "
            "savings goals and debt payoff in multiple currencies, and Cashew Pro costs "
            "$1.49 monthly, $11.99 yearly or a one-time $19.99."
        ),
        "strengths": [
            "Auditable offline-first storage: data lives on the device with sync optional, and the GPL-3.0 codebase can be inspected rather than trusted",
            "Widest reach in the top: Android, iOS and web builds, ~28,000 Google Play ratings at 4.89★ plus 4.9★ on the US App Store",
            "Freemium both ways: $1.49/month or $11.99/year to subscribe, or a $19.99 lifetime unlock; budgets, goals, debt payoff and subscriptions in multiple currencies",
        ],
        "lacked": (
            "Bill reminders are not flagged in its catalog card — subscriptions are "
            "tracked, but a dedicated renewal-alert feature is not listed — and sync runs "
            "through a Google (Firebase) account."
        ),
    },
    {
        "slug": "payclear",
        "whyHere": (
            "The privacy-first pick that works on both major platforms: subscriptions, "
            "trials and recurring bills are entered manually with no account, no bank "
            "connection and no sign-up, data is kept in local storage, and reminders are "
            "stated to work offline. The free tier covers five services and everything "
            "unlocks for a one-time $7.99 — less than a single year of any "
            "subscription-priced rival here. It runs on Android, iOS and iPadOS, where "
            "several offline picks in this top have no Android build at all, and CSV "
            "export keeps the data portable."
        ),
        "strengths": [
            "Offline reminders and purely local data — no account, no sign-up, no bank link at any tier",
            "Free up to 5 services, then a $7.99 one-time Lifetime Unlock; multi-currency entries, spending limits and CSV export against lock-in",
            "Android, iOS and iPadOS coverage while Bobby, CashJot, Outflow and Subsmind here have no Android build",
        ],
        "lacked": (
            "Launched in 2026 with no published ratings or install-base figures in the "
            "catalog, so its track record is the shortest in the Top 3."
        ),
    },
]

faq = [
    {
        "q": "Which of these subscription trackers work fully offline?",
        "a": (
            "All ten, because offline mode is an entry criterion for this ranking. Bobby, "
            "PayClear, CashJot, Outflow, Outlayr and Subsmind work with no account and no "
            "bank login, keeping data on the device — Outlayr's sign-in adds sync but "
            "stays optional. ManageSubs stores entries locally with backup through your "
            "own iCloud or Google account, Vento keeps everything in an on-device SQLite "
            "database, and Cashew stores data locally with cloud sync optional. PayClear's "
            "renewal reminders are stated to work without any network."
        ),
    },
    {
        "q": "Why is Rocket Money not in the ranking?",
        "a": (
            "Because it cannot work offline: Rocket Money detects subscriptions through "
            "bank connections, which fails this ranking's core criterion. The same applies "
            "to web-only services like TrackMySubs. This is a filter decision, not a "
            "quality verdict — Rocket Money remains the best-known automatic option with "
            "more than 10 million users, CNBC Select's 'Best for saving money' pick and "
            "lemsubs' #2 Reddit-vetted tracker at a 28/40 rubric score."
        ),
    },
    {
        "q": "What do the free tiers actually include?",
        "a": (
            "A five-subscription cap is the most common setup: PayClear and ManageSubs "
            "each track five services for free, and Outflow allows the same five before "
            "its $4.99 one-time Pro. Bobby's free version covers a limited number of "
            "subscriptions, with Pro unlocks starting at $0.99. Cashew keeps core tracking "
            "free and sells Pro at $1.49/month, $11.99/year or $19.99 lifetime. Outside "
            "this ranking, TrackMySubs caps its free plan at ten subscriptions."
        ),
    },
    {
        "q": "Can I avoid paying a recurring fee for the tracker itself?",
        "a": (
            "Yes — most of this top prefers one-time unlocks: Bobby Pro for $0.99–$2.99, "
            "PayClear's Lifetime Unlock for $7.99, Outflow Pro for $4.99, ManageSubs "
            "lifetime at $19.99, CashJot Plus at $29.99, Cashew Pro lifetime at $19.99 and "
            "Vento at $79.99. Subsmind charges $3.99/month or $24.99/year, Outlayr mixes "
            "$7.99/month, $49.99/year and a $129.99 lifetime tier, and Finny Pro is $3.49 "
            "or $24.99 as in-app purchases."
        ),
    },
    {
        "q": "Why is onbalance not included?",
        "a": (
            "Because the catalog lists no subscription-tracking feature for it. In most "
            "other respects onbalance would fit this page — it is free, offline-first, "
            "manual-entry, multi-currency and end-to-end encrypted — but it is built for "
            "solopreneur cash-flow planning rather than for logging renewals and warning "
            "you before charges. It was checked against this top's criteria and excluded "
            "deliberately, not overlooked."
        ),
    },
]

new = dict(old)  # shallow copy keeps slug, title, order, criteriaFeatures, pricingModel, sources
new["description"] = description
new["intro"] = intro
new["why"] = why
new["top3"] = top3
new["faq"] = faq

# hard assertions: forbidden fields untouched
assert new["slug"] == old["slug"]
assert new["order"] == old["order"]
assert new["criteriaFeatures"] == old["criteriaFeatures"]
assert new["pricingModel"] == old["pricingModel"]
assert new["title"] == old["title"]
assert new["sources"] == old["sources"]
assert [t["slug"] for t in new["top3"]] == [t["slug"] for t in old["top3"]]
assert len(new["faq"]) == 5

with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(new, f, ensure_ascii=False, indent=2)
    f.write("\n")

# report metrics
print("description chars:", len(description))
print("intro words:", len(intro.split()), "| intro chars:", len(intro))
print("why words:", len(why.split()))
for i, item in enumerate(faq, 1):
    print(f"faq{i} answer words:", len(item["a"].split()))
print("OK written")
