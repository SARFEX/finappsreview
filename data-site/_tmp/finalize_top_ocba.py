# -*- coding: utf-8 -*-
"""Finalize data-site/tops-content/top-open-core-business-accounting.json:
apply fact-checker corrections + polish. Also apply the two onbalance
corrections that live in data-site/compare-texts/top-open-core-business-accounting.json.
"""
import json
import io

PKG = r"D:\Projects\finance-apps-directory\data-site\tops-content\top-open-core-business-accounting.json"
CMP = r"D:\Projects\finance-apps-directory\data-site\compare-texts\top-open-core-business-accounting.json"

with io.open(PKG, encoding="utf-8") as f:
    pkg = json.load(f)
with io.open(CMP, encoding="utf-8") as f:
    cmp_data = json.load(f)

def expect(actual, must_contain, label):
    assert must_contain in actual, "MISSING in %s: %r" % (label, must_contain)

def sub(s, old, new, label):
    assert old in s, "MISSING in %s: %r" % (label, old)
    return s.replace(old, new, 1)

# ---------------- intro ----------------
old_intro = pkg["intro"]
expect(old_intro, "under GPL-3.0, a two-user BSL licence and AGPL-3.0 respectively", "intro(1)")
expect(old_intro, "TurboCASH, a GPL-2.0 Windows desktop package, remains the only fully offline route in the group.", "intro(2)")
intro = sub(
    old_intro,
    "under GPL-3.0, a two-user BSL licence and AGPL-3.0 respectively",
    "under GPL-3.0, a BSL licence with a two-user Standard edition and AGPL-3.0 respectively",
    "intro fix 1 (caps belong to the Standard edition, not the BSL licence)",
)
intro = sub(
    intro,
    "TurboCASH, a GPL-2.0 Windows desktop package, remains the only fully offline route in the group.",
    "TurboCASH, a GPL Windows desktop package, is the only free version here that runs fully offline on the desktop — its vendor sells paid cloud delivery of the same program on top.",
    "intro fix 2 (correction 3: paid cloud delivery exists; GPL version unverified, card says 'GNU GPL')",
)
pkg["intro"] = intro

# ---------------- why ----------------
old_why = pkg["why"]
expect(old_why, "every entry here lets a small business run real double-entry books", "why(1)")
pkg["why"] = sub(
    old_why,
    "every entry here lets a small business run real double-entry books on its own infrastructure for free",
    "the ten ledger entries in this list run real double-entry books on a business's own infrastructure for free",
    "why fix (HR tail keeps no double-entry books — intro and cards)",
)

# ---------------- top3 ----------------
top3 = {t["slug"]: t for t in pkg["top3"]}

# akaunting: fresh verified release + Standard-edition cap attribution
ak = top3["akaunting"]
expect(ak["whyHere"], "3.3.0 shipped in October 2026", "akaunting.whyHere")
ak["whyHere"] = sub(
    ak["whyHere"],
    "3.3.0 shipped in October 2026 and the repository has passed 10k GitHub stars",
    "3.3.1 shipped on 11 November 2026 and the repository has passed 10k GitHub stars",
    "akaunting.whyHere (GitHub API run 2026-11-13: 3.3.1 published 2026-11-11, stars 10302)",
)
expect(ak["lacked"], "its BSL licence stops at two users", "akaunting.lacked")
ak["lacked"] = sub(
    ak["lacked"],
    "The free edition is not unlimited — its BSL licence stops at two users, one company and 1,000 invoices",
    "The free Standard edition is not unlimited — it stops at two users (one user plus an accountant), one company and 1,000 invoices",
    "akaunting.lacked (caps are Standard-plan limits per akaunting.com/plans)",
)

