#!/bin/bash
# For each reddit thread: find earliest old.reddit wayback snapshot (or www snapshot),
# download it, then extract comments via python script.
DL="D:/Projects/finance-apps-directory/.scratch/gb-downloads"
mkdir -p "$DL"

declare -A threads=(
  [t02_SavingMoney_1pccg49]="https://www.reddit.com/r/SavingMoney/comments/1pccg49/good_budgeting_app/"
  [t03_pf_5kwz3f]="https://www.reddit.com/r/personalfinance/comments/5kwz3f/goodbudget_vs_you_need_a_budget/"
  [t04_ynab_1hrau3y]="https://www.reddit.com/r/ynab/comments/1hrau3y/compelling_reasons_to_switch_from_goodbudget_to/"
  [t05_ynab_rs6yqt]="https://www.reddit.com/r/ynab/comments/rs6yqt/finding_goodbudget_to_be_a_nice_ynab_alternative/"
  [t06_budget_1j2ioj6]="https://www.reddit.com/r/budget/comments/1j2ioj6/free_budgeting_app/"
  [t07_pf_1d79gpv]="https://www.reddit.com/r/personalfinance/comments/1d79gpv/are_there_any_actually_good_budgeting_apps/"
  [t08_pf_1330v0c]="https://www.reddit.com/r/personalfinance/comments/1330v0c/a_good_budget_app_that_splits_the_difference/"
  [t09_pfc_1hvqefv]="https://www.reddit.com/r/PersonalFinanceCanada/comments/1hvqefv/couples_budgeting_apps_overwhelmed_with_decision/"
  [t10_ynab_7jb59m]="https://www.reddit.com/r/ynab/comments/7jb59m/general_convince_me_to_use_ynab_over_goodbudget/"
)

for key in "${!threads[@]}"; do
  url="${threads[$key]}"
  echo "=== $key : $url"
  # try old.reddit first in CDX
  oldurl=$(echo "$url" | sed 's|www.reddit.com|old.reddit.com|')
  snap=$(curl -s "http://web.archive.org/cdx/search/cdx?url=${oldurl#https://}&output=text&fl=timestamp,statuscode&filter=statuscode:200&limit=3" --max-time 40 | head -1 | cut -d' ' -f1)
  if [ -z "$snap" ]; then
    snap=$(curl -s "http://web.archive.org/cdx/search/cdx?url=${url#https://}&output=text&fl=timestamp,statuscode&filter=statuscode:200&limit=50" --max-time 40 | head -1 | cut -d' ' -f1)
    useold=""
  else
    useold="1"
  fi
  echo "snapshot: $snap (old.reddit=$useold)"
  if [ -n "$snap" ]; then
    target=$( [ -n "$useold" ] && echo "$oldurl" || echo "$url" )
    curl -sL "http://web.archive.org/web/${snap}id_/${target}" -o "$DL/${key}.html" -w "HTTP %{http_code}, size %{size_download}\n" --max-time 180
  fi
done
echo DONE
