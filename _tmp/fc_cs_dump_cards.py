import json, sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
base = os.path.join("D:", os.sep, "Projects", "finance-apps-directory", "data-site", "digest")
slugs = ["clearscore", "aura", "earnin", "totallymoney", "checkmyfile",
         "identity-guard", "identityforce", "meineschufa"]
cats = {
    "clearscore": "personal-finance", "aura": "personal-finance", "earnin": "payments",
    "totallymoney": "personal-finance", "checkmyfile": "personal-finance",
    "identity-guard": "personal-finance", "identityforce": "personal-finance",
    "meineschufa": "personal-finance",
}
out = []
for slug in slugs:
    p = os.path.join(base, cats[slug] + ".json")
    d = json.load(open(p, encoding="utf-8"))
    lst = d if isinstance(d, list) else d.get("apps", d)
    card = None
    for e in lst:
        if isinstance(e, dict) and e.get("slug") == slug:
            card = e
            break
    out.append({"queriedCategory": cats[slug], "card": card})
with open(os.path.join("D:", os.sep, "Projects", "finance-apps-directory", "_tmp", "fc_cs_cards.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("dumped", len(out))
