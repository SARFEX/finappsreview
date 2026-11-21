# -*- coding: utf-8 -*-
"""Assemble store-links-wave2-a1-result.json from _a1-scratch.jsonl (records gathered
via WebSearch + iTunes Search API WebFetch during this run) plus the final 6 records."""
import json, re, sys

SLUGS = ["sberbank-onlayn","vtb-onlayn","shopback","moneycontrol","upstox","privat24","stc-pay","metamask-2","halyk-bank","agibank","money-manager-expense-budget","tala","swagbucks","papara","coindcx","okcredit","daviplata","nalogi-fl","momo","wallet-by-budgetbakers","kuda","xe-money-transfer","rakuten-rewards","taptap-send","zalopay","opay","trade-republic","modo","ukg","mts-bank","paypay-bank","tricount","magicpin","receipt-hog","trading-212","rico","entrata","maribank-philippines","gazprombank","maya","bilt-rewards","alfa-bank","klar","worldremit","invoice-fly","shopeepay","money-lover","movii","jenius","moy-nalog","vyapar","stori","kotak811","paysend","nayapay","k-bank","current","naranja-x","paidy","xtb","spin-by-oxxo","coinmarketcap","boost","vipps","stocktwits","stockedge","ajaib","banorte","zinghr","aangifte-inkomstenbelasting-belastingdienst","e-money","givelify","keeper","taxfix","luno","coins-ph","bitflyer","sendwave","pc-optimum","gopay","bit","darwinbox","gotyme-bank","quidco","pluang","greythr","plus500","webmoney","tbc-bank","cora","coincheck","icici-direct","bhim","mycams","cowrywise","piggyvest","freee","inkind","betterment","mox","palmpay","brubank","toss","toss-bank","beem","prex","green-dot","fuel-rewards","ual","etrade","coinstats","telebirr","mobilepay","boss-money","ding","bookipi","m-stock","steuerbot","bibit","forex-game","joko","fyers","ourfamilywizard","carbon","checkout-51","buddy-unicredit","bitvavo","kyash","stockbit","invertironline","moneythunder","dhan","interactive-brokers","stock-trainer-virtual-trading","yap","up","coinout","lemfi","za-bank","ubank","receiptjar","djamo","bitbank","trust-bank","youtrip","jupiter","swissquote","gullak","airtime-rewards","settle-up"]

LOGO_SLUGS = set("money-manager-expense-budget keeper coinmarketcap coinstats stc-pay current jupiter kotak811 toss-bank k-bank za-bank mox trust-bank maya gotyme-bank maribank-philippines jenius paypay-bank up ubank kuda carbon nayapay agibank cora klar ual brubank daviplata stock-trainer-virtual-trading forex-game wallet-by-budgetbakers tricount settle-up ourfamilywizard stockedge bookipi invoice-fly vyapar metamask-2 bhim webmoney worldremit xe-money-transfer paysend taptap-send sendwave ding boss-money opay palmpay e-money boost gopay shopeepay momo zalopay toss modo papara vipps mobilepay beem ukg greythr darwinbox zinghr entrata bilt-rewards receipt-hog coinout checkout-51 swagbucks fuel-rewards inkind rakuten-rewards quidco airtime-rewards joko pc-optimum shopback magicpin receiptjar stori spin-by-oxxo banorte naranja-x prex green-dot movii invertironline gullak moneycontrol upstox dhan mycams okcredit coindcx youtrip ajaib bibit stockbit pluang moneythunder coins-ph kyash paidy freee coincheck bitflyer bitbank buddy-unicredit yap bitvavo aangifte-inkomstenbelasting-belastingdienst lemfi telebirr bit djamo tala cowrywise luno piggyvest vtb-onlayn alfa-bank gazprombank mts-bank halyk-bank privat24 tbc-bank moy-nalog nalogi-fl taxfix steuerbot interactive-brokers etrade betterment trading-212 trade-republic xtb plus500 swissquote fyers icici-direct m-stock rico stocktwits givelify money-lover".split())

