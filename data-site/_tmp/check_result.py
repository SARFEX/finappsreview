# -*- coding: utf-8 -*-
"""Validation for the reworked top-best-tax-filing-apps result."""
import json, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
SRC = r"D:\Projects\finance-apps-directory\data-site\_tmp\top-best-tax-filing-apps-result.json"
ORIG = r"D:\Projects\finance-apps-directory\data-site\tops-content\top-best-tax-filing-apps.json"

r = json.load(open(SRC, encoding="utf-8"))
orig = json.load(open(ORIG, encoding="utf-8"))
errs = []

# 1. unchanged fields
for key in ["slug", "title", "description", "order", "criteriaFeatures", "pricingModel", "criteriaCategory", "sources"]:
    if r[key] != orig[key]:
        errs.append("changed field: %s" % key)

# 2. length constraints
if len(r["title"]) > 70: errs.append("title >70: %d" % len(r["title"]))
if not (70 <= len(r["description"]) <= 170): errs.append("description out of 70-170: %d" % len(r["description"]))
if len(r["intro"]) < 200: errs.append("intro <200: %d" % len(r["intro"]))
paras = r["intro"].split("\n\n")
if not (2 <= len(paras) <= 3): errs.append("intro paragraphs != 2-3: %d" % len(paras))

# 3. intro must not name the top's apps
app_names = ["FreeTaxUSA", "TurboTax", "H&R Block", "e-file.com", "OLT.com", "FileYourTaxes", "Liberty Tax", "ZenLedger", "Kryptos"]
for n in app_names:
    if n.lower() in r["intro"].lower(): errs.append("app named in intro: %s" % n)

# 4. order / apps / top3 structure
order = r["order"]
apps_slugs = [a["slug"] for a in r["apps"]]
if apps_slugs != order: errs.append("apps slugs != order")
if [t["slug"] for t in r["top3"]] != order[:3]: errs.append("top3 != first 3 of order")
t3map = {t["slug"]: t for t in r["top3"]}
for a in r["apps"]:
    if a["slug"] in t3map and a != t3map[a["slug"]]: errs.append("top3/apps block mismatch: %s" % a["slug"])

# 5. per-app constraints
for a in r["apps"]:
    if len(a["whyHere"]) < 50: errs.append("whyHere <50: %s (%d)" % (a["slug"], len(a["whyHere"])))
    if len(a["lacked"]) < 15: errs.append("lacked <15: %s" % a["slug"])
    if not (2 <= len(a["strengths"]) <= 3): errs.append("strengths count %s: %d" % (a["slug"], len(a["strengths"])))
    for k in ["slug", "whyHere", "strengths", "lacked"]:
        if k not in a: errs.append("missing key %s in %s" % (k, a["slug"]))

# 6. banned formula
blob = json.dumps(r, ensure_ascii=False)
for banned in ["carries no rank", "editorial pick without a rank"]:
    if banned in blob: errs.append("banned formula: %s" % banned)

# 7. faq: 3-5 questions, all from paa, answers start with direct assertion
paa_qs = ["Are tax filing apps accurate?", "Are free tax apps safe?", "Can freelancers use these apps?",
          "Do I need tax knowledge to use them?", "Can these apps handle investments?", "What if I make a mistake?",
          "Are refunds faster with apps?", "Do these apps replace accountants?"]
if not (3 <= len(r["faq"]) <= 5): errs.append("faq count: %d" % len(r["faq"]))
for f in r["faq"]:
    if f["q"] not in paa_qs: errs.append("faq q not from paa: %s" % f["q"])
    first = f["a"].split(" ")[0].rstrip(",-")
    if first.lower() not in ("yes", "e-filing"): errs.append("faq a not direct: %s" % f["q"])

# 8. why: 1-2 sentences
why_sentences = [s for s in r["why"].replace("! ", ".").split(". ") if s.strip()]
if len(why_sentences) > 2: errs.append("why has >2 sentences: %d" % len(why_sentences))

print("ERRORS:", errs if errs else "NONE")
print("intro chars: %d | paragraphs: %d" % (len(r["intro"]), len(paras)))
print("desc chars: %d | title chars: %d | why sentences: %d" % (len(r["description"]), len(r["title"]), len(why_sentences)))
print("apps: %d | top3: %d | faq: %d" % (len(r["apps"]), len(r["top3"]), len(r["faq"])))
print("order covered:", apps_slugs == order)