# bigcapital: pushes ~3 weeks after release, not 'days'; lacked grounded in card
bc = top3["bigcapital"]
expect(bc["whyHere"], "with repository pushes days later", "bigcapital.whyHere")
bc["whyHere"] = sub(
    bc["whyHere"],
    "v0.25.45 was released on 23 October 2026 with repository pushes days later",
    "v0.25.45 was released on 23 October 2026 and the repository kept receiving pushes through 12 November 2026",
    "bigcapital.whyHere (GitHub API run 2026-11-13: pushed_at 2026-11-12)",
)
expect(bc["strengths"][2], "repository pushes landed within days of the v0.25.45 release", "bigcapital.strengths[2]")
bc["strengths"][2] = sub(
    bc["strengths"][2],
    "High development velocity: repository pushes landed within days of the v0.25.45 release, so plan updates actively.",
    "Development stays active: repository pushes continue through 12 November 2026, three weeks after the v0.25.45 release, so track updates as they land.",
    "bigcapital.strengths[2]",
)
expect(bc["lacked"], "the early-adopter plan has been retired", "bigcapital.lacked")
bc["lacked"] = sub(
    bc["lacked"],
    "the early-adopter plan has been retired, and little public information exists about deployment scale — updates and backups stay with you.",
    "the early-adopter plan is discontinued per the official blog, and updates and backups stay with you.",
    "bigcapital.lacked (card priceDetails: Early Adopter Plan discontinued per official blog; /pricing 404)",
)

# erpnext verified by own API run (v16.54.0 2026-11-06) — text unchanged.

# ---------------- apps ----------------
apps = {a["slug"]: a for a in pkg["apps"]}

# turbocash — corrections 2 and 3 + note 6
tc = apps["turbocash"]
expect(tc["whyHere"], "the list's only fully offline route", "turbocash.whyHere")
tc["whyHere"] = (
    "TurboCASH holds fourth place as the list's only program that runs free on a single machine: "
    "books live on the Windows desktop with no server involved. The GPL core carries the whole cycle — "
    "ledger, invoicing, multi-currency accounts and financial statements — while paid plans sell support, "
    "multi-user licensing and cloud delivery of the same program rather than extra features."
)
expect(tc["strengths"][1], "The paid tier is support, not features: a supported premium variant runs about $200/year", "turbocash.strengths[1]")
tc["strengths"][1] = (
    "Paid plans sell support and delivery, not features: the supported multi-user version runs about "
    "$200/year, with a single-user 'Business Class' plan at $60/year"
)
expect(tc["strengths"][2], "with the interface translated into 17 languages", "turbocash.strengths[2]")
tc["strengths"][2] = sub(
    tc["strengths"][2],
    "with the interface translated into 17 languages",
    "with the interface translated into 25 languages",
    "turbocash.strengths[2] (correction 2: official site states 25 languages)",
)
tc["lacked"] = (
    "Windows software with no macOS, Linux or mobile build and no browser/SaaS edition — but the vendor "
    "sells paid cloud delivery of the same Windows program: from $49/month for remote-desktop hosting or "
    "$98–147/month on Azure VMs ($500–1,500/year), marketed as running 'on your Desktop and on Amazon Web "
    "Services, Microsoft Azure or any Windows Cloud Delivery'."
)

# metasfresh — drop unmeasured superlative; fees are per-user per card+checker note 12
mf = apps["metasfresh"]
expect(mf["whyHere"], "the deepest manufacturing toolkit of the group", "metasfresh.whyHere")
mf["whyHere"] = (
    "metasfresh orients its open core at food production and wholesale — batch tracking, FEFO handling and "
    "recipe management in the GPLv2 code — while the community edition still produces financial statements, "
    "tax estimates and bank reconciliation. The commercial layer is service rather than software: per-user "
    "fees from €79/month on annual billing (€99 monthly) and managed cloud hosting from €249 per month."
)
expect(mf["strengths"][2], "(cloud from €249/month)", "metasfresh.strengths[2]")
mf["strengths"][2] = sub(
    mf["strengths"][2],
    "(cloud from €249/month)",
    "(cloud hosting from €249–299/month)",
    "metasfresh.strengths[2]",
)

# axelor — drop note-8 editorial claims, ground lacked in card ('upon request')
ax = apps["axelor"]
expect(ax["strengths"][2], "with a defined upgrade path to the enterprise edition", "axelor.strengths[2]")
ax["strengths"][2] = sub(
    ax["strengths"][2],
    "Actively released (latest catalog entry 2026) with a defined upgrade path to the enterprise edition",
    "Actively released — the catalog dates the latest release to 2026",
    "axelor.strengths[2]",
)
expect(ax["lacked"], "community documentation trails the commercial edition", "axelor.lacked")
ax["lacked"] = sub(
    ax["lacked"],
    "and community documentation trails the commercial edition.",
    "and the vendor quotes exact enterprise prices only on request.",
    "axelor.lacked",
)

