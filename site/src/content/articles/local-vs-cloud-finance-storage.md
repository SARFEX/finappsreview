---
title: "Local or Cloud Storage: Where Should You Keep Your Financial Data?"
description: "Follow a sample expense through a device change, an accidental deletion and a canceled subscription. Find out what a backup or export can restore."
date: "2026-11-07"
updated: "2026-12-29"
keywords: ["local data storage", "offline finance app", "self-hosted finance", "financial data security", "cloud finance risks"]
---

Imagine replacing your phone on the last day of the month. Your balance reappears after sign-in, but your receipt photos and the split between household and business expenses are missing. Those details are worth checking before you commit to an app.

## Find the working copy

| Setup | Where to look | What to check before switching devices |
| --- | --- | --- |
| Local file | The folder you chose for the budget | Can you restore the file and its attachments on another device? |
| Hosted account | The provider’s app or website | Which history can you download if you cancel? |
| Local copy with sync | The device and the selected sync service | What happens to edits made while offline? |
| Self-hosted service | The server you operate and any local copies | Who backs up the server and when was a restore last tested? |

Some apps fit several rows. [hledger](/app/hledger/) uses a <a href="https://hledger.org/" rel="nofollow noopener">plain-text journal</a>. A journal on a laptop and a journal in a synchronized folder have different sharing risks. Keep personal statements and budget files out of public repositories and shared work folders.

[Actual Budget](/app/actual-budget/) stores a local copy and can sync changes to a server. Its <a href="https://actualbudget.org/docs/getting-started/sync/" rel="nofollow noopener">documentation</a> describes optional protection for synced budgets. Check the [recovery requirements](/articles/e2e-encryption-in-finance-apps/) before discarding an old device.

## Test a restore with a disposable budget

1. Create a test account with $200. Add one $30 purchase split into $20 for groceries and $10 for household supplies. Attach a blank test receipt and add a recurring reminder.
2. Save the app’s backup and a CSV export if it offers both. Keep a separate copy in a private location you can still reach if the device fails.
3. Restore the backup in a separate test profile. Check the $170 balance, both categories, the attachment and the reminder. Avoid importing a test backup into your live budget.
4. Open the export separately. Record what you could move to a different app. A CSV with one $30 row may be enough for a spending report while losing the category split.

## When sync and backup differ

Sync can carry a mistaken deletion to every device. In the test profile, check for a trash folder, older versions or a dated backup. Find out how long the service keeps them. For a household budget, also check who can restore a version and whether other members can still see the history after leaving the group.

If you only want to avoid connecting a bank, [manual-entry apps](/articles/best-apps-without-bank-sync/) offer more storage options than you might expect.
