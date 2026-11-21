import json, re, sys

BASE = r"D:\Projects\finance-apps-directory"
cand = json.load(open(BASE + r"\.qc-tmp\top-offline-sub-edit-candidate.json", encoding="utf-8"))
pack = json.load(open(BASE + r"\data-site\tops-content\top-subscription-trackers-offline.json", encoding="utf-8"))
tops = json.load(open(BASE + r"\data-site\tops.json", encoding="utf-8"))
top_entry = next(t for t in (tops if isinstance(tops, list) else tops.get("tops", [])) if t["slug"] == "top-subscription-trackers-offline")
digest = json.load(open(BASE + r"\data-site\digest\personal-finance.json", encoding="utf-8"))
cards = {c["slug"]: c for c in digest}

errors, notes = [], []

# 1) immutable fields unchanged
for field in ["slug", "title", "description", "order", "criteriaFeatures", "pricingModel", "sources"]:
    if cand[field] != pack[field]:
        errors.append(f"immutable field changed: {field}")
if [t["slug"] for t in cand["top3"]] != [t["slug"] for t in pack["top3"]]:
    errors.append("top3 slugs changed")
if top_entry["category"] != cand["criteriaCategory"]:
    errors.append("criteriaCategory mismatch vs tops.json category")

# 2) length constraints
if len(cand["title"]) > 70: errors.append("title >70")
dlen = len(cand["description"])
if not (70 <= dlen <= 170): errors.append(f"description length {dlen} outside 70-170")
ilen = len(cand["intro"])
if ilen < 200: errors.append(f"intro too short: {ilen}")
paras = cand["intro"].split("\n\n")
if not (2 <= len(paras) <= 3): errors.append(f"intro paragraphs = {len(paras)}, need 2-3")

# 3) no app names in intro
names = ["Bobby", "Cashew", "PayClear", "Vento", "CashJot", "ManageSubs", "Outflow", "Outlayr", "Finny", "Subsmind"]
for n in names:
    if n.lower() in cand["intro"].lower():
        errors.append(f"app name '{n}' appears in intro")

# 4) structure: apps cover order, top3 = first three, duplicated
order = cand["order"]
if [a["slug"] for a in cand["apps"]] != order:
    errors.append("apps slugs != order")
if [t["slug"] for t in cand["top3"]] != order[:3]:
    errors.append("top3 slugs != order[:3]")
apps_by_slug = {a["slug"]: a for a in cand["apps"]}
for t in cand["top3"]:
    if apps_by_slug.get(t["slug"]) != t:
        errors.append(f"top3 entry for {t['slug']} differs from apps entry")

# 5) per-app block constraints
for a in cand["apps"]:
    s = a["slug"]
    if len(a["whyHere"]) < 50: errors.append(f"{s}: whyHere {len(a['whyHere'])} <50")
    if not (2 <= len(a["strengths"]) <= 3): errors.append(f"{s}: strengths count {len(a['strengths'])}")
    if len(a["lacked"]) < 15: errors.append(f"{s}: lacked {len(a['lacked'])} <15")

# 6) faq count
if not (3 <= len(cand["faq"]) <= 5): errors.append(f"faq count {len(cand['faq'])}")

# 7) banned formulas
banned = ["carries no rank", "editorial pick without a rank"]
blob = json.dumps(cand, ensure_ascii=False).lower()
for b in banned:
    if b.lower() in blob: errors.append(f"banned phrase present: {b}")

# 8) neighbor comparison present in each whyHere (mention of position vs neighbors)
for i, a in enumerate(cand["apps"]):
    wh = a["whyHere"].lower()
    if not any(k in wh for k in ["below", "above", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "closes", "place", "closes the list"]):
        errors.append(f"{a['slug']}: whyHere lacks positional/comparative framing")

# 9) price token grounding: every $ amount in an app block must exist in that slug's digest card fields or the pack;
#    cross-references to a neighbor app's price are allowed if the token is attributed to a named neighbor whose
#    own card carries that price (cards may write "2.99 USD" instead of "$2.99" -> normalize; strip trailing punct)
pack_blob = json.dumps(pack, ensure_ascii=False)
def norm_price_blob(blob):
    return re.sub(r"(\d[\d.,]*)\s*USD", r"$\1", blob)
price_corpus = {slug: norm_price_blob((card.get("priceDetails") or "") + " " + (card.get("descriptionShort") or "")) for slug, card in cards.items()}
pack_prices = norm_price_blob(pack_blob)
app_names = list(cards.keys())
for a in cand["apps"]:
    s = a["slug"]
    own = price_corpus[s] + " " + pack_prices
    blocks = [a["whyHere"], a["lacked"]] + a["strengths"]
    for block in blocks:
        low = block.lower()
        for m in re.finditer(r"\$\d[\d,.]*", block):
            amt_clean = m.group(0).rstrip(",.")
            if amt_clean in own:
                continue
            ctx = low[: m.start()]
            owners = [n for n in app_names if n in ctx[-60:]]
            if owners and amt_clean in " ".join(price_corpus[n] for n in owners):
                continue
            errors.append(f"{s}: price token {amt_clean} not grounded (own card, pack, or attributed neighbor)")

# 10) rating grounding: X.XX-star claims and rating counts
for a in cand["apps"]:
    s = a["slug"]; card = cards[s]
    allowed = " ".join([str(card.get("appStoreRating")), str(card.get("googlePlayRating")), str(card.get("ratingsCount")), pack_blob])
    for tok in set(re.findall(r"\b\d[.,]\d\d?\b(?= (?:stars|★)| across| from)", json.dumps(a, ensure_ascii=False))) | set(re.findall(r"\b\d[\d,]*\b(?= (?:App Store|Google Play) ratings)", json.dumps(a, ensure_ascii=False))):
        tok2 = tok.replace(",", "").rstrip(".")
        if tok2 not in allowed.replace(",", ""):
            errors.append(f"{s}: rating token {tok} not grounded")

# 11) platform grounding: *positive* platform claims must match card platforms.
#      Negative mentions ("no Android", "iPhone only", "no web build") are allowed — they are
#      grounded precisely by the platform's absence in the card.
plat_map = {"ios": ["ios", "iphone"], "android": ["android"], "ipados": ["ipados"], "web": ["web"], "macos": ["mac"]}
neg_pat = re.compile(r"(?:no|not|without|only|neither|nor|unlike|instead of)[^.;:]{0,60}$")
for a in cand["apps"]:
    s = a["slug"]; card = cards[s]
    allowed_plats = set()
    for p in card["platforms"]:
        allowed_plats.update(plat_map.get(p, [p]))
    extra_allowed = {"mac", "ipad"}  # "Mac"/"Apple Watch" appear in outflow descriptionShort
    blocks = [a["whyHere"], a["lacked"]] + a["strengths"]
    for block in blocks:
        low = block.lower()
        for plat in ["ios", "android", "ipados", "web", "macos"]:
            for m in re.finditer(r"\b" + plat + r"\b", low):
                ctx = low[: m.start()]
                if plat in allowed_plats or plat in extra_allowed:
                    continue
                if neg_pat.search(ctx):
                    continue  # negative claim: the platform is absent from the card, claim is grounded
                errors.append(f"{s}: positive platform claim '{plat}' not in card platforms {card['platforms']} (context: ...{ctx[-60:]})")

print("ERRORS:", len(errors))
for e in errors: print(" -", e)
print("intro chars:", ilen, "| paragraphs:", len(paras), "| description chars:", dlen, "| title chars:", len(cand["title"]))
print("faq count:", len(cand["faq"]), "| apps:", len(cand["apps"]))
sys.exit(1 if errors else 0)