# compiere — 'half this list' miscounts (2 direct + Etendo indirect of 14); ground lacked in card
cp = apps["compiere"]
expect(cp["whyHere"], "ancestor of half this list", "compiere.whyHere")
cp["whyHere"] = (
    "Compiere is one of the first open-source ERP/CRM systems — released in 1999 and the progenitor of a "
    "fork family: ADempiere, iDempiere, Openbravo and metasfresh. Its free Community Edition still runs "
    "full double-entry books with payroll and multi-currency support. Under Aptean, the paid Standard and "
    "Enterprise editions are quote-only, so the free edition is the realistic entry."
)
expect(cp["lacked"], "development pace now lags its own forks", "compiere.lacked")
cp["lacked"] = (
    "Paid editions are quote-only with no published prices, and the interface still shows the age of a "
    "codebase first released in 1999."
)

# openbravo — replace 'battle-tested' puffery with card facts
ob = apps["openbravo"]
expect(ob["strengths"][1], "battle-tested across omnichannel deployments", "openbravo.strengths[1]")
ob["strengths"][1] = (
    "Retail focus: web and mobile point-of-sale, promotions and inventory management in the same platform"
)
expect(ob["strengths"][2], "takes integrations cleanly", "openbravo.strengths[2]")
ob["strengths"][2] = (
    "An open, modular web platform developed commercially within Orisha Commerce"
)

# flectra — drop unmeasured comparative
fl = apps["flectra"]
expect(fl["whyHere"], "undercutting most enterprise rivals", "flectra.whyHere")
fl["whyHere"] = sub(
    fl["whyHere"],
    "Paid cloud plans start around $4–5 per user monthly, undercutting most enterprise rivals — though development has slowed amid the lawsuit with Odoo.",
    "Paid cloud plans start around $4–5 per user monthly — though development has slowed amid the lawsuit with Odoo.",
    "flectra.whyHere",
)

# orangehrm — first entry on the list with native mobile apps (cards: slugs 1-10 are web/desktop only);
# expense-report location unstated in card, so tie features to the platform, not to an edition (note 9)
oh = apps["orangehrm"]
expect(oh["whyHere"], "native Android and iOS apps — something none of the ERP leaders above ship", "orangehrm.whyHere")
oh["whyHere"] = (
    "OrangeHRM opens the HR tail of this list in 11th place: a free open-source Community edition covering "
    "time and timesheets, plus native Android and iOS apps — the first entry on this list to ship native "
    "mobile apps. Payroll and expense reports touch the accounting stack, but the system keeps no "
    "double-entry books, which is why it sits below every ledger above."
)
expect(oh["strengths"][2], "Payroll and expense-report modules available in the paid editions", "orangehrm.strengths[2]")
oh["strengths"][2] = (
    "Payroll modules ship in the paid editions, with expense reports and time tracking among the platform's features"
)

# timetrex — correction 1: ranking position
tt = apps["timetrex"]
expect(tt["whyHere"], "It ranks last of the HR group", "timetrex.whyHere")
tt["whyHere"] = (
    "TimeTrex takes 12th of 14 — second of the list's four HR entries (OrangeHRM, TimeTrex, IceHrm, "
    "Horilla), ahead of IceHrm and Horilla but behind every double-entry ledger above. The suite covers "
    "time and attendance, scheduling, payroll and invoicing in one package, with Android and iOS apps. It "
    "books no double-entry ledger, and nothing on its price list is public — editions are quoted on request "
    "under annual contracts, so budgeting means talking to sales."
)

# icehrm — drop contestable superlative (Horilla also publishes prices); clarify lacked
ih = apps["icehrm"]
expect(ih["whyHere"], "the most transparently priced entry of the HR tail", "icehrm.whyHere")
ih["whyHere"] = (
    "IceHrm publishes its prices: the open-source edition is free to self-host, the Pro licence is a "
    "one-time payment in the $1,799–2,499 range, and the cloud starts around $10–12 per month plus roughly "
    "$1.10 per employee. Payroll itself sits in the paid editions — the free tier handles personnel "
    "records, leave and attendance."
)
expect(ih["lacked"], "expense reports stop at reporting", "icehrm.lacked")
ih["lacked"] = (
    "Payroll is locked to the paid editions, and expense reports feed no books — there is no double-entry "
    "ledger behind them."
)

# horilla — drop unverifiable 'youngest entry'
ho = apps["horilla"]
expect(ho["whyHere"], "the youngest entry of the list", "horilla.whyHere")
ho["whyHere"] = (
    "Horilla is a Django-based open-source HRMS whose payroll, attendance and leave modules ship free for "
    "self-hosting, with an optional cloud from $7 per user monthly. Releases stay active through 2026, and "
    "the whole system is open source rather than a capped community edition."
)

