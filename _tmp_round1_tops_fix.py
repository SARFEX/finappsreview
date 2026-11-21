# -*- coding: utf-8 -*-
# Round-1 tops fix: add apps fact-blocks for ALL order slugs in data-site/tops-content/*.json.
# Top3 blocks (whyHere >= 50) are copied verbatim into apps; positions 4+ are authored from
# data-site/digest/*.json card data. order/top3.slugs/criteria are NOT modified.
import json, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, 'data-site', 'tops-content')

# New fact-blocks for positions 4+ (and order slugs outside top3), grounded in
# data-site/digest/*.json cards + each package's `why` context.
NEW_BLOCKS = {
 ('top-best-ai-finance-assistants', 'fina'): {
  'whyHere': "Fina takes position four as the most modular AI workspace of the five: a web-only tracker from Fina Labs (Austin, Texas) that the catalog describes as 'Notion for finance' — customizable categories and blocks, templates, and an AI assistant applied to categorization and analysis rather than to a fixed interface. Manual entry is free, and the AI works on a structure the user builds themselves; bank connections move to the paid tiers, Premium at ~$12/month or $99/year and Business at ~$25/month or $240/year. It ranks below the top three because the AI has no store-rated verdict to lean on — the catalog lists no App Store or Google Play rating for it — and the last recorded release year is 2025.",
  'strengths': [
   "Modular build-your-own structure — customizable categories and blocks with templates — with an AI assistant used for categorization and analysis",
   "Manual entry is free, with bank connections on the paid tiers: Premium ~$12/month or $99/year, Business ~$25/month or $240/year",
   "Covers budgets, income and expense tracking, multi-currency and cash-flow projection alongside the AI features",
  ],
  'lacked': "There is no mobile app — the card lists web as the only platform — and no store ratings at all, so the AI's real-world record is unverifiable from the catalog; goals tracking and shared access are also absent from the feature list. The catalog's latest recorded release year is 2025.",
 },
 ('top-best-ai-finance-assistants', 'kebo'): {
  'whyHere': "Kebo closes the top as the open-source pick with a regional focus: an Apache-2.0 app for Latin America that keeps cash, card and bank accounts in one register, builds budgets with real-time progress, and explains spending through its KeboWise AI rather than just charting it. The interface runs in Spanish, English and Portuguese, the free download covers the core, and Kebo Plus costs €3.99/month or €34.99/year (App Store, Spain) with 7 days free — the catalog also records regional pricing, e.g. about 14,500 COP/month in Colombia. It ranks last because the AI is an explainer on top of a mobile budgeting app, not an assistant that plans money, and the 4.6 App Store rating comes with no rating count attached.",
  'strengths': [
   "Open source under Apache-2.0, with a Latin America focus: all accounts — cash, cards, bank — in one register and budgets with real-time progress",
   "KeboWise AI explains your spending; interface in Spanish, English and Portuguese on iOS and Android",
   "Free download with Kebo Plus at €3.99/month or €34.99/year and 7 days free; regional prices apply (e.g. ~14,500 COP/month in Colombia)",
  ],
  'lacked': "The AI explains spending instead of planning it — there is no net worth, investment tracking or goals feature on the card — and the 4.6 App Store verdict has no published rating count; the catalog records no Google Play rating either.",
 },
 ('top-best-corporate-finance-tools', 'sage-intacct'): {
  'whyHere': "Sage Intacct holds position four as the midsize specialist of the category: a cloud financial management system built around a multidimensional general ledger with AP/AR, contract management and multi-entity consolidations, aimed at midsize companies and nonprofits. Its feature set clears the same accounting-suite bar as the top three — financial statements, budgeting, multi-currency, cash-flow projection, tax estimates and bank reconciliation are all on the card — and four releases a year bring AP and month-end close automation. It ranks below the podium on verifiability: pricing starts at about $400/month for the basic Financials module per catalog data, with the modular total quoted on request (typically $15,000–$50,000+/year), and these figures follow catalog records rather than a site-verified price page.",
  'strengths': [
   "Multidimensional general ledger with AP/AR, contract management and multi-entity consolidations for midsize companies and nonprofits",
   "Clears the full accounting-suite bar: financial statements, budgeting, multi-currency, cash-flow projection, tax estimates and bank reconciliation",
   "Four releases a year, adding AP automation and month-end close automation",
  ],
  'lacked': "Pricing is only partly public — about $400/month for the basic Financials module per catalog data, with the modular total on request (typically $15,000–$50,000+/year) — and these figures were not site-verified for this page. The card lists no store ratings, and the product is web-only.",
 },
 ('top-best-corporate-finance-tools', 'ifs-cloud'): {
  'whyHere': "IFS Cloud takes position five as the finance core inside a wider operational platform: IFS's composable cloud system combines ERP with service management, asset management and projects, which makes it the pick for project-driven, manufacturing and service organizations rather than for pure finance teams. The finance core itself carries the same accounting-suite features as the rest of the top — financial statements, budgeting, multi-currency, cash-flow projection, tax estimates, bank reconciliation — plus time tracking. It ranks last on cost transparency: the subscription is quoted on request, with third-party estimates around $500/user/month and implementations from $25,000 to $500,000+, and the platform launched in 2021, so it is the youngest of the five.",
  'strengths': [
   "ERP, service management, asset management and projects in one composable cloud platform, with the finance core inside — built for project-driven, manufacturing and service organizations",
   "The finance core carries the full suite: financial statements, budgeting, multi-currency, cash-flow projection, tax estimates and bank reconciliation, plus time tracking",
   "Quarterly release cycle with AI features since the 2021 launch",
  ],
  'lacked': "There is no published price list — the subscription is quoted on request, and the ~$500/user/month figure and $25,000–$500,000+ implementation ranges are third-party estimates, not vendor figures. The product is web-only and carries no store ratings.",
 },
 ('top-best-credit-score-apps', 'totallymoney'): {
  'whyHere': "TotallyMoney holds position four as the free UK counterpart to ClearScore: a credit scoring service built on TransUnion data that shows a 'live' score, the full report and change notifications at no charge, financed the same way — by lender commissions as an FCA-authorised broker — with credit product matching tailored to the user's profile. It is the best-evidenced entry of the tail: 4.8 stars on the App Store across about 8,600 ratings with 4.6 on Google Play, on web plus iOS and Android apps. It ranks below the podium because it covers one bureau — TransUnion — where the US picks watch bureau feeds across the board, and the catalog card records no features beyond creditScore.",
  'strengths': [
   "Free 'live' score, full report and change notifications on TransUnion data — no payment for the core service",
   "FCA-authorised broker financed by lender commissions, with credit product matching tailored to the profile",
   "The best-evidenced verdict of the tail: 4.8 App Store across ~8,600 ratings, 4.6 on Google Play",
  ],
  'lacked': "Coverage is single-bureau (TransUnion) and UK-only, and the catalog card lists no features beyond creditScore — no budgeting, no identity protection and no alerts beyond change notifications.",
 },
 ('top-best-credit-score-apps', 'checkmyfile'): {
  'whyHere': "checkmyfile takes position five as the multi-bureau depth pick of the UK entries: it combines credit data from Experian, Equifax and TransUnion into one detailed report that the catalog calls the most comprehensive in the UK, with support from a team of credit analysts. The price model is a 30-day free trial and then £14.99/month, cancellable anytime, and the product is web-only. It ranks below TotallyMoney because the multi-bureau report sits behind a subscription rather than a free tier, and below the top three because its role is the periodic deep report rather than day-to-day score watching.",
  'strengths': [
   "One detailed report combining Experian, Equifax and TransUnion — the most comprehensive UK credit data per the catalog",
   "30 days free, then £14.99/month with cancellation anytime",
   "Support from a team of credit analysts",
  ],
  'lacked': "The report is subscription-only after the trial — there is no permanent free tier — the service is web-only with no apps on record, and it covers the UK market only.",
 },
 ('top-best-credit-score-apps', 'identity-guard'): {
  'whyHere': "Identity Guard holds position six as the protection suite with three-bureau monitoring: it watches credit reports from all three US bureaus alongside bank accounts, the dark web and data breaches, includes insurance coverage of up to $1 million, and belongs to the Aura ecosystem — the vendor already ranked second here. Pricing runs in three tiers, Value, Total and Ultra, at $8.99, $19.99 and $29.99 a month for individuals and $14.99, $24.99 and $39.99 for families, with annualized discounts (Family Value $7.50/month, Family Ultra $25.00/month) and a 60-day money-back guarantee on annual plans. It ranks below the dedicated score services because credit monitoring is one module of a protection bundle, and the store record is mixed: 4.2 on the App Store against 3.1 on Google Play.",
  'strengths': [
   "Three-bureau credit report monitoring bundled with bank account, dark web and data-breach watch, plus insurance coverage of up to $1 million",
   "Part of the Aura ecosystem; individual tiers $8.99/$19.99/$29.99 per month, family tiers $14.99/$24.99/$39.99, with annualized discounts",
   "60-day money-back guarantee on annual plans",
  ],
  'lacked': "The credit score is one module of a protection bundle rather than the product's core job, the verdict base is mixed — 4.2 App Store against 3.1 Google Play with no rating counts on record — and the catalog card lists no features beyond creditScore.",
 },
 ('top-best-credit-score-apps', 'identityforce'): {
  'whyHere': "IdentityForce takes position seven as the premium monitoring suite: dark web, medical records and transaction monitoring, identity restoration services, and — in the UltraSecure+Credit plan — three-bureau credit monitoring with quarterly scores. The pricing on record is UltraSecure at about $19.90/month ($199.90/year), UltraSecure+Credit at roughly $5/month more, and a family plan at about $249.90/year, with promotional rates possible. Since 2021 it has belonged to TransUnion through the $638 million Sontiq acquisition — not to Discover, as is sometimes stated. It ranks below Identity Guard because the credit component is an add-on to a protection suite and the catalog records no store ratings for its iOS and Android apps.",
  'strengths': [
   "Three-bureau credit monitoring with quarterly scores in the UltraSecure+Credit plan, on top of dark web, medical records and transaction monitoring",
   "Identity restoration services included; family plan at about $249.90/year",
   "Owned by TransUnion since 2021 (the $638 million Sontiq acquisition) — not by Discover, as is sometimes stated",
  ],
  'lacked': "The credit component is a paid add-on to the protection suite, the ~$19.90/month and +$5/month figures are catalog-recorded with promotional rates flagged as possible, and the catalog lists no store ratings for the iOS and Android apps.",
 },
 ('top-best-credit-score-apps', 'meineschufa'): {
  'whyHere': "meineSCHUFA closes the top as the bureau's own app: the official German SCHUFA application for accessing your stored data and credit score, free to install on iOS and Android. The free part covers the stored data; the current everyday SCORE and additional services sit in the paid meineSCHUFA packages (kompakt/plus) priced at meineschufa.de, and the developer is gradually moving services into the new free SCHUFA-Account. It ranks last because the score itself is behind a subscription and the product serves the German market only, with no store ratings on record in the catalog.",
  'strengths': [
   "The official app of the German credit bureau SCHUFA — direct access to your stored data and credit score",
   "Free application on iOS and Android, with the developer moving services to the new free SCHUFA-Account",
  ],
  'lacked': "The up-to-date everyday SCORE sits in paid meineSCHUFA packages (kompakt/plus), the product covers the German market only, and the catalog records no App Store or Google Play ratings for it.",
 },
 ('top-best-investment-tracking-apps', 'yahoo-finance'): {
  'whyHere': "Yahoo Finance holds position four as the scale pick of the tail: a free market data portal — quotes for stocks, ETFs, currencies and cryptocurrencies, financial news and the My Portfolio personal tracker — whose verdict base dwarfs the rest of the top at 4.75 stars on the App Store across some 244,000 ratings, with 4.6 on Google Play. Portfolio tracking and analytics sit on the free tier alongside crypto support, with ads as the price, and the paid Yahoo Finance Plus ladder runs Bronze $9.95/month or $95.40/year, Silver $24.95/month or $239.40/year, Gold $49.95/month or $479.40/year (US prices as of November 1, 2026). It ranks below the podium because tracking is a module of a media portal rather than the product's core job, and the Plus tiers buy research and tools rather than deeper return math.",
  'strengths': [
   "The largest verdict base in this top: 4.75 App Store across ~244,000 ratings, 4.6 on Google Play",
   "My Portfolio tracker with portfolio analytics and crypto support on the free tier (ad-supported), on web, iOS, iPadOS and Android",
   "Yahoo Finance Plus tiers are priced publicly: Bronze $9.95/month or $95.40/year, Silver $24.95/$239.40, Gold $49.95/$479.40 (US, as of 11/01/2026)",
  ],
  'lacked': "Portfolio tracking is one module of a market-data portal — the paid Plus tiers add research and tools, not deeper return attribution like Sharesight's cash-flow-based math — and the free tier carries ads.",
 },
 ('top-best-investment-tracking-apps', 'investing-com'): {
  'whyHere': "Investing.com takes position five as the breadth pick: a global market data portal with quotes on more than 180,000 instruments, news, an economic calendar, screeners and technical analysis, plus personal portfolios and watchlists for active retail investors. The tracker layer is free (with ads) and includes crypto support; the InvestingPro subscription — Pro and Pro+ tiers, with promos from about $9/month — adds the analytical layer, with current prices published at investing.com/pro/pricing. The catalog records a 4.5 Google Play rating but no rating count and no App Store figure, which keeps it below Yahoo Finance on evidence.",
  'strengths': [
   "Quotes on 180,000+ instruments plus an economic calendar, screeners and technical analysis alongside portfolio and watchlist tracking",
   "Crypto support on the free tracker layer (ad-supported), on web, iOS and Android",
   "InvestingPro tiers priced publicly on investing.com/pro/pricing, with promos from ~$9/month",
  ],
  'lacked': "The store record is thin — a 4.5 Google Play rating with no count and no App Store figure on record — and portfolio analytics ride on a portal built around market data rather than a dedicated tracker.",
 },
 ('top-best-investment-tracking-apps', 'stockanalysis-com'): {
  'whyHere': "StockAnalysis.com holds position six as the neutrality pick: an independent website with free data on more than 150,000 stocks and funds worldwide — a screener, charts, financial statements and a portfolio tracker — that stresses it does not promote individual stocks. The paid ladder is small and public: Pro at $9.99/month or $79/year and Unlimited at $16.58/month billed annually (about $199/year), and it is the best-rated entry of the tail at 4.9 stars on the App Store across some 8,300 ratings and 4.9 on Google Play. It ranks below the portals because its tracker is simpler — the card lists no crypto support — and the free site carries the weight of the product.",
  'strengths': [
   "Free data on 150,000+ stocks and funds worldwide: screener, charts, financial statements and a portfolio tracker",
   "The best store verdict of the tail: 4.9 on the App Store across ~8,300 ratings and 4.9 on Google Play",
   "Small, publicly priced paid ladder: Pro $9.99/month or $79/year; Unlimited $16.58/month billed annually (~$199/year)",
  ],
  'lacked': "The card lists no crypto support, the portfolio tracker is web-first with simpler analytics than the podium's dedicated trackers, and the neutrality pitch means no proprietary research layer.",
 },
 ('top-best-investment-tracking-apps', 'seeking-alpha'): {
  'whyHere': "Seeking Alpha takes position seven as the research-led entry: articles from independent authors and analysts, quantitative Quant Ratings, dividend data and earnings call transcripts, with portfolio analytics attached for retail investors who do their own fundamental analysis. The free tier limits articles; Premium is $299/year (promotional offers run about $239–269), the Pro tier about $2,400/year, and the Premium + Alpha Picks bundle is $629 for the first year on promo. It ranks below the free portals because the tracker itself is not the product — research is — and the pricing ladder is the steepest of the freemium tail.",
  'strengths': [
   "Quant Ratings, dividend data and earnings call transcripts next to portfolio analytics — research is the core product",
   "Free tier with article limits, Premium at $299/year (promos ~$239–269), Pro ~$2,400/year, Premium + Alpha Picks $629 first-year promo",
   "Covers investmentTracking and portfolioAnalytics on web, iOS and Android",
  ],
  'lacked': "The portfolio tracker is an attachment to a research subscription, the paid tiers are the steepest of the tail, and the catalog records no store ratings at all for its apps.",
 },
 ('top-best-investment-tracking-apps', 'snowball-analytics'): {
  'whyHere': "Snowball Analytics closes the top as the dividend-and-FIRE specialist: a web platform with mobile apps that connects broker accounts, computes real returns (TWR/MWR), forecasts dividend income and offers rebalancing tools, aimed at long-term retail investors including FIRE adherents. Pricing is fully published — Free $0, Starter $79.99/year or $7.99/month, Investor $149.99/year or $14.99/month, Expert $249.99/year or $24.99/month, with a 14-day trial that needs no card — and the verdict is 4.8 stars on the App Store across about 7,100 ratings, with 4.8 on Google Play. It ranks last of the eight because the free tier is narrower than the portals' free layers and its feature set, while covering goals and cash-flow projection, centers on one investor niche.",
  'strengths': [
   "Real-return math (TWR/MWR), dividend income forecasting and rebalancing on connected broker accounts",
   "Fully published pricing: Free $0; Starter $79.99/year, Investor $149.99/year, Expert $249.99/year — 14-day trial without a card",
   "4.8 stars on the App Store across ~7,100 ratings and 4.8 on Google Play; goals and cash-flow projection included",
  ],
  'lacked': "The product serves one niche — long-term dividend and FIRE investors — the free tier is narrower than the free portals above, and there is no proprietary research or news layer.",
 },
 ('top-best-payment-apps', 'skrill'): {
  'whyHere': "Skrill holds position four as the international wallet of the ranking: Paysafe's digital wallet for online payments and transfers — known around betting, gaming and trading — founded in London in 2001 as Moneybookers and rebranded to Skrill in 2013. The wallet itself is free, with a published fee schedule around the edges: crypto transactions at 1.50% (1.30% for VIP Gold/Diamond), withdrawals to an external crypto wallet at 2%, and transfers to bank or wallet in 40+ countries without commission. The verdict base is the second largest here — 4.52 on the App Store across about 238,000 ratings, with 4.5 on Google Play — and it ranks below the podium because its everyday reach is online-payment-centric rather than general-purpose P2P.",
  'strengths': [
   "International wallet from Paysafe with dozens of currencies and in-wallet cryptocurrency purchases",
   "Free transfers to bank or wallet in 40+ countries; crypto transactions at 1.50% (1.30% for VIP Gold/Diamond), external crypto withdrawal at 2%",
   "Second-largest verdict base of the top: 4.52 App Store across ~238,000 ratings, 4.5 on Google Play",
  ],
  'lacked': "The fee schedule concentrates on crypto and cross-border edges rather than a general-purpose free core, and the product's reputation sits with online payments — betting, gaming, trading — rather than everyday P2P splits.",
 },
 ('top-best-payment-apps', 'chipper-cash'): {
  'whyHere': "Chipper Cash closes the top as the regional specialist: an African fintech platform with free local P2P transfers and cross-border payments between African countries, the US and the UK, operating in Ghana, Nigeria, Rwanda, Tanzania, Uganda and other markets, with more than 7 million users claimed. Local P2P is free; commissions on cross-border corridors and additional services depend on the country, which is the honest limit of its published pricing. The verdict on record is 4.33 stars across about 14,614 App Store ratings — the smallest of the top — and there is no Google Play rating recorded, which keeps it fifth.",
  'strengths': [
   "Free local P2P transfers with cross-border payments between African countries, the US and the UK",
   "Operates across Ghana, Nigeria, Rwanda, Tanzania, Uganda and other markets; more than 7 million users claimed",
   "Available on iOS and Android with the free core covering everyday transfers",
  ],
  'lacked': "Cross-border and add-on fees vary by country and are not published as a single schedule, the claimed 7 million users are the company's own figure, and the verdict is the smallest of the top — 4.33 across ~14,614 App Store ratings, with no Google Play rating recorded.",
 },
 ('top-corporate-spend-management', 'bakuraku'): {
  'whyHere': "Bakuraku keeps the fourth slot as the strictest catalog match in the tail: a Japanese corporate expense management platform from LayerX where invoice intake runs through AI-OCR, and expense reimbursements, approvals, corporate cards and invoice issuance sit in the same system — the spendManagement feature this top filters on is on its card. The company claims more than 20,000 organizations, and it is the only tail candidate with a store rating on record: 4.3 on the App Store across 2,569 ratings. Pricing is by consultation — the basic invoice-receipt plan covers up to 100 received documents a month with no user limits, and some functions are charged per document — and these facts follow catalog data, not a site-verified price page.",
  'strengths': [
   "AI-OCR invoice intake with reimbursements, approvals, corporate cards and invoice issuance in one platform",
   "Carries the spendManagement feature this top filters on; claims more than 20,000 organizations",
   "The only tail candidate with a store rating on record: 4.3 on the App Store across 2,569 ratings",
  ],
  'lacked': "Pricing is quote-only — the basic plan's 100 invoices/month cap and per-document charges come from catalog data, not a verified price page — and the product is built for the Japanese market, with no Google Play rating recorded.",
 },
 ('top-corporate-spend-management', 'onbalance'): {
  'whyHere': "onbalance stays deliberately at position five as the free, fully offline reference point under a subscription-heavy list: a mobile app for private finance tracking and cash-flow planning built for solopreneurs and small business owners, with transactions entered manually, offline mode, multi-currency support including crypto, and cash-flow projection — with no bank integrations at all. It costs nothing: free on the App Store with no in-app purchases, price 0 on Google Play, and the site's JSON-LD lists offer price '0' USD. Data protection is by design — end-to-end encryption, never shared with third parties — and it runs on iOS/iPadOS and Android.",
  'strengths': [
   "Completely free — App Store 'Free, no In-App Purchases', Google Play price 0 — with no advertising",
   "Manual, offline-first business cash-flow tracking with multi-currency and crypto support plus cash-flow projection",
   "End-to-end encryption with data never shared with third parties; iOS/iPadOS and Android",
  ],
  'lacked': "There are no bank integrations — every transaction is typed by hand — the spendManagement feature this top filters on is absent from its card, and the catalog records no store ratings for it.",
 },
 ('top-crypto-tax-services', 'tokentax'): {
  'whyHere': "TokenTax holds position four as the full-service pick of the filing services: it imports data from more than 100 exchanges, wallets and blockchains, calculates tax liability and produces CPA-ready Form 8949 and Schedule D output, and stands out for end-to-end service — the top tiers include return preparation and filing by professional accountants. DeFi transactions are supported. The per-tax-year ladder is published: Basic $49, Premium $199, Pro $1,999 and VIP at about $3,499 with full specialist support. It ranks below the podium because the leaders offer a free self-serve start while TokenTax has no free tier — the entry point is $49.",
  'strengths': [
   "End-to-end filing: the top tiers include return preparation and filing by professional accountants, not just software",
   "Imports from 100+ exchanges, wallets and blockchains; CPA-ready Form 8949 and Schedule D; DeFi supported",
   "Published per-tax-year prices: Basic $49, Premium $199, Pro $1,999, VIP ~$3,499 with a tax specialist",
  ],
  'lacked': "There is no free tier — the ladder starts at $49 — the product is web-only with no store ratings on record, and the VIP tier's specialist support is priced beyond most retail filers.",
 },
 ('top-crypto-tax-services', 'zenledger'): {
  'whyHere': "ZenLedger takes position five as the accountant-friendly middle option: it aggregates data from 400+ exchanges, thousands of tokens and DeFi protocols, computes cost basis and prepares tax reports, with DeFi and NFT accounting and tax-loss harvesting, and return filing through the partner platform april. A free plan sits at the entry, DIY plans for the tax year run from about $49–69 to about $399 according to third-party reviews — the exact current prices are not published on the vendor's site — and plans with preparation by a specialist are on request. Accountants get a separate Tax Pro Suite. It ranks below TokenTax because its price list is not first-party published.",
  'strengths': [
   "Aggregates 400+ exchanges, thousands of tokens and DeFi protocols; DeFi and NFT accounting plus tax-loss harvesting",
   "Free plan at the entry, with return filing through the partner platform april",
   "A separate Tax Pro Suite for accountants",
  ],
  'lacked': "The exact DIY prices are not published on the vendor's site — the ~$49–69 to ~$399 range rests on third-party reviews — and specialist-preparation plans are quote-only; the catalog records no store ratings.",
 },
 ('top-crypto-tax-services', 'koinx'): {
  'whyHere': "KoinX holds position six as the India-rules specialist: an Indian crypto tax platform that generates reports under Indian rules with an option for assisted ITR filing by an expert, supporting 800+ exchanges, DeFi and NFTs, and serving users from more than 100 countries. Basic functionality is free; tax reports start from about ₹115, assisted ITR filing runs up to about ₹4,250, and processing 5,000 transactions costs about ₹6,097, with global rates priced separately. It ranks below ZenLedger because its pricing center of gravity is the Indian market, with the global rate card a separate track.",
  'strengths': [
   "Reports under Indian rules with assisted ITR filing by an expert; 800+ exchanges, DeFi and NFTs supported",
   "Free basic functionality; tax reports from ~₹115, assisted ITR up to ~₹4,250, ~₹6,097 for 5,000 transactions",
   "Serves users from 100+ countries with global rates available separately",
  ],
  'lacked': "The pricing is India-first — rupee figures with global rates on a separate track — and the catalog records no store ratings; the card's investment tracking and portfolio analytics do not replace the dedicated trackers ranked elsewhere.",
 },
 ('top-crypto-tax-services', 'kryptos'): {
  'whyHere': "Kryptos takes position seven as the wide-coverage calculator: a crypto tax and portfolio platform with DeFi, staking and NFT support that operates in more than 35 countries, with dedicated tooling for India, the US and Europe, and positions itself beyond taxes as a 'data layer' for crypto finance with an API. The free tier covers up to 100 transactions per tax year; paid plans start from $39 per tax year, with additional charges for NFT/DeFi and integrations — the exact price levels are not posted on the site. It ranks below KoinX because the published pricing stops at the entry level and the card lists no assisted-filing service.",
  'strengths': [
   "DeFi, staking and NFT support with tax calculation and portfolio tracking in one platform",
   "Operates in 35+ countries with dedicated tooling for India, the US and Europe; API positioning as a crypto 'data layer'",
   "Free up to 100 transactions per tax year; paid plans from $39 per tax year",
  ],
  'lacked': "Exact paid price levels are not posted on the site, NFT/DeFi coverage and integrations cost extra, and there is no store rating record in the catalog despite iOS and Android apps.",
 },
 ('top-crypto-tax-services', 'waltio'): {
  'whyHere': "Waltio holds position eight as the France-and-Europe rules pick: a French crypto tax calculation and portfolio tracking service built around the rules of France and other European countries, connecting to more than 700 exchanges, wallets and blockchains including DeFi and staking, with more than 150,000 users claimed. The model is free-start, pay-when-you-download: tax reports are paid at download and the price depends on transaction volume — per reviews, from €39 to €999/year. Where a vendor publishes no price list, figures come from catalog data and third-party reviews and are attributed accordingly; that is the case here, and it costs Waltio a place above Recap, whose price list is first-party.",
  'strengths': [
   "Built around French and other European tax rules; connects 700+ exchanges, wallets and blockchains including DeFi and staking",
   "Free start — payment only when downloading tax reports, priced by transaction volume",
   "Claims more than 150,000 users",
  ],
  'lacked': "The vendor publishes no price list — the €39–€999/year range rests on reviews and catalog data — and the catalog records no store ratings, despite an Android app.",
 },
 ('top-crypto-tax-services', 'recap'): {
  'whyHere': "Recap takes position nine as the privacy-engineered UK pick: a crypto tax calculator and portfolio tracker built around HMRC compliance that encrypts data client-side — zero-knowledge, on the user's device, with only the user holding the keys — and produces reports ready for Self Assessment filing (SA108). The ladder is first-party published: free start with calculators but no tax report, Basic £119/year, Pro £219/year and Company £349/year excluding VAT, with a 30-day refund on the annual fee. It ranks below Waltio on connection breadth and below the leaders because its focus is one jurisdiction.",
  'strengths': [
   "Client-side zero-knowledge encryption: data is encrypted on the user's device and only the user holds the keys",
   "HMRC compliance focus with Self Assessment-ready reports (SA108)",
   "First-party published prices: Basic £119/year, Pro £219/year, Company £349/year ex VAT, 30-day refund",
  ],
  'lacked': "The free start includes calculators but no tax report, the product is web-only and UK-focused, and the catalog records no store ratings or integration count.",
 },
 ('top-crypto-tax-services', 'turbotax'): {
  'whyHere': "TurboTax closes the top as the mainstream filing suite rather than a crypto-native service: the most popular US software for DIY preparation and e-filing of federal and state returns, with a step-by-step interview, document import and tiers from the Free Edition to plans with a live expert, owned by Intuit. Crypto support is on the card, which is what admits it here alongside taxFiling and taxEstimates; prices vary by season — Free Edition $0, Deluxe about $79–99 plus about $54–64 per state, Premier about $105–115, Premium/Self-Employed about $129, desktop boxes from about $84 to $194, and Full Service from about $200. It ranks last because crypto sits inside a general tax product, not a dedicated calculation engine, and the Google Play verdict is the lowest of the top at 3.9 across some 322,000 ratings.",
  'strengths': [
   "The most popular US DIY tax software: step-by-step interview, document import and e-filing of federal and state returns",
   "Free Edition $0 with tiers up to live-expert help; crypto support on the feature card",
   "Runs across web, iOS, Android, Windows and macOS, backed by Intuit",
  ],
  'lacked': "Crypto is one input of a general tax suite rather than a dedicated calculation engine, seasonal pricing makes the ladder move, and the recorded verdict is the lowest here — 3.9 on Google Play across ~322,000 ratings, with no App Store figure on record.",
 },
 ('top-free-budgeting-with-goals', 'banzai'): {
  'whyHere': "Banzai holds position four as the classroom-scale pick of the free list: a financial literacy game platform for grades 3–12 where students work through real-life scenarios — budgeting, saving, debt, credit — in interactive games, and teachers get auto-grading, printable workbooks and state-standards-aligned materials. It is genuinely free: costs are covered by sponsoring local banks and credit unions, not by users or ads, and budgeting, expense tracking and goals are all on the feature card, which is exactly this top's criteria. It ranks below the podium because it is an educational simulation rather than a household money tool — there is no ledger of your own transactions.",
  'strengths': [
   "Free for teachers and students — funded by sponsoring banks and credit unions, not ads or upsells",
   "Covers this top's criteria on the card: budgeting, expense tracking and goals, inside real-life game scenarios",
   "Teacher tooling: auto-grading, printable workbooks and state-standards-aligned materials",
  ],
  'lacked': "It is a literacy simulation for grades 3–12, not a personal ledger — no real transactions of your own, web-only, and the catalog records no store ratings.",
 },
 ('top-free-budgeting-with-goals', 'futuresmart'): {
  'whyHere': "FutureSmart takes position five as the MassMutual-backed program: a free financial education program for middle and high school students from the MassMutual Foundation in partnership with EVERFI, built around an interactive game that simulates real-life financial decisions. Completely free for schools and students, it has reached more than 6 million students across all 50 US states and Puerto Rico since 2015. The card carries budgeting and goals — this top's two core criteria — but no expense tracking, which is why it sits below Banzai on criteria coverage.",
  'strengths': [
   "Completely free for schools and students, sponsored by the MassMutual Foundation with EVERFI",
   "Interactive game simulating real-life financial decisions; more than 6 million students reached since 2015 across all 50 US states and Puerto Rico",
   "Budgeting and goals on the feature card, inside a web app schools can run without cost",
  ],
  'lacked': "The feature card has no expense tracking, the reach numbers are the program's own, and it is an education product for schools rather than a household tracker — the catalog records no store ratings.",
 },
 ('top-free-budgeting-with-goals', 'mydoh'): {
  'whyHere': "Mydoh holds position six as the family-money entry: a Canadian app and smart card for kids and teens aged 6–17 where children earn allowances for tasks and learn to spend, save and budget under parental supervision. It is a product of Royal Bank of Canada (RBC Ventures) available to customers of any bank, and since 2024 it is free — 'no monthly fees or hidden fees', as stated on the website and Google Play, with the previously paid subscription cancelled in 2024. Budgeting, expense tracking, goals and shared access are all on the card. It ranks below the school programs because the free model arrived only in 2024 and the catalog records no store ratings for the app.",
  'strengths': [
   "Free since 2024 — 'no monthly fees or hidden fees' per the website and Google Play; the paid subscription was cancelled in 2024",
   "Budgeting, expense tracking, goals and shared access on the feature card, under parental supervision for ages 6–17",
   "A Royal Bank of Canada (RBC Ventures) product open to customers of any bank",
  ],
  'lacked': "The free model dates only from 2024, the catalog records no store ratings, and there is no open-source or self-hosted path — the closed product stands on the bank behind it.",
 },
 ('top-free-budgeting-with-goals', 'budget-board'): {
  'whyHere': "Budget Board takes position seven as the first self-hosted entry: a free, open-source web app for tracking monthly spending and progress toward financial goals, deployable on your own server via Docker, with per-category budgets, accounts, assets, recurring transactions and savings goals. The feature card covers budgeting, expense tracking, income tracking, manual transactions, goals, reports and auto-categorization — the whole criteria set with nothing paywalled, because there is nothing to pay for. It ranks below Mydoh because running it requires your own server, which places it past the ready-to-install apps above.",
  'strengths': [
   "Free and open source, self-hosted via Docker — the user bears only their own server costs",
   "Per-category budgets, accounts, assets, recurring transactions and savings goals with auto-categorization",
   "Covers the full criteria set — budgeting, expense tracking and goals — with no paid tier at all",
  ],
  'lacked': "You need your own server to run it, there is no mobile app on record, and the catalog lists no store ratings or adoption figures.",
 },
 ('top-free-budgeting-with-goals', 'firefly-iii'): {
  'whyHere': "Firefly III holds position eight as the most complete self-hosted manager of the list: a free, open-source personal finance manager installed on your own server (for example via Docker) that tracks income and expenses on double-entry principles, with budgets, piggy-bank savings goals, recurring transactions and auto-categorization rules. The card adds bill reminders, multi-currency and bank reconciliation, and the project is positioned as a fully private alternative to cloud services — no ads, no tracking. It ranks below Budget Board on accessibility for the same reason — your own server — and above Paisa because its feature set maps more directly onto household budgeting.",
  'strengths': [
   "Double-entry bookkeeping with budgets, piggy-bank savings goals, recurring transactions and auto-categorization rules",
   "Bill reminders, multi-currency support and bank reconciliation on the feature card",
   "Free, open source, self-hosted — positioned as a fully private alternative to cloud services, no ads, no tracking",
  ],
  'lacked': "It runs on your own server (typically Docker), there is no mobile app on the card, and the catalog records no store ratings or user counts.",
 },
 ('top-free-budgeting-with-goals', 'paisa'): {
  'whyHere': "Paisa takes position nine as the plain-text purist's option: a self-hosted personal finance manager with a web interface built on top of double-entry ledger files, so the data stays with the user as plain text files while the app provides dashboards, budgets, asset price tracking and tax reports. The feature card is the widest of the self-hosted entries — budgeting, expense and income tracking, goals, retirement planning, investment tracking, portfolio analytics, tax estimates, multi-currency — all free and open source. It ranks below Firefly III because its ledger-file workflow is the most technical of the list, and its goals support is thinner than the budgeting-first tools above.",
  'strengths': [
   "Data stays with the user as plain-text double-entry ledger files — full ownership and portability",
   "The widest feature card of the self-hosted tail: goals, retirement planning, investment tracking, portfolio analytics, tax estimates",
   "Free and open source, self-hosted, with dashboards, budgets, asset price tracking and tax reports",
  ],
  'lacked': "The ledger-file workflow is the most technical of this list, it is web-only with no mobile app on record, and the catalog lists no store ratings or user counts.",
 },
 ('top-free-budgeting-with-goals', 'fingrom'): {
  'whyHere': "Fingrom holds position ten as the cross-platform freebie: an open-source financial accounting app with no ads and no limits that runs on Windows, macOS and Linux desktops, on the web and on Android and iOS, managing accounts, budgets, recurring payments and goals with multiple currencies and cryptocurrencies. Data is stored locally with P2P sync between devices and encryption, and the card adds bill reminders, cash-flow projection and offline mode. It ranks below Paisa on depth of reporting but above Zerro because it stands on its own — no third-party account is required.",
  'strengths': [
   "Runs everywhere — Windows, macOS, Linux, web, Android and iOS — free, open source, no ads and no limits",
   "Local data with P2P sync between devices and encryption; multiple currencies and cryptocurrencies supported",
   "Budgets, goals, recurring payments, bill reminders and cash-flow projection on the feature card",
  ],
  'lacked': "The catalog records no store ratings or adoption figures, and reporting depth is thinner than the self-hosted managers above — no tax estimates or investment tracking on the card.",
 },
 ('top-free-budgeting-with-goals', 'zerro'): {
  'whyHere': "Zerro closes the list as the dependent entry: an open-source web app — a YNAB-style envelope budgeting planner built on top of ZenMoney — that loads transactions from a ZenMoney account and adds envelope budgets, savings goals and analytics over them. It is free, and the feature card covers budgeting, goals, net worth, reports, multi-currency and offline mode. It ranks last because it is an unofficial client that does not work without a ZenMoney account, which ties its fate to another service, and its criteria coverage leans on that upstream data.",
  'strengths': [
   "YNAB-style envelope budgeting with savings goals and analytics, layered over an existing ZenMoney account",
   "Free and open source, with net worth, multi-currency and offline mode on the feature card",
   "Budgeting and goals — this top's criteria — are covered without a paid tier",
  ],
  'lacked': "It is an unofficial client that does not work without a ZenMoney account, it is web-only, and the catalog records no store ratings; every number in it depends on the upstream service.",
 },
 ('top-free-offline-finance-trackers', 'fingrom'): {
  'whyHere': "Fingrom holds position four as the desktop-grade free option of the ranking: an open-source financial accounting app with no ads and no limits that runs on Windows, macOS and Linux, on the web and on Android and iOS — the widest platform coverage in this top. It passes the same formal filter as the podium — free, manual transactions, offline mode, multi-currency including crypto, expense tracking — and adds budgets, goals, recurring payments, bill reminders and cash-flow projection, with data stored locally and P2P sync between devices over encryption. It ranks below the podium because the catalog records no store ratings or adoption figures for it, while the three above carry measurable verdicts or an editorial case.",
  'strengths': [
   "Widest platform coverage in this top: Windows, macOS, Linux, web, Android and iOS — free, open source, no ads",
   "Passes the full filter: offline mode, manual transactions, multi-currency with crypto support, expense tracking — plus budgets, goals and bill reminders",
   "Local data with encrypted P2P sync between devices, plus cash-flow projection",
  ],
  'lacked': "The catalog records no store ratings or adoption figures, there is no automatic bank import, and reporting depth stops short of tax or investment tracking.",
 },
 ('top-gamified-finance-apps', 'gimi'): {
  'whyHere': "Gimi holds position four as the European allowance classic: a Swedish educational pocket money app (formerly Veckopengen) that automates the allowance, sets chores for rewards, tracks savings goals and teaches a child's first money lessons. The core is free, with Gimi Pro at about €2.99/month or €28.99/year — free with some partner banks — and it is popular in Sweden and Northern Europe. It ranks below the podium because the game layer is a chore-and-allowance loop rather than a full money world, and the catalog records no store ratings for it.",
  'strengths': [
   "Automated allowance, chores for rewards, savings goals and first money lessons — the classic pocket-money loop",
   "Core features free; Gimi Pro ~€2.99/month or ~€28.99/year, free with some partner banks",
   "Established in Sweden and Northern Europe under its former name Veckopengen",
  ],
  'lacked': "The catalog records no store ratings or user counts, there is no card or real-payments layer, and the game centers on chores rather than the deeper simulations above.",
 },
 ('top-gamified-finance-apps', 'modak'): {
  'whyHere': "Modak takes position five as the neobank with the rewards engine: a neobank for kids and teens whose free MoBasic tier includes a Visa debit card, chores, allowances and gamified Modak Bucks (MBX) rewards for activity, with free transfers between Modak users. The paid ladder adds perks: MoSilver at $2.99/month ($29.99/year) and MoGold at $5.99/month — about $4.99/month when billed annually — bring cash back, child location sharing and other extras. It ranks below Gimi because the financial curriculum is thinner than Gimi's lesson structure, and it keeps its slot on the strength of the real banking layer.",
  'strengths': [
   "Free MoBasic tier with a Visa debit card, chores, allowances and gamified Modak Bucks (MBX) rewards",
   "Free transfers between Modak users",
   "Public paid ladder: MoSilver $2.99/month ($29.99/year), MoGold $5.99/month (~$4.99/month billed annually) with cash back and location sharing",
  ],
  'lacked': "The catalog records no store ratings, the rewards economy runs on the company's own currency, and the paid tiers gate cash back and location perks.",
 },
 ('top-gamified-finance-apps', 'copper'): {
  'whyHere': "Copper holds position six as the teen banking pick: a Seattle-based digital bank for ages 13–19 with a free checking account and debit card, plus an app with learning content, tasks and rewards, where parents move money from their own accounts and monitor spending. Investing — the distinguishing feature on its card — comes with the paid Copper+ plan at $4.95/month (about $60/year). It ranks below Modak because the free tier omits the investing feature that defines its card, and the catalog records no store ratings at all to back the product.",
  'strengths': [
   "Free checking account with a debit card for teens 13–19, with learning content, tasks and rewards in the app",
   "Parents move money from their own accounts and monitor spending",
   "Investing comes with Copper+ at $4.95/month (~$60/year)",
  ],
  'lacked': "Investing is paywalled behind Copper+, and the catalog records no store ratings at all — the 13–19 age gate is also the narrowest audience of the tail.",
 },
 ('top-gamified-finance-apps', 'homey'): {
  'whyHere': "Homey takes position seven as the chores-and-allowance manager of the tail: parents assign mandatory 'responsibilities' and paid 'jobs', kids earn money and manage goal-based piggy banks, and earnings are tracked as IOUs (cash) or transferred to a child's bank account in the US. The free tier covers up to 3 family accounts; Premium/Unlimited is $4.99/month or $49.99/year. Budgeting, expense tracking, goals and shared access are on the card, which matches this top's criteria — but the catalog records no store ratings, and real money movement stays inside the US.",
  'strengths': [
   "Chores economy with mandatory 'responsibilities' and paid 'jobs', earnings as IOUs or US bank transfers",
   "Goal-based piggy banks kids manage themselves; budgeting, expense tracking, goals and shared access on the card",
   "Free for up to 3 family accounts; Premium/Unlimited $4.99/month or $49.99/year",
  ],
  'lacked': "The free tier caps the family at 3 accounts, the catalog records no store ratings, and real money movement is limited to the US — elsewhere it is an IOU ledger.",
 },
 ('top-gamified-finance-apps', 's-moresup'): {
  'whyHere': "S'moresUp holds position eight as the family super-app: a chores and rewards manager where parents assign tasks and routines, kids complete them and earn rewards through an internal economy, with a MoneyWise for Kids module for managing allowances and a calendar and household planner around it. The free version is limited; Premium is $9.99/month or $79.99–99.99/year. Its feature card is gamification-first — gamification, shared access and manual transactions — with no budgeting or goals line, which is why it ranks below Homey on finance coverage.",
  'strengths': [
   "Internal rewards economy with tasks and routines, plus a MoneyWise for Kids module for allowances",
   "'Family super app' framing: calendar and household planner around the chore game",
   "Free version available; Premium $9.99/month or $79.99–99.99/year",
  ],
  'lacked': "The free version is limited, the card has no budgeting or goals feature — gamification, shared access and manual transactions are the whole finance side — and the catalog records no store ratings.",
 },
 ('top-gamified-finance-apps', 'bankaroo'): {
  'whyHere': "Bankaroo takes position nine as the virtual bank for classrooms and families: parents or teachers set up accounts for children, credit allowances for tasks and chores, and kids manage budgets, goals and savings in a game-like way — with no real money passing through the service. The family version is free on the web; the mobile app is a one-time purchase (the site stated $5, Google Play displays $6.99), with Bankaroo Plus as an in-app purchase, and a School Edition scales from a free class of 20 students to published per-band rates — from $10/month for 21–40 students up to $2,000/year for schools over 500, on a rates page dated September 2021. It ranks below S'moresUp because the simulation has no real-money rail at all.",
  'strengths': [
   "Virtual-bank simulation: accounts, allowances, budgets, goals and savings for kids roughly 5–12, used by families and schools",
   "Family version free on the web; School Edition free for a class of up to 20 students",
   "Budgeting, expense tracking, goals and shared access on the feature card",
  ],
  'lacked': "No real money passes through the service, the mobile app is a one-time purchase with Plus extras, the school rate sheet is dated September 2021, and the catalog records no store ratings.",
 },
 ('top-gamified-finance-apps', 'kiddie-kredit'): {
  'whyHere': "Kiddie Kredit holds position ten as the credit-literacy simulation: parents assign household chores, the child earns 'credit' points for completing them, building an educational Kredit Score from 0 to 100 and the internal Bamboo Bucks currency — a deliberate lesson in how credit scores work, with no real money flowing through the app. The application is free; a Family Plus plan is available by subscription with a 7-day trial, though its price is not published in open sources. It ranks below Bankaroo because its feature card is gamification alone — no budgeting, expense tracking or goals — the narrowest finance set of the top.",
  'strengths': [
   "Teaches how credit scores work: chores earn 'credit' points building an educational Kredit Score from 0 to 100",
   "Internal Bamboo Bucks currency with no real money flowing through the app",
   "Free application with a Family Plus plan on a 7-day trial",
  ],
  'lacked': "The price of the Family Plus plan is not published, the feature card carries gamification alone — no budgeting, expense tracking or goals — and the catalog records no store ratings.",
 },
 ('top-gamified-finance-apps', 'junio'): {
  'whyHere': "Junio closes the top as the real-money outlier of the tail: an Indian pocket money and payments app for schoolchildren that the developer says serves more than 2 million students, giving teens a prepaid RuPay card (including NCMC for transit), a personal QR code and a wallet under parental control, with recent RBI approval to launch UPI for kids. The app is free and the RuPay card costs ₹1 with Aadhaar verification; paid subscription plans are not published in open sources. It ranks last because the game layer is the lightest here — the card records expense tracking, transfers and gamification but no budgeting or goals — and the recorded verdict is 3.5 stars across about 704 App Store ratings.",
  'strengths': [
   "Real money infrastructure: prepaid RuPay card (including NCMC for transit), personal QR code and a parental-control wallet",
   "More than 2 million students claimed; RBI-approved to launch UPI for kids",
   "Free app with the RuPay card at ₹1 (with Aadhaar verification)",
  ],
  'lacked': "Paid subscription plans are not published, the verdict is the weakest of the top — 3.5 across ~704 App Store ratings — and the card has no budgeting or goals feature.",
 },
 ('top-offline-business-accounting', 'tallyprime'): {
  'whyHere': "TallyPrime holds position four as the statutory-compliance specialist of the ranking: the leading Indian accounting and business management system from Tally Solutions, with double entry, GST, e-invoicing, inventory, payroll and reporting down to the balance sheet, installed locally on Windows — offline by design, which is exactly this top's first test. Its pricing is the counter-model to subscriptions: a one-time perpetual license ('one-time payment, lifetime usage') — Silver for a single user at ₹22,500 + 18% GST and Gold multi-user at ₹67,500 + 18% GST — with the first year of TSS included and renewals from the second year at ₹4,500/₹13,500 + GST; rental plans also exist (Silver ₹750/month or ₹9,000/year, Gold ₹2,250/month or ₹27,000/year, plus GST). It ranks below the podium because it is Windows-only and priced for the Indian compliance market rather than free.",
  'strengths': [
   "One-time perpetual license instead of a subscription: Silver ₹22,500 + GST (single user), Gold ₹67,500 + GST (multi-user), 'one-time payment, lifetime usage'",
   "Runs locally on Windows with offline mode, manual-first entry and multi-currency accounts on the card",
   "Indian statutory coverage: GST, e-invoicing, inventory, payroll and reporting down to the balance sheet",
  ],
  'lacked': "It is Windows-only — no macOS, Linux, web or mobile build on the card — the perpetual price is an upfront ₹22,500+ rather than free, and TSS support renewals apply from the second year.",
 },
 ('top-subscription-trackers-offline', 'vento'): {
  'whyHere': "Vento holds position four as the local-first runner-up: a local (offline-first) expense and budget tracker for iOS, iPadOS and Android where all data lives in SQLite on the device — no bank links, ads or trackers — with two-tap quick entry, envelope budgeting, savings goals, subscription tracking and analytics down to heatmaps, trends and burn rate. Optional Google Drive sync is offered with claimed AES-256 end-to-end encryption. The pricing runs Core $0, Premium $3.99/month or $29.99/year, and a $79.99 one-time lifetime — but it needs the sync option to match the no-account designs above it, which is what holds it out of the podium.",
  'strengths': [
   "All data in SQLite on the device — no bank links, ads or trackers; two-tap quick entry",
   "Envelope budgeting, savings goals, subscription tracking and analytics with heatmaps, trends and burn rate",
   "Priced publicly: Core $0; Premium $3.99/month or $29.99/year; $79.99 one-time lifetime",
  ],
  'lacked': "Sync is optional Google Drive with claimed — not independently verified — AES-256 end-to-end encryption, so it tolerates offline use rather than requiring nothing at all; the catalog records no store ratings.",
 },
 ('top-subscription-trackers-offline', 'cashjot'): {
  'whyHere': "CashJot takes position five as the fastest capture of the tail: a private expense tracker for iPhone where a purchase logs in two seconds with autocomplete, home-screen widgets show today's spending, and a Shortcuts automation captures Apple Pay taps — everything offline with no accounts or bank logins. Subscription tracking and bill reminders are on the card, alongside budgeting and multi-currency. Basic entry is free forever; Plus unlocks the full set at $2.99/month, $14.99/year or a $29.99 lifetime. It ranks below Vento because it is iPhone-only and its subscription module rides on the wider expense tracker rather than leading it.",
  'strengths': [
   "Two-second entry with autocomplete, home-screen widgets and Shortcuts automation that captures Apple Pay taps",
   "Works offline with no accounts or bank logins; subscription tracking and bill reminders on the card",
   "Basic entry free forever; Plus at $2.99/month, $14.99/year or $29.99 lifetime",
  ],
  'lacked': "It is iPhone-only — no Android, web or desktop build on the card — and the catalog records no store ratings or adoption figures.",
 },
 ('top-subscription-trackers-offline', 'managesubs'): {
  'whyHere': "ManageSubs holds position six as the two-platform reminder tracker: a subscription and renewal-reminder tracker for iPhone and Android with no bank connection — subscriptions are added manually, a monthly spending total is shown, and the app warns you before charges, with the emphasis on privacy and local storage. It passes the filter on both required features, subscriptionTracking and offlineMode, and adds bill reminders and reports. The free tier caps at 5 active subscriptions with one import; ManageSubs Pro is paid but its price is not published. It ranks below CashJot because the free cap is tighter and the price list is incomplete.",
  'strengths': [
   "Runs on both iPhone and Android with no bank connection and manual entry, focused on privacy and local storage",
   "Renewal reminders before charges plus a monthly spending total; subscriptionTracking and offlineMode both on the card",
   "Free tier: up to 5 active subscriptions with one import",
  ],
  'lacked': "The Pro price is not published anywhere on record, the free tier stops at 5 active subscriptions with a single import, and the catalog lists no store ratings.",
 },
 ('top-subscription-trackers-offline', 'outflow'): {
  'whyHere': "Outflow takes position seven as the Apple-ecosystem privacy pick: a private subscription and bill tracker for iPhone, iPad, Mac and Apple Watch with no bank login, no account and no data leaving the device — everything is computed on-device, and on-device AI finds subscriptions in statements. Widgets, price history and a FIRE goal round out the card, which also carries subscriptionTracking, bill reminders and offline mode alongside receipt scanning. The free tier covers up to 5 subscriptions; Pro is a one-time $4.99 purchase, with a Fall 2026 free-Pro promo-code giveaway on record. Its store evidence is the thinnest of the top — 5.0 stars across a single rating — which keeps it below ManageSubs.",
  'strengths': [
   "No bank login, no account, no data leaving the device — everything computed on-device, with on-device AI finding subscriptions in statements",
   "Covers the full Apple set: iPhone, iPad, Mac and Apple Watch, with widgets and price history",
   "Pro is a one-time $4.99 purchase over a 5-subscription free tier",
  ],
  'lacked': "The recorded verdict is 5.0 across one App Store rating — no measurable adoption — the platform set is Apple-only, and the on-device AI has no third-party validation on record.",
 },
 ('top-subscription-trackers-offline', 'outlayr'): {
  'whyHere': "Outlayr holds position eight as the open-source all-rounder: an open-source tracker for expenses, budgets and subscriptions where a purchase logs with one sentence, by voice, or by scanning a receipt, while subscriptions and paychecks are entered automatically on their scheduled day. It works offline, with sync and an account optional, and the card carries subscriptionTracking, bill reminders, budgets, goals, income tracking and multi-currency. The free plan has no advertising; Pro costs $7.99/month, $49.99/year or a $129.99 lifetime. It ranks below Outflow because its evidence is the same single 5.0 rating and its sync-optional design trails the no-account picks above.",
  'strengths': [
   "Open source, with one-sentence, voice or receipt-scan entry and automatic scheduled entry for subscriptions and paychecks",
   "Works offline with sync and account optional; free plan without advertising",
   "Public Pro ladder: $7.99/month, $49.99/year or $129.99 lifetime",
  ],
  'lacked': "The recorded store evidence is 5.0 across a single App Store rating, there is no desktop build on the card, and the Pro ladder is recurring-priced with the lifetime at $129.99.",
 },
 ('top-subscription-trackers-offline', 'finny'): {
  'whyHere': "Finny takes position nine as the AI-assisted entry of the tail: an AI expense tracker for iPhone that logs spending with almost no manual entry — receipt scanning, voice and text input ('coffee $5') and automatic recognition of Apple Pay purchases — with no bank connections required and an account optional. Subscription tracking and bill reminders sit on the card next to auto-categorization, multi-currency (150+ currencies with automatic exchange rates) and offline mode. It is free, with Finny Pro as in-app purchases of $3.49 and $24.99. It ranks below Outlayr because its tracking is expense-led with the subscription module secondary, and its verdict base is small: 4.47 stars across 36 ratings.",
  'strengths': [
   "Almost hands-free logging: receipt scanning, voice and text input ('coffee $5'), automatic Apple Pay recognition",
   "No bank connections required and account optional; 150+ currencies with automatic exchange rates",
   "Free core with Finny Pro one-time in-app purchases of $3.49 and $24.99",
  ],
  'lacked': "The verdict rests on 4.47 stars across 36 App Store ratings, it is iPhone-only, and the AI layer is an explainer rather than a planner — no budgeting feature is on the card.",
 },
 ('top-subscription-trackers-offline', 'subsmind'): {
  'whyHere': "Subsmind closes the top as the leanest tracker: an iPhone subscription tracker with no accounts, ads or tracking that shows recurring payments with monthly and yearly totals and reminds you before renewals, with data stored locally on the device. Its card is focused — subscriptionTracking, bill reminders, manual transactions, reports and offline mode — and that focus, without budgets or goals, is part of why it ranks last. Basic accounting is free; Pro costs $3.99/month or $24.99/year. The catalog records no store ratings, so it trails Outflow and Outlayr even on the thin evidence they have.",
  'strengths': [
   "No accounts, ads or tracking — recurring payments with monthly and yearly totals and pre-renewal reminders",
   "Local on-device storage; subscriptionTracking and offlineMode on the card",
   "Free basic accounting; Pro at $3.99/month or $24.99/year",
  ],
  'lacked': "The card has no budgets, goals or multi-currency support, it is iPhone-only, and the catalog records no store ratings at all.",
 },
}


