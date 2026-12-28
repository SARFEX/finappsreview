---
title: "Crypto Taxes: How Gains Are Calculated and How Tax Services Help"
description: "A worked example of crypto cost basis, how US and UK rules differ, and how to check for duplicate transfers and missing purchases in a tax app."
date: "2026-11-07"
updated: "2026-12-29"
keywords: ["crypto taxes","cryptocurrency tax","fifo lifo crypto","crypto tax software","crypto tax calculation"]
---

Selling one bitcoin for $60,000 can produce a gain or a loss, depending on which purchase supplies its cost basis. A tax app can only calculate that figure if it has the acquisition records and applies the rules for the relevant jurisdiction and tax year.

## Check which events the app recorded

For US federal tax purposes, selling a digital asset, swapping it for another or spending it can produce a gain or loss. Receiving tokens for work can also generate income. A transfer between wallets you control generally preserves the original basis. Paying the network fee with digital assets can have separate tax consequences. The <a href="https://www.irs.gov/filing/digital-assets" rel="nofollow noopener">IRS digital asset guide</a> explains the different types of activity and records to keep.

An app that only sees deposits and withdrawals can miss the connection between your own accounts. Check this before comparing its reported gains with a broker statement.

## Calculate a sale by hand

Suppose you bought 1 BTC for $30,000, bought another 1 BTC for $70,000 and later sold 1 BTC for $60,000. Assume both purchases were in the same wallet and ignore fees for this example.

| Unit matched to the sale | Calculation | Result |
| --- | --- | --- |
| First purchase | $60,000 less $30,000 | $30,000 gain |
| Second purchase | $60,000 less $70,000 | $10,000 loss |

First in, first out (FIFO) selects the older unit. Last in, first out (LIFO) and highest in, first out (HIFO) both select the second unit in this particular example. The $40,000 difference is a difference in calculated gains. The tax owed depends on the applicable rules and the rest of the return.

## Check the matching rules before using a preset

**United States.** For units held by a custodial broker after 2025, the IRS describes how to specify the units to the broker by the time of the transaction and keep supporting records. If the requirements for specific identification are unmet, the default generally uses the earliest acquired units in that wallet or account. A year-end setting alone cannot establish that you identified the units on time. See <a href="https://www.irs.gov/individuals/international-taxpayers/frequently-asked-questions-on-digital-asset-transactions" rel="nofollow noopener">IRS digital asset FAQs 81–87</a> for transfers, broker accounts and self-custody.

**United Kingdom.** For individuals calculating capital gains, HMRC generally pools the cost of tokens of the same type. Purchases on the day of a sale or in the next 30 days have separate matching rules. See <a href="https://www.gov.uk/guidance/check-if-you-need-to-pay-tax-when-you-sell-cryptoassets" rel="nofollow noopener">HMRC’s guidance on selling cryptoassets</a>. A report using the first purchase in the table above may give a different result from UK pooling.

These examples cover only two jurisdictions. Check the rules that apply to your circumstances before filing.

## Test how a tax service handles transfers

When comparing [crypto tax software](/top/top-crypto-tax-services/), look for an import log, a way to resolve unmatched transactions and an export showing the calculation for each disposal. You can compare the profiles of [Coinpanda](/app/coinpanda/), [Blockpit](/app/blockpit/), [Waltio](/app/waltio/) and [Recap](/app/recap/) before checking which tax years and countries each provider supports.

1. Pick a purchase you can identify in the exchange export. Record its timestamp, quantity, currency, fees and order ID.
2. Follow the units through a withdrawal to your wallet. Match the destination deposit using the transaction ID. Check whether a network fee explains any difference in quantity.
3. Find a later sale. Inspect the acquisition date and cost assigned to it. A missing purchase can leave an unexplained zero cost in a report.
4. Compare the closing quantity in the report with each exchange and wallet statement. Look for an import repeated through both a CSV file and an API connection.

Keep the original exports, the corrected transaction list and any broker instructions together. This gives you a record of how the app reached its result if a connection stops working or you switch services.
