#!/usr/bin/env python3
"""Round-1 critic fixes for data-site/compare-texts/*.json.

1. Finding 2: strip the duplicated "Choose {Name} if " prefix from pickAIf/pickBIf
   in all English packages (template renders "Pick {Name} if: {text}").
2. Finding 2 (corpus): translate the two Russian packages
   (top-free-offline-finance-trackers, top-free-trading-portfolio-analytics)
   to English; their "Pick X if: Выбирайте X, если…" artifact rendered on 18 dist pages.
3. Finding 4 (text side): Manager's code is FSL-1.1-Apache-2.0 = source-available,
   not OSI open source; fix the two texts that call it open source.
All facts taken from database/apps.json cards (and preserved from the Russian originals,
which match the cards).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\Projects\finance-apps-directory")
TEXTS = ROOT / "data-site" / "compare-texts"
RU_PKGS = {"top-free-offline-finance-trackers", "top-free-trading-portfolio-analytics"}

names = {a["slug"]: a["name"] for a in json.load(open(ROOT / "database" / "apps.json", encoding="utf-8"))}

COMMON_FIRST = {"you", "your", "automatic", "open-source", "fingerprint", "a", "an", "receipt", "envelope"}

# ---------------------------------------------------------------- translations
T = {}

# ---------------- package: top-free-offline-finance-trackers (facts: bluecoins, fingrom,
# money-manager-ex, monefy, onbalance cards)
T["top-free-offline-finance-trackers"] = {
 "bluecoins|onbalance": dict(
  why="You are comparing two mobile offline trackers with manual entry and multi-currency support that take opposite approaches to money. Bluecoins runs a freemium model: an ad-supported free version plus a one-time Premium purchase with no subscription, a 3.77 App Store rating, and QIF/CSV statement import for moving over from Quicken or MS Money. onbalance is completely free with no ads or in-app purchases and is built for solopreneur finances: it adds cash-flow projection and shared access, neither of which Bluecoins lists.",
  verdict="Bluecoins suits a classic personal budget with reports and charts where ads or a one-time Premium purchase are acceptable. onbalance suits a solopreneur who plans cash flow, shares data with a partner and wants to pay nothing while seeing no ads.",
  keyDifferences=[
   "Pricing: Bluecoins is freemium with ads and a one-time Premium purchase; onbalance is completely free with no ads or in-app purchases",
   "onbalance adds cash-flow projection and shared access; Bluecoins lists neither feature",
   "Bluecoins imports QIF/CSV statements for switching from Quicken/MS Money; onbalance claims no statement import",
   "Bluecoins holds a 3.77 App Store rating; the onbalance card lists no rating",
  ],
  pickAIf="your accounting lives on Android or iOS and QIF/CSV import plus ready reports and charts matter most",
  pickBIf="you want a completely free ad-free app for small-business finances with cash-flow projection"),
 "bluecoins|fingrom": dict(
  why="Price is the headline difference: Bluecoins is a freemium app with ads and a one-time Premium purchase, while Fingrom is completely free with no ads, no limits and an open codebase. Platform coverage splits the same way: Bluecoins lives on Android and iOS only, whereas Fingrom installs on Windows, macOS, Linux, the web, Android and iOS and keeps devices in step through P2P synchronization. Fingrom also brings goals, bill reminders and cryptocurrency support that Bluecoins' feature list does not include.",
  verdict="Bluecoins fits anyone who wants a familiar mobile app with budgets, reports and cloud backup. Fingrom fits anyone who wants a free open tool on every device from desktop to phone, with goals and crypto on top.",
  keyDifferences=[
   "Price: Bluecoins is freemium with ads and a one-time Premium purchase; Fingrom is completely free with no ads or limits",
   "Platforms: Bluecoins is Android and iOS; Fingrom covers six platforms including Windows, macOS, Linux and the web",
   "Fingrom is open-source with local data and P2P sync; Bluecoins is closed-source and leans on cloud backup",
   "Fingrom supports cryptocurrencies, goals and bill reminders; Bluecoins has none of those",
  ],
  pickAIf="a phone on Android or iOS is enough and QIF/CSV import with reports is what you need",
  pickBIf="you want free open accounting without ads on desktop and mobile with P2P sync"),
 "bluecoins|money-manager-ex": dict(
  why="What to pick when both tools cover budgets, multi-currency, reports and offline mode? Bluecoins is a freemium Android and iOS app with ads, a one-time Premium purchase and a 3.77 App Store rating, plus QIF/CSV statement import for switching from Quicken or MS Money. Money Manager Ex is a completely free open-source project under the GNU GPL developed since 2006: unlike Bluecoins it tracks investments and net worth, and it encrypts data with AES and keeps it local.",
  verdict="Bluecoins suits a phone-only bookkeeper who values ready-made reports with cloud backup. Money Manager Ex suits anyone counting not just expenses but also stocks and assets, who prefers a desktop program with open code.",
  keyDifferences=[
   "Price: Bluecoins is freemium with ads; Money Manager Ex is completely free open-source software with no ads",
   "Money Manager Ex tracks investments and net worth; Bluecoins lists neither",
   "MMEX encrypts data with AES and stores it locally; Bluecoins relies on cloud backup and sync",
   "Bluecoins holds a 3.77 App Store rating; MMEX has been developed since 2006 under the GNU GPL",
  ],
  pickAIf="you keep your books on one phone and statement import from Quicken/MS Money via QIF/CSV matters",
  pickBIf="you want investments, net worth and a free desktop tool with open code"),
 "monefy|onbalance": dict(
  why="You want to log a purchase in your phone within seconds, without registration or bank connections. Monefy bets on minimalism: sign-up is optional, data stays on the device, syncing runs through your own Google Drive or Dropbox, and Premium is an auto-renewing subscription at $59.99 on the US App Store. onbalance is completely free without ads or purchases and trades minimalism for cash-flow projection, shared access, cryptocurrency support and end-to-end encryption.",
  verdict="Monefy suits those who value the fastest possible entry and a minimal interface in personal finances. onbalance suits a solopreneur who wants a free subscription-free app, plans cash flow and shares data access with a partner.",
  keyDifferences=[
   "Monefy Premium is an auto-renewing $59.99 subscription (US App Store); onbalance is free with no ads or purchases",
   "onbalance adds cash-flow projection and shared access; Monefy's feature list has neither",
   "Monefy syncs through the user's own Google Drive or Dropbox; onbalance claims end-to-end encryption",
   "onbalance supports cryptocurrencies; Monefy has no such feature",
  ],
  pickAIf="you want the fastest purchase entry possible with a minimal interface and no mandatory registration",
  pickBIf="you refuse to pay a subscription and need cash-flow projection with shared access"),
 "fingrom|onbalance": dict(
  why="Both apps are completely free, ad-free and work offline, but only Fingrom can call its code open. The platform gap is fundamental: Fingrom spans six platforms from Windows and Linux to Android, iOS and the web, while onbalance is limited to iOS, iPadOS and Android. Fingrom adds budgets, goals and bill reminders on top of P2P synchronization, whereas onbalance is tuned for solopreneur finances with cash-flow projection and shared access.",
  verdict="Fingrom suits anyone who wants one open unlimited tool for personal finances on every device, desktop included. onbalance suits an entrepreneur who lives in a smartphone, plans cash flow and shares data through joint access.",
  keyDifferences=[
   "Fingrom is open-source with no ads and no limits; onbalance's code is closed despite the same zero price",
   "Platforms: Fingrom covers Windows, macOS, Linux, the web, Android and iOS; onbalance is iOS, iPadOS and Android only",
   "Fingrom provides budgets, goals and bill reminders; onbalance has no budgeting",
   "onbalance offers cash-flow projection and shared access; Fingrom instead syncs devices via P2P",
  ],
  pickAIf="you want open code, desktop platforms and budgets with goals without any payments",
  pickBIf="your accounting lives solely in a phone and cash-flow projection with shared access matter"),
 "money-manager-ex|onbalance": dict(
  why="Two free offline tools with manual entry and multi-currency support face each other, but they are shaped for different jobs. Money Manager Ex is an open cross-platform personal finance manager: beyond budgets it tracks investments and net worth, encrypts data with AES and keeps everything stored locally. onbalance is filed under business accounting and built for solopreneurs: it brings cash-flow projection and shared access, but budgets and investments are missing from its feature list.",
  verdict="Money Manager Ex suits anyone running a full balance from budgets to stocks and fixed assets on a computer or phone. onbalance suits a solopreneur who needs free mobile cash-flow accounting and shared access to the data.",
  keyDifferences=[
   "Money Manager Ex is open-source under the GNU GPL with history since 2006; onbalance's code is closed",
   "MMEX tracks investments, net worth and recurring transactions; onbalance lists no budgets or investments",
   "Platforms: MMEX runs on Windows, macOS, Linux, Android and iOS; onbalance is iOS, iPadOS and Android only",
   "onbalance targets solopreneur finances with cash-flow projection and shared access",
  ],
  pickAIf="you want budgets, investments and net worth in an open free application",
  pickBIf="you are a solopreneur and want mobile cash-flow accounting with shared access"),
 "fingrom|monefy": dict(
  why="For its extended version Monefy charges an auto-renewing $59.99 subscription on the US App Store, while Fingrom is completely free with no ads, limits or purchases and an open codebase. Feature-wise Fingrom is far wider: budgets, goals, bill reminders, cryptocurrencies, reports and cash-flow projection across six platforms from Windows to iOS. Monefy answers with minimalist purchase entry in seconds without mandatory registration and syncing through your own Google Drive or Dropbox.",
  verdict="Fingrom suits anyone who wants full free accounting with budgets and goals on desktop and mobile alike. Monefy suits those content with a simple phone expense tracker with the fastest entry and minimal setup.",
  keyDifferences=[
   "Price: Fingrom is completely free with no ads; Monefy Premium is a $59.99 subscription (US App Store)",
   "Fingrom is open-source; Monefy's code is closed",
   "Fingrom delivers budgets, goals, reminders, cryptocurrencies and cash-flow projection; Monefy's set is minimal",
   "Platforms: Fingrom covers six including Windows, macOS, Linux and the web; Monefy is Android and iOS only",
  ],
  pickAIf="you want broad free accounting with budgets and goals and no subscriptions on all your devices",
  pickBIf="you prefer minimalist expense entry in seconds and will pay a subscription for extras"),
 "monefy|money-manager-ex": dict(
  why="Minimalism versus full-scale accounting. Monefy is the simplest possible tracker: a purchase is logged in seconds, registration is optional, data stays on the device, syncing runs through the user's own Google Drive or Dropbox, and Premium is an auto-renewing $59.99 subscription. Money Manager Ex is an open cross-platform GNU GPL project developed since 2006: budgets, recurring transactions, investments and net worth with AES-encrypted local data — all of it free.",
  verdict="Monefy suits those who only want to jot expenses down on a phone quickly, with no registration or setup. Money Manager Ex suits anyone keeping full books with budgets, investments and net worth who prefers open code.",
  keyDifferences=[
   "Monefy Premium is an auto-renewing $59.99 subscription; Money Manager Ex is completely free (open source, no ads)",
   "MMEX tracks investments, net worth and recurring transactions; Monefy has none of these",
   "MMEX encrypts data with AES; Monefy syncs through the user's own Google Drive or Dropbox",
   "MMEX has been developed since 2006 under the GNU GPL; Monefy is a closed Android and iOS app",
  ],
  pickAIf="you want simple expense entry in seconds without registration or extra features",
  pickBIf="you want free open accounting with budgets, investments and AES encryption"),
 "fingrom|money-manager-ex": dict(
  why="Open code and a zero price tag are shared, so the choice comes down to feature set and platforms. Fingrom spans six platforms — Windows, macOS, Linux, the web, Android and iOS — and adds goals, bill reminders, cryptocurrencies and cash-flow projection with P2P synchronization between devices. Money Manager Ex is stronger at the classics of personal accounting: investments, net worth, recurring transactions and reports with AES-encrypted local data, but it has no web version.",
  verdict="Fingrom suits anyone who wants modern features like goals, cryptocurrencies and cash-flow projection with sync across all devices, web included. Money Manager Ex suits methodical bookkeepers for whom stocks, fixed assets and a desktop mode matter more than a web version.",
  keyDifferences=[
   "Fingrom has a web version and P2P synchronization; Money Manager Ex has no web platform",
   "Fingrom supports cryptocurrencies, goals and bill reminders; MMEX counters with investments and net worth",
   "Fingrom adds cash-flow projection; it is missing from MMEX's feature list",
   "MMEX encrypts local data with AES; Fingrom stores data locally with encryption and P2P sync",
  ],
  pickAIf="you want a web version, cryptocurrencies, goals and P2P synchronization between devices",
  pickBIf="investments, net worth and desktop accounting with AES encryption are your priority"),
}

# ---------------- package: top-free-trading-portfolio-analytics (facts: webull, moomoo,
# saxo, tradestation, metatrader-5 cards)
T["top-free-trading-portfolio-analytics"] = {
 "moomoo|webull": dict(
  why="Choosing between two free broker apps for active trading — their platforms are identical (Android, iOS, web, Windows, macOS) and the divergence starts with tariffs and features. Moomoo advertises $0 commissions and $0 per contract on US stocks and options for US residents (other markets have their own terms), whereas Webull keeps $0 commissions on stocks and ETFs and waives only the options transaction fee — exchange and regulatory fees are paid separately. Feature-wise Moomoo adds an AI assistant and multi-currency support, while Webull is the only one of the pair with a confirmed 4.7 App Store rating.",
  verdict="Moomoo fits a trader of US stocks and options who wants a zero per-contract fee, AI tools and access to Hong Kong, Singapore and Japan. Webull fits those who value paper trading, advanced charting and an app with a confirmed 4.7 App Store rating.",
  keyDifferences=[
   "Options: Moomoo charges $0 per US options contract for residents; Webull waives the transaction fee but exchange and regulatory charges are separate",
   "Features: Moomoo adds an AI assistant and multi-currency support; Webull's feature list has neither",
   "App Store rating: Webull is 4.7; Moomoo's card lists no rating",
   "Markets: Moomoo covers the US, Hong Kong, Singapore, Japan and more; Webull's description names stocks, ETFs, options and crypto",
  ],
  pickAIf="you trade US options with a zero per-contract fee and want AI tools, multi-currency support and Asian markets",
  pickBIf="paper trading, advanced charting and an app with a confirmed 4.7 App Store rating matter most"),
 "saxo|webull": dict(
  why="Price splits this pair more sharply than anything else. Webull holds $0 commissions on stocks and ETFs and charges no options transaction fee (exchange and regulatory fees are separate), having earned a 4.7 rating. Saxo — the app of Danish Saxo Bank, founded in 1992 in Copenhagen — works in tiers: Classic with no minimum deposit, Platinum from 200,000 and VIP from one million (EUR/USD), plus an annual custody fee of 0.15/0.12/0.09% depending on the tier. In return Saxo opens more than 70,000 instruments with professional analytics and premium positioning. Both apps are free; only Webull supports crypto.",
  verdict="Saxo targets wealthy and active investors who need maximum instrument coverage (70,000+), multi-currency support and premium-grade analytics. Webull fits the active trader with a smaller capital: $0 stock and ETF commissions, options without a transaction fee and cryptocurrency access.",
  keyDifferences=[
   "Tariffs: Webull is $0 commissions on stocks and ETFs; Saxo prices by tier with Platinum from 200,000 EUR, VIP from about 1,000,000 EUR and a 0.15/0.12/0.09% annual custody fee",
   "Coverage: Saxo opens 70,000+ instruments; Webull's card names stocks, ETFs, options and crypto",
   "Crypto: Webull supports cryptocurrencies; Saxo's feature list has no crypto support",
   "App Store rating: Webull is 4.7; Saxo is 4.47",
  ],
  pickAIf="you have substantial capital and need 70,000+ instruments, multi-currency support and premium professional analytics",
  pickBIf="your capital is smaller and you want $0 stock and ETF commissions, options without a transaction fee and crypto"),
 "tradestation|webull": dict(
  why="The divergence shows most in options and futures: Webull charges no options transaction fee (exchange and regulatory fees are separate), while TradeStation, at $0 base commissions on stocks, ETFs and options, bills from $0.50 per options contract, $1.50 per futures contract per side and $0.50 for micro futures. TradeStation is built for systematic trading: the platform embeds the EasyLanguage strategy automation language, and the company's history goes back to 1982. Webull's strengths lie elsewhere — paper trading and crypto, plus a confirmed 4.7 App Store rating.",
  verdict="TradeStation suits the trader who pays $1.50 per side for futures ($0.50 for micro contracts) and automates strategies in EasyLanguage. Webull suits those who want commission-free stocks and ETFs, options without a transaction fee, crypto and a paper account to test ideas.",
  keyDifferences=[
   "Options: Webull waives the transaction fee (exchange and regulator charges separate); TradeStation bills from $0.50 per contract",
   "Futures: only TradeStation — $1.50 per contract per side and $0.50 micro futures; Webull's card lists no futures",
   "Automation: TradeStation embeds the EasyLanguage language; Webull claims no strategy language",
   "Crypto: Webull supports cryptocurrencies; TradeStation's feature list has no crypto",
  ],
  pickAIf="you trade futures and options and write automated strategies in EasyLanguage",
  pickBIf="you want options without a transaction fee, crypto and free paper trading"),
 "metatrader-5|moomoo": dict(
  why="If your instrument is currency pairs and futures rather than stocks, MetaTrader 5 delivers a multi-asset forex platform with algo trading on MQL5 and trading signals, whereas Moomoo is a broker with a social component whose US residents trade stocks and options with no commissions and no per-contract fee. MetaTrader 5 runs on six platforms including Linux — the only one in this group — and costs the trader nothing: it monetizes through broker licenses, the MetaTrader Market and signal subscriptions. Moomoo, made by Hong Kong-based Futu, claims over 29 million users and US, Hong Kong, Singapore and Japan markets, but no Linux support.",
  verdict="MetaTrader 5 is for the forex trader who writes robots in MQL5, subscribes to signals or works under Linux among other systems. Moomoo is for a US and Asian equity trader who values a $0 options contract fee, the social component and AI tools in the app.",
  keyDifferences=[
   "Platforms: MetaTrader 5 runs on Windows, macOS, Linux, Android, iOS and the web; Moomoo covers Android, iOS, web, Windows and macOS with no Linux",
   "Model: Moomoo is a broker with $0 commissions and $0 per contract on US stocks and options; MetaTrader 5 is free for traders and monetizes through broker licenses, the Market and signal subscriptions",
   "Focus: MetaTrader 5 centers on forex, exchange markets and futures with MQL5 algo trading; Moomoo covers stocks, options, crypto and US, Hong Kong, Singapore and Japan markets",
   "Audience: Moomoo claims 29+ million users; MetaTrader 5 shows 10+ million Android installs",
  ],
  pickAIf="you trade forex and futures, automate strategies on MQL5 or work under Linux",
  pickBIf="you want US stocks and options at $0 per contract, a social component and Hong Kong, Singapore and Japan markets"),
 "metatrader-5|saxo": dict(
  why="Seventy thousand instruments versus a trader's terminal. Saxo is the app of a Danish investment bank (1992, Copenhagen) with a lineup of 70,000+ instruments and professional analytics for a wealthy audience, Classic, Platinum and VIP tiers (the top threshold starting at about one million) and an annual custody fee of 0.09–0.15%. MetaTrader 5 is a multi-asset platform for forex, exchange markets and futures, released in 2010 and distributed through hundreds of brokers: it is free for the trader, while MetaQuotes earns on broker licenses, the Market and signal subscriptions. On features MetaTrader 5 adds crypto, an AI assistant and Linux, none of which Saxo's card lists; Saxo, in turn, has a confirmed 4.47 App Store rating.",
  verdict="Saxo addresses wealthy and active investors who need the widest instrument choice, multi-currency support and premium analytics. MetaTrader 5 is for the forex and futures trader who values MQL5 algo trading, trading signals and Linux support.",
  keyDifferences=[
   "Coverage: Saxo opens 70,000+ instruments; MetaTrader 5 focuses on forex, exchange markets and futures with MQL5 algo trading",
   "Costs: Saxo charges a 0.15/0.12/0.09% annual custody fee with Platinum from 200,000 EUR and VIP from about 1,000,000 EUR; MetaTrader 5 is free for traders",
   "Features: MetaTrader 5 includes crypto and an AI assistant; Saxo's feature list has neither",
   "Platforms: MetaTrader 5 spans six platforms including Linux; Saxo covers web, Android, iOS, Windows and macOS",
  ],
  pickAIf="you have substantial capital and need 70,000+ instruments, multi-currency support and the bank's premium analytics",
  pickBIf="you trade forex and futures and need MQL5, signals, crypto or Linux support"),
 "metatrader-5|tradestation": dict(
  why="Building an automated trading system? Both platforms embed their own languages — TradeStation's is EasyLanguage, MetaTrader 5's is MQL5 — but they diverge on market focus and tariffs: TradeStation is a broker with $0 base commissions on stocks, ETFs and options (options from $0.50 per contract, futures $1.50 per contract per side), while MetaTrader 5 is free for the trader and concentrates on forex and futures with signal subscriptions. MetaTrader 5 also supports crypto, multi-currency accounts and Linux — not one of which appears in TradeStation's card.",
  verdict="MetaTrader 5 is the forex trader's pick when MQL5 algo trading, trading signals, multi-currency support and Linux matter. TradeStation is for the active trader of US stocks, options and futures willing to pay from $0.50 per options contract for a platform with history since 1982.",
  keyDifferences=[
   "Commissions: TradeStation has $0 base rates on stocks, ETFs and options, options from $0.50 per contract and futures at $1.50 per side; MetaTrader 5 is free for traders",
   "Automation languages: TradeStation ships EasyLanguage; MetaTrader 5 ships MQL5 with trading signals",
   "Features: MetaTrader 5 includes crypto, multi-currency support and an AI assistant; TradeStation's card has none",
   "Platforms: MetaTrader 5 runs on six platforms with Linux; TradeStation covers Android, iOS, web, Windows and macOS",
  ],
  pickAIf="you trade forex and need MQL5, signals, crypto and Linux support",
  pickBIf="you trade US stocks, options and futures and write strategies in EasyLanguage"),
 "moomoo|saxo": dict(
  why="A premium bank against zero commissions: Moomoo promises US residents $0 commissions and $0 per contract on US stocks and options, while Saxo charges by tier and adds an asset custody fee of 0.15/0.12/0.09% per year — with free apps and Classic, Platinum (from 200,000 EUR) and VIP (about 1,000,000 EUR) tiers. Coverage differs too: Saxo lists more than 70,000 instruments under the banner of Denmark's Saxo Bank with premium positioning, while Moomoo claims 29+ million users, a social component, an AI assistant and US, Hong Kong, Singapore and Japan markets. Only Saxo has a confirmed App Store rating — 4.47.",
  verdict="Saxo is built for the wealthy investor for whom lineup breadth (70,000+ instruments), multi-currency support and premium service outweigh the per-trade fee. Moomoo is for the active trader of US stocks and options who wants $0 commissions and $0 per contract, AI tools and Asian markets.",
  keyDifferences=[
   "Commissions: Moomoo charges $0 and $0 per contract on US stocks and options for residents; Saxo prices by tier plus a 0.15/0.12/0.09% annual custody fee",
   "Instruments: Saxo lists 70,000+; Moomoo publishes no total but names US, Hong Kong, Singapore and Japan markets",
   "Features: Moomoo has an AI assistant and crypto support; Saxo's feature list has neither",
   "App Store rating: Saxo is 4.47; Moomoo's card lists no rating",
  ],
  pickAIf="you trade US stocks and options at $0 per contract and want AI tools, a social component and Asian markets",
  pickBIf="your priority is 70,000+ instruments, multi-currency support and premium service rather than zero commissions"),
 "moomoo|tradestation": dict(
  why="For a US options trader the arithmetic decides: Moomoo charges $0 commissions and $0 per contract on US stocks and options, whereas TradeStation bills from $0.50 per options contract despite $0 base commissions on stocks, ETFs and options. TradeStation, however, opens futures that Moomoo's card lacks: $1.50 per contract per side and micro futures at $0.50 — plus the embedded EasyLanguage strategy automation language and a history going back to 1982. Moomoo answers with crypto, multi-currency support, an AI assistant, access to Hong Kong, Singapore and Japan markets and an audience of 29+ million users.",
  verdict="Moomoo fits the trader minimizing US options costs ($0 per contract) who also wants crypto, multi-currency support and AI assistance in the app. TradeStation fits the one trading futures at $1.50 per contract per side (micro at $0.50) and automating strategies in EasyLanguage.",
  keyDifferences=[
   "Options: Moomoo charges $0 per US options contract for residents; TradeStation bills from $0.50 per contract",
   "Futures: TradeStation charges $1.50 per contract per side and $0.50 micro futures; Moomoo lists no futures",
   "Features: Moomoo adds crypto, multi-currency support and an AI assistant; TradeStation's card has none",
   "Automation: TradeStation embeds EasyLanguage; Moomoo claims no strategy language",
  ],
  pickAIf="saving on US options ($0 per contract), crypto and AI tools matter more to you than futures",
  pickBIf="you need futures at $1.50 per contract, $0.50 micro futures and EasyLanguage automation"),
 "saxo|tradestation": dict(
  why="TradeStation's base commissions are $0 on stocks, ETFs and options — with options starting at $0.50 per contract, futures at $1.50 per side, micro futures $0.50 and stocks $0.01 per share (a $1 minimum) — while Saxo segments clients into Classic (no minimum deposit), Platinum (from 200,000) and VIP (about one million), takes custody of up to 0.15% per year and prices commissions by tier. Coverage favors Saxo — over 70,000 instruments, multi-currency support and a 4.47 App Store rating, where TradeStation's card names none. TradeStation answers with the embedded EasyLanguage strategy automation language that Saxo's card lacks.",
  verdict="Saxo suits the wealthy investor or active trader who needs a wide instrument choice, multi-currency support and premium-grade analytics. TradeStation suits the active trader focused on US options and futures who automates strategies in EasyLanguage and accepts paying from $0.50 per options contract.",
  keyDifferences=[
   "Tariffs: TradeStation has $0 base commissions on stocks, ETFs and options (options from $0.50, futures $1.50 per side); Saxo prices by tier plus a 0.15/0.12/0.09% annual custody fee",
   "Thresholds: Saxo's Platinum starts at 200,000 EUR and VIP at about 1,000,000 EUR; TradeStation's card names no minimums",
   "Instruments: Saxo lists 70,000+; TradeStation covers stocks, ETFs, options and futures",
   "Automation: TradeStation embeds EasyLanguage; Saxo claims no strategy language",
  ],
  pickAIf="you have substantial capital and need 70,000+ instruments, multi-currency support and premium-tier analytics",
  pickBIf="you trade US options and futures and automate strategies in EasyLanguage"),
}

# ------------------------------------------------- Manager license wording (finding 4)
MANAGER_FIXES = [
 ("while Manager is open source (FSL-1.1-Apache-2.0 server code on GitHub) and runs on Windows, macOS, Linux and the web",
  "while Manager distributes its server code as source-available rather than OSI open source (FSL-1.1-Apache-2.0, repository on GitHub) and runs on Windows, macOS, Linux and the web"),
 ("Manager is open source (server code under FSL-1.1-Apache-2.0); TallyPrime is proprietary",
  "Manager's server code is source-available (FSL-1.1-Apache-2.0), not an OSI open-source license; TallyPrime is proprietary"),
 ("Both apps cost nothing and are open source, yet",
  "Both apps cost nothing and publish their source code, yet"),
 ("a free self-hosted server (FSL-1.1-Apache-2.0 source on GitHub)",
  "a free self-hosted server whose code is source-available under FSL-1.1-Apache-2.0 (on GitHub)"),
]


def strip_prefix(text: str, slug: str, field: str, where: str) -> str:
    m = re.match(r"^Choose (.+?) if (.*)$", text, re.S)
    if not m:
        return text
    who, rest = m.group(1).strip(), m.group(2).strip()
    card = names[slug]
    ok = who.lower() == card.lower() or card.lower().startswith(who.lower()) or who.lower() in card.lower()
    if not ok:
        print(f"  !! {where}.{field}: name '{who}' != card '{card}' — left as is")
        return text
    w0 = rest.split()[0] if rest.split() else ""
    if w0 in COMMON_FIRST or (w0 and w0[0].islower()):
        rest = rest[0].lower() + rest[1:]
    return rest


changed_fields = 0
translated = 0
for f in sorted(TEXTS.glob("*.json")):
    pkg = json.load(open(f, encoding="utf-8"))
    top = pkg["top"]
    raw_tr = T.get(top, {})
    for t in pkg["texts"]:
        key = f"{t['a']}|{t['b']}"
        where = f"{top}:{key}"
        if key in raw_tr:
            before = json.dumps(t, ensure_ascii=False, sort_keys=True)
            t.update(raw_tr[key])
            if json.dumps(t, ensure_ascii=False, sort_keys=True) != before:
                translated += 1
            continue
        for side, slug in (("pickAIf", t["a"]), ("pickBIf", t["b"])):
            new = strip_prefix(t[side], slug, side, where)
            if new != t[side]:
                t[side] = new
                changed_fields += 1
    text = json.dumps(pkg, ensure_ascii=False, indent=2) + "\n"
    f.write_text(text, encoding="utf-8")

print(f"pick-if prefixes stripped: {changed_fields}")
print(f"texts translated to English: {translated}")

# Manager license wording (after translations; the offline-business package is English)
f = TEXTS / "top-offline-business-accounting.json"
pkg = json.load(open(f, encoding="utf-8"))
applied = 0
for t in pkg["texts"]:
    blob = json.dumps(t, ensure_ascii=False)
    nb = blob
    for old, new in MANAGER_FIXES:
        if old in nb:
            nb = nb.replace(old, new)
            applied += 1
    if nb != blob:
        t.clear()
        t.update(json.loads(nb))
f.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"manager license wording fixes applied: {applied}/4")

# ------------------------------------------------------------ pre-validation
groups = json.load(open(ROOT / "data-site" / "compare-groups.json", encoding="utf-8"))
ngrams = {}
probs = []
n_texts = 0
for g in groups:
    pkg = json.load(open(TEXTS / f"{g['top']}.json", encoding="utf-8"))
    for t in pkg["texts"]:
        n_texts += 1
        k = "|".join(sorted((t["a"], t["b"])))
        if len(t["why"].strip()) < 140: probs.append(f"why<140 {k}")
        if len(t["verdict"].strip()) < 80: probs.append(f"verdict<80 {k}")
        kd = t["keyDifferences"]
        if not (2 <= len(kd) <= 4) or any(len(str(x).strip()) < 25 for x in kd):
            probs.append(f"bad keyDifferences {k}")
        for fld in ("pickAIf", "pickBIf"):
            if len(t[fld].strip()) < 30: probs.append(f"{fld}<30 {k}")
            if re.match(r"^Choose ", t[fld]): probs.append(f"{fld} still has Choose-prefix {k}")
        if re.search(r"[\u0400-\u04FF]", json.dumps(t, ensure_ascii=False)):
            probs.append(f"cyrillic left in {k}")
        words = f"{t['why']} {t['verdict']}".lower()
        toks = re.findall(r"[a-z0-9']+", words)
        for i in range(len(toks) - 11):
            gram = " ".join(toks[i:i + 12])
            ngrams.setdefault(gram, set()).add(k)
dups = {gr: ks for gr, ks in ngrams.items() if len(ks) > 1}
print(f"packages pre-validated: {n_texts} texts, structural problems: {len(probs)}")
for p in probs[:20]: print("  PROBLEM:", p)
print(f"12-gram template collisions: {len(dups)}")
for gr, ks in list(dups.items())[:15]: print(f"  DUP {ks}: «…{gr}…»")
sys.exit(1 if (probs or dups) else 0)
