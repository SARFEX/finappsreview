# -*- coding: utf-8 -*-
"""Dry-run of tools/check-uniqueness.mjs logic for the updated package:
12-gram collisions of my page texts vs all other pages (tops.json + compare-pairs.json),
and intro-starter (first 6 words) vs other tops. Mirrors the checker's tokenization."""
import json, re, sys

ROOT = r"D:\Projects\finance-apps-directory"
PKG = ROOT + r"\data-site\tops-content\top-subscription-trackers-offline.json"

me = json.load(open(PKG, encoding="utf-8"))
tops = json.load(open(ROOT + r"\data-site\tops.json", encoding="utf-8"))
tops = tops if isinstance(tops, list) else tops.get("tops", tops)
pairs = json.load(open(ROOT + r"\data-site\compare-pairs.json", encoding="utf-8"))
pairs = pairs if isinstance(pairs, list) else pairs.get("pairs", pairs)

words = lambda s: re.findall(r"[a-z0-9']+", str(s or "").lower())
grams = lambda s: [" ".join(w[i:i+12]) for w in [words(s)] for i in range(len(w) - 11)]
starter = lambda s, n: " ".join(words(s)[:n])

my_texts = {
    "intro": me["intro"], "why": me["why"],
    "faq": " ".join(f["a"] for f in me["faq"]),
    "top3": " ".join(t["whyHere"] + " " + " ".join(t["strengths"]) + " " + t["lacked"] for t in me["top3"]),
    "description": me["description"],
}
other_pages = {}
for t in tops:
    if t["slug"] != me["slug"]:
        other_pages["top:" + t["slug"]] = " ".join(
            [t.get("intro", ""), t.get("why", "")] + [f.get("a", "") for f in t.get("faq", [])])
for p in pairs:
    key = "compare:" + "-vs-".join(sorted([p["aSlug"], p["bSlug"]]))
    other_pages[key] = " ".join([p.get("why", ""), p.get("verdict", "")] +
                                list(p.get("keyDifferences", [])) + [p.get("pickAIf", ""), p.get("pickBIf", "")])

grams_cache = {k: set(grams(v)) for k, v in other_pages.items()}
fail = False
for name, text in my_texts.items():
    for g in grams(text):
        where = [k for k, gs in grams_cache.items() if g in gs]
        if where:
            fail = True
            print(f"COLLISION [{name}] «{g}» -> {where[:4]}")
if not fail:
    print("12-gram collisions: NONE (my texts vs %d other pages)" % len(other_pages))

my_starter = starter(me["intro"], 6)
same = [t["slug"] for t in tops if t["slug"] != me["slug"] and starter(t.get("intro", ""), 6) == my_starter]
print("intro starter: «%s» | other tops sharing it: %s" % (my_starter, same or "none"))
if same:
    fail = True

# structural re-checks on the written file
d = json.load(open(PKG, encoding="utf-8"))
print("desc chars:", len(d["description"]), "(70-170)", "intro words:", len(d["intro"].split()), "(>=200)",
      "faq count:", len(d["faq"]), "(3-5)")
ok_words = all(40 <= len(f["a"].split()) <= 80 for f in d["faq"])
print("faq answers 40-80 words:", ok_words)
print("VERDICT:", "FAIL" if fail or not ok_words else "PASS")
sys.exit(1 if fail or not ok_words else 0)
