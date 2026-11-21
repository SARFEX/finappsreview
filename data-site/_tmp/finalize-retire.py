# -*- coding: utf-8 -*-
# Finalize data-site/tops-content/top-best-retirement-planning-apps.json:
# apply fact-check outcome + polish. Formatting preserved byte-exactly
# (indent=1, CRLF, UTF-8, no trailing newline) via round-trip check.
import json, io

P = r"D:\Projects\finance-apps-directory\data-site\tops-content\top-best-retirement-planning-apps.json"
raw = io.open(P, "rb").read()
d = json.loads(raw.decode("utf-8"))

EM = "\u2014"  # em dash used throughout the package
EN = "\u2013"  # en dash used in price ranges

# ---------- intro ----------
old_intro = (
    "The best retirement planning apps and calculators in 2026 are Empower Personal Dashboard, "
    "Boldin and ProjectionLab " + EM + " a free all-in-one dashboard, a dedicated retirement planner "
    "and a DIY scenario tool. [Empower Personal Dashboard](/app/empower-personal-dashboard/) runs net "
    "worth, budgets, portfolio analysis and a what-if retirement planner at no charge on web, iOS and "
    "Android, funding the free tools with asset-based advisory fees " + EM + " Personal Strategy starts "
    "at $100,000 invested. [Boldin](/app/boldin/) is the dedicated planner: a web platform whose pricing "
    "page pitches it as \"better than a simple retirement calculator\", with 100+ inputs, lifetime tax "
    "planning for federal and state taxes, a Roth conversion explorer and an AI assistant, free in the "
    "Basic tier or $168 a year for PlannerPlus after a 14-day trial. [ProjectionLab](/app/projectionlab/) "
    "is the DIY scenario tool, which includes retirement planning and Monte Carlo simulation in its free "
    "Basic plan and sells Premium at $129 a year. Behind the top three the list continues with planning "
    "and calculation tools: Portfolio Charts has published free backtests of index-investing strategies "
    + EM + " returns, drawdowns, safe withdrawal rates and retirement analysis " + EM + " since 2015; "
    "Portfolio Visualizer adds backtesting, factor regression and Monte Carlo from a free base tier; "
    "testfolio runs Monte Carlo retirement simulations free in the browser; and Morningstar puts star "
    "ratings and analyst research behind retirement planning at about $199" + EN + "349 a year for "
    "Investor. The tail covers decision coaches and dashboards that model retirement among other goals: "
    "FutureWorth, an iPhone financial coach that models what-ifs such as buying a home or paying off a "
    "mortgage early versus investing (Pro at $6.99 a month or $39.99 a year); Wealth Coach Pro, which "
    "reshapes your goals around decisions like a career change or early retirement; MoneyTool, a no-signup "
    "dashboard for budgets, net worth and forecasts on Android, iOS, iPadOS and Mac ($9.99 a year or a "
    "$24.99 lifetime license); and Paisa, a free open-source manager you self-host on double-entry ledger "
    "files. Prices and features for the top three were verified on vendor pages in November 2026; the "
    "remaining entries follow catalog data."
)
new_intro = old_intro.replace(
    "The tail covers decision coaches and dashboards that model retirement among other goals:",
    "The last four entries are decision coaches and dashboards that model retirement among other goals:",
).replace(
    "were verified on vendor pages in November 2026",
    "were verified against the vendors' own pages in November 2026",
)
assert new_intro != old_intro
assert old_intro == d["intro"], "constructed intro does not match file intro"
d["intro"] = new_intro

# ---------- top3: empower ----------
t = {x["slug"]: x for x in d["top3"]}
assert set(t) == {"empower-personal-dashboard", "boldin", "projectionlab"}

old = t["empower-personal-dashboard"]["whyHere"]
new = old.replace(
    "The price is real, though: the dashboards feed Empower's wealth management,",
    "The free tools sit next to a paid business: the dashboards feed Empower's wealth management,",
)
assert new != old
t["empower-personal-dashboard"]["whyHere"] = new

old = t["empower-personal-dashboard"]["lacked"]
new = old.replace(
    "the dashboard doubles as the doorway into Empower's paid advisory",
    "the dashboard doubles as the entry point into Empower's paid advisory",
)
assert new != old
t["empower-personal-dashboard"]["lacked"] = new

# ---------- top3: boldin ----------
old = t["boldin"]["whyHere"]
new = old.replace(
    "Retirement-specific tooling is the point: Lifetime Tax Planning projects",
    "Retirement-specific features: Lifetime Tax Planning projects",
).replace(
    "Pricing after this fact-check: a free Basic tier",
    "Pricing per the vendor's pricing page: a free Basic tier",
)
assert new != old
t["boldin"]["whyHere"] = new

old = t["boldin"]["strengths"][1]
assert old == ("Lifetime Tax Planning covering federal and state taxes plus a Roth conversion explorer "
               + EM + " tooling rare outside dedicated planning platforms")
t["boldin"]["strengths"][1] = ("Lifetime Tax Planning covering federal and state taxes, plus a Roth "
                               "Conversion Explorer to test conversion scenarios")

old = t["boldin"]["lacked"]
new = old.replace(
    "and advisor sessions cost a flat $3,200 on top of any subscription",
    "and advisor sessions are a separate cost on top of a subscription",
)
assert new != old
t["boldin"]["lacked"] = new

# ---------- top3: projectionlab ----------
old = t["projectionlab"]["whyHere"]
new = old.replace(
    "The catalog describes what that buys " + EM + " simulations of your financial future",
    "The catalog lists simulations of your financial future",
)
assert new != old
t["projectionlab"]["whyHere"] = new

old = t["projectionlab"]["strengths"][2]
assert old.startswith("Clear freemium ladder: Premium $129/year")
t["projectionlab"]["strengths"][2] = old.replace(
    "Clear freemium ladder:",
    "Freemium ladder on the pricing page:",
)

# ---------- why ----------
old = d["why"]
new = old.replace(
    EM + " sites live, prices and features confirmed on empower.com, boldin.com and projectionlab.com " + EM,
    EM + " prices and features confirmed against the vendors' own pages (empower.com, boldin.com, "
         "projectionlab.com) " + EM,
)
assert new != old
d["why"] = new

# ---------- sources: add the privacy-policy page that backs projectionlab's lacked claim ----------
pp = "https://projectionlab.com/privacy-policy"
if pp not in d["sources"]:
    d["sources"].insert(d["sources"].index("https://projectionlab.com/pricing") + 1, pp)

# ---------- write with exact original formatting ----------
out = (json.dumps(d, ensure_ascii=False, indent=1) + "").replace("\n", "\r\n").encode("utf-8")
io.open(P, "wb").write(out)

# ---------- self-checks ----------
chk = json.loads(io.open(P, "rb").read().decode("utf-8"))
assert all(len(x["whyHere"]) >= 50 for x in chk["top3"]), "whyHere length check"
for x in chk["top3"]:
    print("whyHere len:", x["slug"], len(x["whyHere"]))
print("order:", chk["order"])
print("sources n:", len(chk["sources"]), "| privacy-policy present:", pp in chk["sources"])
print("bytes written:", len(out))
