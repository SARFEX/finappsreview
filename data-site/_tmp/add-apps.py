# -*- coding: utf-8 -*-
# Add the apps array (positions 4-11) to the retirement top package.
# Every claim is grounded in the digest cards (personal-finance.json /
# investments.json) that the fact-checker verified against the built page.
import json, io

P = r"D:\Projects\finance-apps-directory\data-site\tops-content\top-best-retirement-planning-apps.json"
raw = io.open(P, "rb").read()
d = json.loads(raw.decode("utf-8"))
assert "apps" not in d

EN = "\u2013"  # en dash for $199–349
EM = "\u2014"  # em dash

apps = [
 {
  "slug": "portfolio-charts",
  "whyHere": "Portfolio Charts is the free backtesting anchor of this top: the independent site publishes returns, drawdowns, safe withdrawal rates and retirement analysis for historical index-investing strategies, with data published since 2015. It is aimed at long-term buy-and-hold investors choosing a portfolio for decades.",
  "strengths": [
   "Completely free per the catalog, with no separate paid tiers stated",
   "Backtests cover returns, drawdowns, safe withdrawal rates and retirement analysis",
   "Independent project run by a single engineer, publishing data since 2015"
  ],
  "lacked": "Web only " + EM + " the catalog lists no mobile apps " + EM + " and the analysis backtests historical index strategies rather than modeling your own finances like the planners above."
 },
 {
  "slug": "portfolio-visualizer",
  "whyHere": "Portfolio Visualizer is the quantitative suite of this top: backtesting of mutual funds, ETFs and stocks, factor regression in the Fama-French style, Monte Carlo simulation, optimization and tactical asset allocation, served from a free base tier. The catalog caps the free tier's history at about 10 years and lists paid plans around $30 a month for Pro.",
  "strengths": [
   "Backtesting, factor regression, Monte Carlo simulation, optimization and tactical asset allocation in one web suite",
   "Free base tier, with about 10 years of history per the catalog",
   "Serves both self-directed retail investors and advisors"
  ],
  "lacked": "Web only, and the free tier's roughly 10-year history limit pushes longer studies to paid plans at about $30 a month."
 },
 {
  "slug": "testfolio",
  "whyHere": "testfolio is the browser backtester of this top: it compares asset allocations with rebalancing, cash flows, tactical strategies and optimization, and runs Monte Carlo retirement simulations for ETFs, stocks, funds and custom data series. The catalog records a following among self-directed investors on Reddit (r/LETFs, r/Bogleheads) as a free alternative to Portfolio Visualizer.",
  "strengths": [
   "Monte Carlo retirement simulations run free in the browser alongside backtesting, rebalancing and tactical strategies",
   "Accepts ETFs, stocks, funds and custom data series",
   "Most features remain free, with paid Pro tiers available"
  ],
  "lacked": "Web only " + EM + " the catalog lists no mobile apps " + EM + " and the exact prices of the paid Pro / Pro+ tiers are not confirmed."
 },
 {
  "slug": "morningstar",
  "whyHere": "Morningstar is the research agency of this top: star ratings and in-depth analysis of mutual funds, ETFs and stocks, plus data and portfolio analysis tools on the web, Android and iOS. Some data is free; full analysis sits behind the Morningstar Investor subscription at about $199" + EN + "349 a year depending on the tariff.",
  "strengths": [
   "Independent research: star ratings plus in-depth analysis of mutual funds, ETFs and stocks",
   "Data and portfolio analysis tools on web, Android and iOS, with some data free",
   "Morningstar Investor costs about $199" + EN + "349 a year with a 14-day trial period"
  ],
  "lacked": "Full analysis is behind the Investor subscription, and the catalog notes regular discounts and occasional $99-a-year promos, so the price you pay varies."
 },
 {
  "slug": "futureworth",
  "whyHere": "FutureWorth is the iPhone coach of this top: it shows where you stand today with a Financial Safety Score, net worth and monthly surplus, then forecasts where your money is heading. Its what-if modeling covers buying a home, rising income, and paying off a mortgage early versus investing, with FutureWorth Pro at $6.99 a month or $39.99 a year.",
  "strengths": [
   "What-if modeling of concrete decisions: buying a home, rising income, paying off a mortgage early versus investing",
   "Starting point is measurable: Financial Safety Score, net worth and monthly surplus",
   "FutureWorth Pro unlocks at $6.99 a month or $39.99 a year"
  ],
  "lacked": "iPhone only " + EM + " the catalog lists no web or Android version " + EM + " and transaction budgeting and spreadsheets are deliberately left out."
 },
 {
  "slug": "wealth-coach-pro",
  "whyHere": "Wealth Coach Pro is the decision coach of this top for major financial choices " + EM + " a new home, a career change, kids' education, early retirement " + EM + " modeling how each decision affects retirement, cash and other goals. The plan is built once and revisited as life changes, and basic use requires no bank connections.",
  "strengths": [
   "Models how major decisions " + EM + " a new home, career change, kids' education, early retirement " + EM + " affect retirement and cash goals",
   "Available on iOS and Android, with the plan revisited as life changes",
   "Bank connections are not required for basic use"
  ],
  "lacked": "Editing the plan and running simulations sit behind a paid tariff or trial whose prices the site does not publish; the free tier covers the financial profile."
 },
 {
  "slug": "moneytool",
  "whyHere": "MoneyTool is the broadest-platform app of this top: expenses, budgets, accounts, net worth and financial forecasts on one dashboard across Android, iOS, iPadOS and Mac, working with no sign-up, no ads and no bank linking. It is positioned for questions like \"how long could I live without income\", with basic functions free and the rest at $9.99 a year, $1.99 a month or a $24.99 lifetime license.",
  "strengths": [
   "Runs on Android, iOS, iPadOS and macOS",
   "Works with no sign-up, no ads and no bank linking",
   "Basic functions are free; Yearly $9.99/year, Monthly $1.99/month or a Lifetime $24.99 license"
  ],
  "lacked": "No bank linking means the data is entered and maintained by hand, and parts of the dashboard beyond the free basic functions sit behind the paid plans."
 },
 {
  "slug": "paisa",
  "whyHere": "Paisa is the self-hosted option of this top: a free open-source manager with a web interface, built on double-entry ledger files so the data stays with you as plain text. The app adds dashboards, budgets, asset price tracking and tax reports, with retirement planning, portfolio analytics and multi-currency support among its catalog features.",
  "strengths": [
   "Free and open source, self-hosted on double-entry ledger files",
   "Data stays with the user as plain text files",
   "Wide catalog feature set: budgets, asset price tracking, tax reports, multi-currency support"
  ],
  "lacked": "Self-hosting is the price of the data ownership: there is no managed service, and the catalog lists web only, so setup and maintenance are on you."
 },
]

# apps = tail of order after the top3 (established package convention)
expected_tail = d["order"][3:]
assert [a["slug"] for a in apps] == expected_tail
d["apps"] = apps

out = (json.dumps(d, ensure_ascii=False, indent=1)).replace("\n", "\r\n").encode("utf-8")
io.open(P, "wb").write(out)

chk = json.loads(io.open(P, "rb").read().decode("utf-8"))
print("apps slugs:", [a["slug"] for a in chk["apps"]])
print("whyHere lens:", {a["slug"]: len(a["whyHere"]) for a in chk["apps"]})
assert all(len(a["whyHere"]) >= 50 for a in chk["apps"])
print("bytes:", len(out))