# ---------------- faq ----------------
faq = {item["q"]: item for item in pkg["faq"]}
q2 = "Is there a self-hosted accounting app for freelancers?"
expect(faq[q2]["a"], "Bigcapital costs nothing to run", "faq2")
faq[q2]["a"] = sub(
    faq[q2]["a"],
    "Bigcapital costs nothing to run and stands up with one Docker command",
    "Bigcapital carries no licence fee and stands up with one Docker command",
    "faq2 (self-hosting still costs infrastructure; licence cost is zero)",
)
q5 = "Is Akaunting worth self-hosting, or is it a dead end?"
expect(faq[q5]["a"], "version 3.3.0 shipped in October 2026", "faq5")
faq[q5]["a"] = sub(
    faq[q5]["a"],
    "version 3.3.0 shipped in October 2026 and the repository has passed 10,000 GitHub stars",
    "version 3.3.1 shipped on 11 November 2026 and the repository has passed 10,000 GitHub stars",
    "faq5 (GitHub API run 2026-11-13)",
)
pkg["faq"] = [faq[item["q"]] for item in pkg["faq"]]

# ---------------- sources: add pages backing the new TurboCASH facts ----------------
for url in ["https://www.turbocash.net/pages/languages.html", "https://www.turbocash.net/pages/TCBuy.html"]:
    if url not in pkg["sources"]:
        pkg["sources"].insert(pkg["sources"].index("https://www.turbocash.net") + 1, url)

# ---------------- compare-texts: onbalance corrections 4 and 5 ----------------
texts = cmp_data["texts"]
p_erp_tc = next(t for t in texts if t["a"] == "erpnext" and t["b"] == "turbocash")
expect(p_erp_tc["description"], "a free Windows desktop ledger in 17 languages", "onbalance[erpnext-vs-turbocash].description")
p_erp_tc["description"] = sub(
    p_erp_tc["description"],
    "a free Windows desktop ledger in 17 languages",
    "a free Windows desktop ledger in 25 languages",
    "onbalance correction (25 languages per official site)",
)
p_mf_tc = next(t for t in texts if t["a"] == "metasfresh" and t["b"] == "turbocash")
expect(p_mf_tc["why"], "a cash book, debtors, creditors and interfaces in 17 languages", "onbalance[metasfresh-vs-turbocash].why")
p_mf_tc["why"] = sub(
    p_mf_tc["why"],
    "a cash book, debtors, creditors and interfaces in 17 languages",
    "a cash book, debtors, creditors and interfaces in 25 languages",
    "onbalance correction (25 languages per official site)",
)

# ---------------- validation ----------------
for a in pkg["apps"]:
    assert len(a["whyHere"]) >= 50, "whyHere too short: %s (%d)" % (a["slug"], len(a["whyHere"]))
for t in pkg["top3"]:
    assert len(t["whyHere"]) >= 50, "top3 whyHere too short: %s" % t["slug"]
blob = json.dumps(pkg, ensure_ascii=False)
assert "17 languages" not in blob, "17 languages still present in package"
assert "ranks last of the HR group" not in blob
assert "25 languages" in blob
assert "half this list" not in blob
cmp_blob = json.dumps(cmp_data, ensure_ascii=False)
assert "17 languages" not in cmp_blob, "17 languages still present in compare-texts"
assert pkg["order"] == ["erpnext", "akaunting", "bigcapital", "turbocash", "metasfresh", "axelor", "compiere",
                        "etendo", "openbravo", "flectra", "orangehrm", "timetrex", "icehrm", "horilla"]
assert len(pkg["apps"]) == 11 and len(pkg["top3"]) == 3 and len(pkg["faq"]) == 5
assert sorted(a["slug"] for a in pkg["apps"] + pkg["top3"]) == sorted(pkg["order"])

def write_json(path, obj):
    raw = open(path, "rb").read()
    eol = "\r\n" if b"\r\n" in raw[:200] else "\n"
    with io.open(path, "w", encoding="utf-8", newline=eol) as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)

write_json(PKG, pkg)
write_json(CMP, cmp_data)

print("OK: package and compare-texts written")
print("whyHere lengths:", {a["slug"]: len(a["whyHere"]) for a in pkg["apps"]})