def main():
    files = sorted(f for f in os.listdir(CONTENT) if f.endswith('.json'))
    changed = 0
    for fn in files:
        path = os.path.join(CONTENT, fn)
        with open(path, encoding='utf-8') as fh:
            pkg = json.load(fh)
        order = pkg['order']
        have = {a['slug'] for a in pkg.get('apps', []) if isinstance(pkg.get('apps'), list)}
        missing = [s for s in order if s not in have]
        if not missing:
            continue
        apps_existing = {a['slug']: a for a in pkg.get('apps', [])}
        top3 = {t['slug']: t for t in pkg.get('top3', [])}
        apps = []
        for s in order:
            if s in apps_existing:
                apps.append(apps_existing[s])
            elif s in top3 and len(top3[s]['whyHere'].strip()) >= 50:
                apps.append({'slug': s, 'whyHere': top3[s]['whyHere'],
                             'strengths': top3[s]['strengths'], 'lacked': top3[s]['lacked']})
            else:
                key = (pkg['slug'], s)
                if key not in NEW_BLOCKS:
                    sys.exit(f"FATAL: no authored block for {key}")
                b = NEW_BLOCKS[key]
                apps.append({'slug': s, 'whyHere': b['whyHere'],
                             'strengths': b['strengths'], 'lacked': b['lacked']})
        pkg['apps'] = apps
        with open(path, 'w', encoding='utf-8') as fh:  # text mode -> CRLF on win, matches existing files
            json.dump(pkg, fh, ensure_ascii=False, indent=1)
        changed += 1
        print(f"{pkg['slug']}: apps now {len(apps)} blocks (added {len(missing)})")
    print(f"\nchanged {changed} packages; total authored blocks used:",
          sum(1 for k in NEW_BLOCKS))


if __name__ == '__main__':
    main()
