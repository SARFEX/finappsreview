import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RECS = [
 # ---------------- REDDIT ----------------
 {
  "platform": "reddit",
  "url": "https://www.reddit.com/r/smallbusiness/comments/148hwk1/cash_flow_frog/",
  "author": "spoonfed99",
  "date": "2023-06-13",
  "quote": "Has anyone got any experience with Cash Flow Frog? I am looking for an affordable and flexible cash flow predictor and this seems to sort of fit the bill. There's a generous discount if I sign up for 2 years but there are a few things that worry me - little things like the grammar and spelling on their website making it seem a little unprofessional.",
  "sentiment": "mixed",
  "topic": "considering 2-year subscription, worried by website polish"
 },
 {
  "platform": "reddit",
  "url": "https://www.reddit.com/r/smallbusiness/comments/148hwk1/cash_flow_frog/jo1vdyq/",
  "author": "marginwall",
  "date": "2023-06-14",
  "quote": "My firm provides financial advisory services to a few small business clients and we use CFF to build out cash flow projections and scenarios.\n\nI wish the input of projection data was more efficient. But the reporting is hands down the best from all the different cash flow tools I've tested.",
  "sentiment": "mixed",
  "topic": "best-in-class reporting, inefficient data input"
 },
 {
  "platform": "reddit",
  "url": "https://www.reddit.com/r/QuickBooks/comments/mutu91/cash_flow_frog_for_cash_flow_tracking/",
  "author": "sl52167",
  "date": "2021-04-20",
  "quote": "Anyone using Cash Flow Frog? I've been using the trial for a few days and I think I like it, but have a lot of set up questions - looking for ideas to be efficient yet capture the info I need.",
  "sentiment": "mixed",
  "topic": "trial experience, many setup questions"
 },
 {
  "platform": "reddit",
  "url": "https://www.reddit.com/r/QuickBooks/comments/mutu91/cash_flow_frog_for_cash_flow_tracking/gvbnthk/",
  "author": "aprilwilliamsba",
  "date": "2021-04-21",
  "quote": "I tried Cash Flow Frog, but it wasn't giving me the information I was looking for. I ended up going with Float. [floatapp.com](https://floatapp.com)",
  "sentiment": "negative",
  "topic": "switched to Float, lacked needed information"
 },
 {
  "platform": "reddit",
  "url": "https://www.reddit.com/r/taxpros/comments/1phgs1f/cash_flow_mike_reviews/nsz27d6/",
  "author": "ButterflyVioletta112",
  "date": "2025-12-08",
  "quote": "I haven\u2019t used that but did work with Cash Flow Frog for a client and it was pretty decent for their needs",
  "sentiment": "positive",
  "topic": "client engagement experience, 'pretty decent'"
 },
 {
  "platform": "reddit",
  "url": "https://www.reddit.com/r/smallbusinessuk/comments/1w5du7m/request_for_recommendations_for_cashflow_software/p7engv2/",
  "author": "Business-Action-4725",
  "date": "2026-09-02",
  "quote": "We are an accounting practice and we start with cash flow frog.  It pulls in info from your accounting platform regularly and then you need to review and update.  Things that it wouldn\u2019t know like we hired a new staff member so next months payroll up \u00a33k",
  "sentiment": "positive",
  "topic": "accounting practice uses it as the default recommendation"
 },
 {
  "platform": "reddit",
  "url": "https://www.reddit.com/r/FulfillmentByAmazon/comments/11h6mss/amazon_sales_analytics_tool_recommendations/",
  "author": "PersonWithNoPhone",
  "date": "2023-03-03",
  "quote": "(We currently use cash flow frog, for cash flow so that's not needed. Thank you for the input).",
  "sentiment": "neutral",
  "topic": "already using CFF for cash flow tracking"
 },
 {
  "platform": "reddit",
  "url": "https://www.reddit.com/r/personalfinance/comments/1hthpb7/personal_cashflow_forecasting_app/",
  "author": "305realtor",
  "date": "2025-01-04",
  "quote": "Business Solutions (Too Expensive):\u2022 Cashflowtool ($42/mo)\u2022 Cash Flow Frog ($32/mo)\u2022 Float ($59/mo)\u2022 Helm ($49/mo)\u2022 Jirav ($250/mo)\u2022 Spotlight Reporting ($300/mo)",
  "sentiment": "negative",
  "topic": "pricing too expensive for personal use"
 },
 {
  "platform": "reddit",
  "url": "https://www.reddit.com/r/QuickBooks/comments/1mapyrf/great_at_history_not_so_great_at_fortune_telling/n5h87g0/",
  "author": "UTJeannie",
  "date": "2025-07-27",
  "quote": "QBO is not quite there yet. If you want to do it yourself, either find a good cash flow planning software, like Fathom, Cash Flow Frog, etc., or Excel.",
  "sentiment": "positive",
  "topic": "recommends CFF as cash flow planning software over native QBO"
 },
 # ---------------- XERO APP STORE ----------------
 {
  "platform": "appstore",
  "url": "https://apps.xero.com/app/cash-flow-frog/reviews?page=2",
  "author": "Abby Mitchell",
  "date": "2025-01-27",
  "quote": "Customer Service is terrible. Says one to one customer service - I had a call - got cut off - never came back to me. Second person still has not come back to me.",
  "sentiment": "negative",
  "topic": "unresponsive support; AI overrides planned payment dates from Xero (1-star)"
 },
 {
  "platform": "appstore",
  "url": "https://apps.xero.com/app/cash-flow-frog",
  "author": "Lizzie Stewart",
  "date": "2025-04-01",
  "quote": "Takes some effort to get it up to speed, but once it's implemented it's brilliant for cash flow management and realistic overview of money in and out on a weekly or even daily basis.",
  "sentiment": "mixed",
  "topic": "implementation effort vs. strong ongoing results"
 },
 {
  "platform": "appstore",
  "url": "https://apps.xero.com/app/cash-flow-frog/reviews?page=2",
  "author": "Wayne Hulett",
  "date": "2024-10-30",
  "quote": "I have tried a lot of cash flow forecasting software and this is the first one that successfully pulls the info I need from Xero :-)",
  "sentiment": "positive",
  "topic": "first tool that pulls the right data from Xero"
 },
 {
  "platform": "appstore",
  "url": "https://apps.xero.com/app/cash-flow-frog/reviews?page=2",
  "author": "Stephen McCarron",
  "date": "2024-07-29",
  "quote": "So happy I found this app - it's an utter game changer in terms of cash flow management and forecasting. Not only is the UI amazing and intuitive, the AI forecasting features smart and on the ball, the tools and Xero integration top tier but the support is amazing, highly responsive and super helpful too. Worth every penny and then some - couldn't recommend this more highly!",
  "sentiment": "positive",
  "topic": "UI, AI forecasting, Xero integration, support"
 },
 {
  "platform": "appstore",
  "url": "https://apps.xero.com/app/cash-flow-frog/reviews?page=3",
  "author": "Tim Williams",
  "date": "2022-05-25",
  "quote": "The VAT forecasting was key for us and after our first 3 month period the predicted amount was very close to the reconciled figure from our accountant allowing us to run our forecasts with confidence.",
  "sentiment": "positive",
  "topic": "VAT forecast accuracy"
 },
 # ---------------- CAPTERRA ----------------
 {
  "platform": "capterra",
  "url": "https://www.capterra.com/p/165145/Cash-Flow-Frog/reviews/",
  "author": "Darren B.",
  "date": "2021-11-01",
  "quote": "The ability to look forward with all key cash flow drivers integrated is just straight up transformational. This integrates, PO's, Credit cards, Invoices, AP and allows for easy addition of projections (revenue and costs). It just gives me what i need to make decisions, to see what is so now and see what's coming.",
  "sentiment": "positive",
  "topic": "integrated forward-looking cash drivers (5.0)"
 },
 {
  "platform": "capterra",
  "url": "https://www.capterra.com/p/165145/Cash-Flow-Frog/reviews/",
  "author": "Verified Reviewer",
  "date": "2018-04-10",
  "quote": "Very limited information about how best to use or set-up the software. Also very confusing how to access account information for billing/client billing.",
  "sentiment": "negative",
  "topic": "weak onboarding docs, confusing billing settings (3.0, 'Lite Cashflow Management')"
 },
 {
  "platform": "capterra",
  "url": "https://www.capterra.com/p/165145/Cash-Flow-Frog/reviews/",
  "author": "Ted H.",
  "date": "2021-01-25",
  "quote": "It took a few months to get the projection really accurate, and honestly I'm not using the feature that automatically anticipates future spending--But I've got it pretty dialed in, so now it works great to help me easily visualize my \"runway.\"",
  "sentiment": "mixed",
  "topic": "months of tuning needed before projections get accurate"
 },
 {
  "platform": "capterra",
  "url": "https://www.capterra.com/p/165145/Cash-Flow-Frog/reviews/",
  "author": "oleg M.",
  "date": "2021-12-23",
  "quote": "i highly recommend this app, especially there are not many good cash management tools around. I prefer it over the popular app Float, because you can change the views from monthly to weekly and even daily without having to drill down on each transaction",
  "sentiment": "positive",
  "topic": "prefers over Float for daily/weekly views"
 },
 # ---------------- APPSUMO ----------------
 {
  "platform": "appsumo",
  "url": "https://appsumo.com/products/cash-flow-frog/reviews/",
  "author": "Sumoling8486",
  "date": "2022-02-14",
  "quote": "I am not subscribing to any of the finance software so I don't know from that point of view, but uploading an excel is just very basic. Now, again, I am not sure whether this is just a limitation of the basic Tier 1 plan but there is nothing exceptional here that cannot be done with Google Sheets and its add-ons available as LTDs",
  "sentiment": "mixed",
  "topic": "basic excel upload, 'nothing exceptional vs Google Sheets' (4/5 tacos)"
 },
 {
  "platform": "appsumo",
  "url": "https://appsumo.com/products/cash-flow-frog/reviews/",
  "author": "Ron",
  "date": "2022-03-11",
  "quote": "I am a startup entrepreneur and I have seen quite a few cash flow forecasting tools. But this one is like magic. What a beautiful product.",
  "sentiment": "positive",
  "topic": "quick Xero connection, immediate value (5/5 tacos)"
 },
 {
  "platform": "appsumo",
  "url": "https://appsumo.com/products/cash-flow-frog/reviews/",
  "author": "Sumo-ling",
  "date": "2022-03-08",
  "quote": "It's not obvious, but CFF uses Xero recurring invoices and draft invoices to help forecast automatically - only Float does this as far as I'm aware, and CFF is much easier to use.",
  "sentiment": "positive",
  "topic": "Xero invoice-based auto forecasting, easier than Float (5/5 tacos)"
 },
]

out = r"D:\Projects\finance-apps-directory\data-site\opinions-raw\cash-flow-frog.json"
with open(out, "w", encoding="utf-8", newline="\n") as f:
    json.dump(RECS, f, ensure_ascii=False, indent=2)
print("written", len(RECS), "records ->", out)
