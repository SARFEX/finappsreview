---
title: "How to Track a Crypto Portfolio Across Wallets and Exchanges"
description: "Reconcile an exchange withdrawal with a wallet deposit, identify a duplicate CSV import and check fees before relying on a portfolio total."
date: "2026-11-07"
updated: "2026-12-29"
keywords: ["crypto portfolio tracking","crypto portfolio tracker","portfolio tracker crypto","cryptocurrency accounting","crypto portfolio app"]
---

An exchange shows a withdrawal of 0.400 units. A wallet shows a deposit of 0.398. A tracker labels the first as a sale and the second as income. Before you trust the gain on the dashboard, find out whether those two entries describe one transfer.

## Follow one transfer across two accounts

Suppose you hold 1.000 unit of an asset on an exchange and nothing in a wallet. You move part of it to your own wallet. In this example the exchange deducts a fee of 0.002 from the amount sent, in the same asset.

| Account | Before | Change | After |
| --- | ---: | ---: | ---: |
| Exchange | 1.000 | −0.400 | 0.600 |
| Wallet | 0.000 | +0.398 | 0.398 |
| Total units held | 1.000 | −0.002 | 0.998 |

Match the asset, network, transaction identifier and timestamps on both sides. Check the exchange statement to see whether it includes the fee in the amount debited. If the fee was paid separately in a different asset, reconcile that balance independently. A matching amount alone cannot identify the recipient.

## Choose a way to import records

**CSV files** suit a one-time reconciliation. Save the original privately and note the first and last timestamp and time zone. Before appending another file, check its first row against the last imported trade. Some exports include both ends of a date range.

**Exchange connections** can bring in later activity automatically. Check which history the connection returns and whether it covers deposits, fees and withdrawals as well as trades. For a tracker, limit access to the read permissions it needs. Never grant trading or withdrawal permissions to display a balance. See <a href="https://support.kraken.com/articles/api-key-security" rel="nofollow noopener">Kraken’s guidance on API permissions</a> for one exchange’s controls.

**Public wallet addresses** can help track activity on supported networks. They cannot tell you what price you paid on an exchange before moving assets to that wallet. Sharing several addresses with one service can also associate them with the same account. A tracker should never need your wallet recovery phrase to display public transactions.

## Diagnose the discrepancy before changing the records

- **0.600 units shown.** Check whether the wallet address and network are included and whether the deposit has appeared.
- **1.396 units shown.** Search for two copies of the 0.398 deposit, perhaps one imported manually and one through an automatic connection.
- **0.998 units shown but the gain looks wrong.** Trace the original purchase back to the exchange. A current balance can match even when acquisition history is missing.

Use these checks to compare [portfolio tools](/category/crypto/) with a small sample. If you also need a filing report, review the [separate guide to crypto tax calculations](/articles/crypto-taxes-how-to-calculate/). The balance check above counts units only and makes no assumption about tax treatment.
