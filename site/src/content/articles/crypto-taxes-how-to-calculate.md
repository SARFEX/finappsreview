---
title: "Crypto Taxes: How Gains Are Calculated and How Tax Services Help"
description: "How FIFO/LIFO methods change your tax base, why every exchange gives incomplete data, and what crypto tax services do: transaction import, reconciliation, and tax-ready reports."
date: "2026-11-07"
keywords: ["crypto taxes","cryptocurrency tax","fifo lifo crypto","crypto tax software","crypto tax calculation"]
---

Crypto isn't taxed when you "feel profitable." It's taxed when a specific event happens: you sell for fiat, swap one coin for another, or pay for something. Each event needs a calculation — proceeds minus the cost basis of coins acquired earlier. The history is scattered across exchanges and wallets, and no single platform sees all of it. That gap — between "the exchange knows its own slice" and "the tax authority wants everything" — is where crypto tax services operate; the catalog lists them in a [dedicated category](/category/taxes/).

## When a taxable event occurs: selling, swapping, paying

Three classic scenarios:

- **Selling for fiat.** You sell 0.5 ETH for dollars — that's proceeds, and the gain is proceeds minus cost basis.
- **Crypto-to-crypto swaps.** A common mistake is reasoning "I never cashed out to fiat, so there's no tax." In most jurisdictions, swapping BTC for SOL is simultaneously a sale of BTC (with a gain or loss) and a purchase of SOL with a fresh cost basis.
- **Paying for goods and services.** Spend crypto at a cafe and, in the tax authority's eyes, you first "sold" the coins at market price, then bought coffee.

A transfer between your own wallets is not an event: no asset changes hands, and the cost basis carries over. But transfers are what most often breaks the calculation — more on that below. Buying with fiat isn't an event either, yet it fixes the cost basis every future calculation depends on.

## FIFO and LIFO: how the accounting method changes the tax bill

How the cost basis of sold coins is determined matters. Example: buy 1 BTC at $30,000, later another at $70,000, then sell 1 BTC at $60,000.

- **FIFO** (first in, first out): cost basis $30,000, gain $30,000.
- **LIFO** (last in, first out): cost basis $70,000, loss $10,000.
- **HIFO** (highest in, first out): here it matches LIFO — the smallest base.

The spread between methods is $40,000 of taxable base. With volatility in the tens of percent a year, it becomes decisive: the same trading year can end in a noticeable bill or in nothing.

Which methods are allowed where: in the US, you may choose a method provided you can identify the specific coins — which requires records for every transaction. Many European countries mandate FIFO or weighted-average cost and don't leave LIFO "up to the taxpayer." A service that silently computes on LIFO yields an incorrect return for a European, even with flawless math.

## Why exchange data is incomplete: wallet transfers and lost trades

An exchange sees only its own order book. What happens when you withdraw coins:

1. You withdraw 1 BTC to your hardware wallet. For the exchange, it's just an outflow: where and why is unknown — the history ends there.
2. The platform you later send the coins to sees only an inflow. Where they came from and what price they fetched two years ago — it has no idea.
3. The cost basis "breaks": neither platform can calculate the gain on a future sale.

Add shut-down exchanges and lost CSV exports, and the data most needed sits nowhere in ready form. The takeaway: keeping your own log isn't paranoia, it's insurance. A spreadsheet is enough for some; others prefer an offline journal in an app with manual entry. Each record should hold the date, the amount, and the purchase price — those fields will rescue any later calculation.

## How crypto tax services work: import, reconciliation, report

Their pipeline is broadly the same — from [Coinpanda](/app/coinpanda/) with broad DeFi coverage to the European [Blockpit](/app/blockpit/):

- **Import.** Exchange API keys (read-only), CSV exports, public wallet addresses. [Waltio](/app/waltio/) claims connections to 700+ platforms and blockchains.
- **Reconciliation.** The service matches a withdrawal on one platform with a deposit on another: two events become one transfer between your own wallets. This is the crucial step — without it, every withdrawal counts as a sale and the base balloons.
- **Calculation.** Cost basis method (FIFO/LIFO/HIFO), fees, staking and airdrops.
- **Report.** A file for your return or a summary for your accountant.

A service doesn't read minds: with holes in the imported data, the output is neatly calculated garbage. Review the reconciliation report with your own eyes instead of trusting the "done" status.

## Jurisdictions: why a US service doesn't fit Europe

The report format is the tip of the iceberg; underneath sit different event definitions, rates, and deadlines:

- **US:** capital gains go on Form 8949, and digital-asset brokers report on Form 1099-DA from tax year 2025 — [Ledgible](/app/ledgible/) is built around that mechanic.
- **UK:** HMRC rules and Self Assessment reporting (SA108) — the specialty of the British [Recap](/app/recap/), which encrypts data client-side.
- **France and the EU:** Waltio targets French rules, the Austrian Blockpit calculates under country-specific EU frameworks.
- **Scandinavia and Japan:** [Divly](/app/divly/); **India:** KoinX, which prepares ITR filings.

The differences go beyond forms. One country taxes staking income when received, another when sold; holding period changes the rate; somewhere there's a small-trades exemption. The rule is simple: the service must support your country of tax residency, not the exchange's.

## Planning ahead: fees, volatility, and tax windows

Before the deadline:

- **Count the fees.** Exchange commissions and gas are added to the cost basis or reduce proceeds (the exact rule varies by country): with active trading that's a percentage of your base, not a rounding error.
- **Use tax windows.** Year-end is the standard time for tax-loss harvesting: selling weak positions reduces the base on profitable trades.
- **Reconcile during the year.** One reconciliation in filing season turns the hunt for a missing cost basis into archaeology. Quarterly CSV exports, checked against the exchange, are enough.

Last thing: transaction history outlives the exchanges themselves. Keep exports locally — then neither the calculation nor an audit depends on a defunct platform or a dead API.