EXTRA = {
 "youtrip": {"appStore":"https://apps.apple.com/sg/app/youtrip/id1228562274","googlePlay":None,"screenshots":[],"logoUrl":"https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/ca/f7/47/caf7479e-0cde-f6f9-88c1-dcb2b8d177d6/AppIcon-0-0-1x_U007emarketing-0-6-0-85-220.png/512x512bb.jpg"},
 "jupiter": {"appStore":"https://apps.apple.com/in/app/jupiter-cards-upi-banking/id1507748747","googlePlay":None,"screenshots":[],"logoUrl":"https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/d0/f1/38/d0f1385f-7e63-f4da-f508-0dbdbe51ca74/AppIcon-0-0-1x_U007emarketing-0-11-0-85-220.png/512x512bb.jpg"},
 "swissquote": {"appStore":"https://apps.apple.com/ch/app/swissquote/id285691076","googlePlay":None,"screenshots":[],"logoUrl":"https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/f7/6d/80/f76d80fd-c82b-b789-a9a5-29fda88e1733/AppIcon-0-0-1x_U007epad-0-1-0-85-220.png/512x512bb.jpg"},
 "gullak": {"appStore":"https://apps.apple.com/in/app/gullak-save-in-digital-gold/id1641454700","googlePlay":None,"screenshots":[],"logoUrl":"https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/07/ce/04/07ce04f5-a0e2-cd48-3c3a-e82777ec9410/AppIcon-0-0-1x_U007emarketing-0-7-0-85-220.png/512x512bb.jpg"},
 "airtime-rewards": {"appStore":"https://apps.apple.com/gb/app/airtime-mobile-rewards/id975840117","googlePlay":None,"screenshots":[],"logoUrl":"https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/e1/25/05/e1250529-03ce-d971-6cca-6dfccb8c61e6/AppIcon-0-0-1x_U007ephone-0-1-85-220.png/512x512bb.jpg"},
 "settle-up": {"appStore":"https://apps.apple.com/us/app/settle-up-group-expenses/id737534985","googlePlay":"https://play.google.com/store/apps/details?id=cz.destil.settleup","screenshots":[],"logoUrl":"https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/8e/ae/f2/8eaef293-3fd2-89a9-a845-3648d04312f6/app-0-0-1x_U007epad-0-1-0-sRGB-0-85-220.png/512x512bb.jpg"},
}

recs = {}
with open(r"D:\Projects\finance-apps-directory\data-site\_a1-scratch.jsonl", encoding="utf-8") as f:
    for i, line in enumerate(f, 1):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        if r["slug"] in recs:
            print("DUPLICATE slug in scratch:", r["slug"]); sys.exit(1)
        recs[r["slug"]] = r
recs.update(EXTRA)

missing = [s for s in SLUGS if s not in recs]
extra_unknown = [s for s in recs if s not in SLUGS]
if missing or extra_unknown:
    print("MISSING:", missing); print("UNKNOWN:", extra_unknown); sys.exit(1)

out = []
for idx, slug in enumerate(SLUGS, 1):
    r = recs[slug]
    rec = {"slug": slug, "appStore": r["appStore"], "googlePlay": r["googlePlay"],
           "screenshots": r["screenshots"], "logoUrl": r["logoUrl"]}
    # structural checks
    if rec["appStore"] is not None and not re.match(r"^https://apps\.apple\.com/[a-z]{2}/app/[^/]+/id\d+$", rec["appStore"]) \
       and not re.match(r"^https://apps\.apple\.com/[a-z]{2}/app/[^/]+/id\d+", rec["appStore"]):
        print("BAD appStore:", slug, rec["appStore"]); sys.exit(1)
    if rec["googlePlay"] is not None and not re.match(r"^https://play\.google\.com/store/apps/details\?id=[A-Za-z0-9_.]+$", rec["googlePlay"]):
        print("BAD googlePlay:", slug, rec["googlePlay"]); sys.exit(1)
    for s in rec["screenshots"]:
        if "mzstatic.com/image/thumb/" not in s:
            print("BAD screenshot:", slug, s); sys.exit(1)
    if not (0 <= len(rec["screenshots"]) <= 3):
        print("BAD screenshot count:", slug); sys.exit(1)
    if idx > 25 and rec["screenshots"]:
        print("SCREENSHOTS beyond first 25:", slug); sys.exit(1)
    if slug not in LOGO_SLUGS and rec["logoUrl"] is not None:
        print("logoUrl set for non-logo slug:", slug); sys.exit(1)
    if rec["logoUrl"] is not None and "mzstatic.com/image/thumb/" not in rec["logoUrl"]:
        print("BAD logo (not mzstatic):", slug, rec["logoUrl"]); sys.exit(1)
    out.append(rec)

with open(r"D:\Projects\finance-apps-directory\data-site\store-links-wave2-a1-result.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

linked = sum(1 for r in out if r["appStore"] or r["googlePlay"])
nulls = sum(1 for r in out if not r["appStore"] and not r["googlePlay"])
logo_n = sum(1 for r in out if r["logoUrl"])
ss_n = sum(1 for r in out if r["screenshots"])
print("records:", len(out))
print("linked:", linked, "nulls:", nulls)
print("logoUrl non-null:", logo_n, "records with screenshots:", ss_n)
print("both-null slugs:", [r["slug"] for r in out if not r["appStore"] and not r["googlePlay"]])
print("appStore-only:", sum(1 for r in out if r["appStore"] and not r["googlePlay"]),
      "play-only:", sum(1 for r in out if r["googlePlay"] and not r["appStore"]))
