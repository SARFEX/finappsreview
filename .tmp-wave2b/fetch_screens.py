import json, re, time, pathlib, urllib.request, urllib.parse

BASE = pathlib.Path("D:/Projects/finance-apps-directory")
OUT = BASE / "data-site" / "store-links-wave2-b-result.json"
DL = BASE / ".tmp-wave2b" / "dl"
DL.mkdir(parents=True, exist_ok=True)

APPS = [
    ("mercado-pago", "https://apps.apple.com/us/app/mercado-pago-cuenta-digital/id925436649"),
    ("cash-app", "https://apps.apple.com/us/app/cash-app/id711923939"),
    ("bbva-mexico", "https://apps.apple.com/us/app/bbva-méxico/id374824226"),
    ("kredivo", "https://apps.apple.com/id/app/kredivo-paylater-loans/id1255413338"),
    ("easypaisa", "https://apps.apple.com/qa/app/easypaisa-a-digital-bank/id1227725092"),
    ("akulaku", "https://apps.apple.com/id/app/akulaku-loan-paylater/id1125683586"),
    ("fidelity-investments", "https://apps.apple.com/us/app/fidelity-investments/id348177453"),
    ("gcash", "https://apps.apple.com/my/app/gcash/id520020791"),
    ("banco-itau", "https://apps.apple.com/us/app/banco-itaú-conta-cartão-e/id474505665"),
    ("caixa-tem", "https://apps.apple.com/br/app/caixa-tem/id1485424267"),
    ("picpay", "https://apps.apple.com/br/app/picpay-conta-cartão-e-pix/id561524792"),
    ("klarna", "https://apps.apple.com/us/app/klarna-smarter-everyday-money/id1115120118"),
    ("paypay", "https://apps.apple.com/jp/app/paypay/id1435783608"),
    ("onescore", "https://apps.apple.com/in/app/onescore-credit-score-app/id1462059417"),
    ("jar", "https://apps.apple.com/in/app/jar-save-money-in-digital-gold/id1586776687"),
    ("kreditbee", "https://apps.apple.com/in/app/kreditbee-personal-loans-upi/id1488736283"),
    ("nequi", "https://apps.apple.com/co/app/nequi-colombia/id1075378688"),
    ("dana", "https://apps.apple.com/us/app/dana-dompet-digital-indonesia/id1437123008"),
    ("remitly", "https://apps.apple.com/us/app/remitly-send-money-transfer/id674258465"),
    ("cuenta-dni", "https://apps.apple.com/ar/app/cuenta-dni/id1436655618"),
    ("tabby", "https://apps.apple.com/us/app/tabby-send-spend-and-save/id1528022364"),
    ("mliuz", "https://apps.apple.com/br/app/méliuz-cashback-e-nota-fiscal/id993672585"),
    ("rakuten-bank", "https://apps.apple.com/jp/app/楽天銀行/id391048295"),
    ("monobank", "https://apps.apple.com/us/app/monobank-digital-mobile-bank/id1287005205"),
    ("touch-n-go-ewallet", "https://apps.apple.com/by/app/touch-n-go-ewallet/id1344696702"),
    ("atome", "https://apps.apple.com/sg/app/atome-sg-pay-your-way-earn/id1491428868"),
    ("yape", "https://apps.apple.com/us/app/yape/id1147249919"),
    ("slice", "https://apps.apple.com/in/app/slice-upi-credit-card-bank/id1123372237"),
    ("ibotta", "https://apps.apple.com/us/app/ibotta-save-earn-cash-back/id559887125"),
    ("flip", "https://apps.apple.com/id/app/flip-transfer-cashback/id1439301290"),
    ("tamara", "https://apps.apple.com/ma/app/tamara-own-your-dream/id1533512531"),
    ("suishouji", "https://apps.apple.com/cn/app/%E9%9A%8F%E6%89%8B%E8%AE%B0-%E5%BF%AB%E6%8D%B7%E8%87%AA%E5%8A%A8%E8%AE%B0%E8%B4%A6/id372353614"),
    ("viettel-money", "https://apps.apple.com/us/app/viettel-money/id1344204781"),
    ("retailmenot", "https://apps.apple.com/us/app/retailmenot-rewards-codes/id521207075"),
    ("flex", "https://apps.apple.com/us/app/flex-split-your-rent-in-2/id1458274896"),
    ("dayforce", "https://apps.apple.com/us/app/dayforce/id456073226"),
    ("earnin", "https://apps.apple.com/us/app/earnin-beyond-cash-advance/id723815926"),
    ("turbotax", "https://apps.apple.com/us/app/turbotax-file-your-tax-return/id940247939"),
    ("yahoo-finance", "https://apps.apple.com/us/app/yahoo-finance-stocks-markets/id328412701"),
    ("skrill", "https://apps.apple.com/us/app/skrill-pay-transfer-money/id718248239"),
    ("splitwise", "https://apps.apple.com/us/app/splitwise/id458023433"),
    ("rocket-money", "https://apps.apple.com/us/app/rocket-money-bills-budgets/id1130616675"),
    ("h-r-block", "https://apps.apple.com/us/app/h-r-block-tax-prep-file-taxes/id482050344"),
    ("clearscore", "https://apps.apple.com/gb/app/clearscore-check-credit-score/id1056640628"),
    ("ynab", "https://apps.apple.com/us/app/ynab/id1010865877"),
    ("taxslayer", "https://apps.apple.com/us/app/taxslayer-file-your-taxes/id593046562"),
    ("chipper-cash", "https://apps.apple.com/us/app/chipper-cash/id1353631552"),
    ("quicken-simplifi", "https://apps.apple.com/us/app/quicken-budget-track-money/id1449777194"),
    ("delta", "https://apps.apple.com/us/app/delta-by-etoro/id1288676542"),
    ("totallymoney", "https://apps.apple.com/gb/app/totallymoney-credit-report/id1265080577"),
    ("bobby", "https://apps.apple.com/us/app/bobby-track-subscriptions/id1059152023"),
    ("tradestation", "https://apps.apple.com/us/app/tradestation-trade-invest/id581548081"),
    ("freshbooks", "https://apps.apple.com/us/app/freshbooks-invoicing-app/id1052884030"),
    ("saxo", "https://apps.apple.com/gb/app/saxotrader-trade-invest/id486341512"),
    ("moneywiz", "https://apps.apple.com/us/app/moneywiz-2027-personal-finance/id1511185140"),
    ("taxact", "https://apps.apple.com/us/app/taxact-mobile/id6755056246"),
]

# snapshot of the input, used later to verify appStore fidelity
(BASE / ".tmp-wave2b" / "input-apps.json").write_text(
    json.dumps([{"slug": s, "appStore": u} for s, u in APPS], ensure_ascii=False, indent=2),
    encoding="utf-8")

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15"}


def fetch_bytes(url, timeout=50, tries=2):
    err = None
    for _ in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            err = e
            time.sleep(1.0)
    raise err


def url_ok(url, timeout=20):
    for method in ("HEAD", "HEAD", "RANGE"):
        try:
            req = urllib.request.Request(url, headers=UA)
            if method == "HEAD":
                req = urllib.request.Request(url, headers=UA, method="HEAD")
            else:
                req.add_header("Range", "bytes=0-0")
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if r.status in (200, 206):
                    return True
        except Exception:
            pass
    return False


def parse_url(u):
    m = re.match(r"^https://apps\.apple\.com/([a-z]{2})/app/[^/]+/id(\d+)/?$", u)
    return (m.group(1), m.group(2)) if m else (None, None)


def norm1(u):
    return re.sub(r"^https://is\d-ssl\.mzstatic\.com/image/thumb/",
                  "https://is1-ssl.mzstatic.com/image/thumb/", u)


def pick_verified(cands, limit=3):
    out = []
    for raw in cands:
        if len(out) >= limit:
            break
        u1 = norm1(raw)
        tried = [u1] if u1 == raw else [u1, raw]
        for u in tried:
            if u in out:
                break
            if url_ok(u):
                out.append(u)
                break
        time.sleep(0.05)
    return out


def lookup_screens(app_id, country):
    url = f"https://itunes.apple.com/lookup?id={app_id}&country={country}"
    data = json.loads(fetch_bytes(url))
    if not data.get("results"):
        return []
    r = data["results"][0]
    return r.get("screenshotUrls") or r.get("ipadScreenshotUrls") or []


def page_candidates(appstore_url, slug):
    parsed = urllib.parse.urlsplit(appstore_url)
    path = urllib.parse.quote(parsed.path, safe="/%")
    url = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, path, "", ""))
    html = fetch_bytes(url, timeout=60).decode("utf-8", "ignore")
    (DL / f"{slug}.html").write_text(html, encoding="utf-8")
    cands = []
    # concrete portrait screenshot URLs (h > w)
    for m in re.finditer(r'https://is\d-ssl\.mzstatic\.com/image/thumb/[^"\'\\ ]+?/\d+x\d+bb\.(?:jpg|png)', html):
        raw = m.group(0)
        mm = re.search(r'/(\d+)x(\d+)bb\.(?:jpg|png)$', raw)
        w, h = int(mm.group(1)), int(mm.group(2))
        if h > w:
            cands.append(raw)
    # template URLs for screen-like assets -> resolve to 600x0w.jpg
    seen = set()
    for m in re.finditer(r'(https://is\d-ssl\.mzstatic\.com/image/thumb/[^"\'\\ ]+?/([^/"\'\\ ]+)\.png)/\{w\}x\{h\}\{c\}\.\{f\}', html):
        base, fname = m.group(1), m.group(2)
        if not re.search(r"(?i)(iphone|ipad|screen|shot|frame|screenshot)", fname):
            continue
        u = base + "/600x0w.jpg"
        if u not in seen:
            seen.add(u)
            cands.append(u)
    # dedupe by base path, keep order
    out, seen2 = [], set()
    for c in cands:
        key = re.sub(r'/\d+x\d+bb\.(?:jpg|png)$|/600x0w\.jpg$', '', c)
        if key in seen2:
            continue
        seen2.add(key)
        out.append(c)
    return out


records = []
zero = []
for slug, store in APPS:
    country, app_id = parse_url(store)
    shots, src = [], None
    try:
        if country and app_id:
            shots = pick_verified(lookup_screens(app_id, country))
            if shots:
                src = f"lookup:{country}"
    except Exception as e:
        print(f"  lookup err {slug}: {type(e).__name__}")
    if not shots:
        try:
            shots = pick_verified(page_candidates(store, slug))
            if shots:
                src = "page"
        except Exception as e:
            print(f"  page err {slug}: {type(e).__name__}")
    if not shots and app_id:
        try:
            shots = pick_verified(lookup_screens(app_id, "us"))
            if shots:
                src = "lookup:us-fallback"
        except Exception as e:
            print(f"  us-fallback err {slug}: {type(e).__name__}")
    if not shots:
        zero.append(slug)
    records.append({"slug": slug, "appStore": store, "googlePlay": None,
                    "screenshots": shots, "logoUrl": None})
    print(f"{slug}: {len(shots)} screenshots ({src})")
    time.sleep(0.15)

OUT.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
linked = sum(1 for r in records if r["screenshots"])
print("TOTAL", len(records), "LINKED", linked, "EMPTY", len(records) - linked)
print("EMPTY SLUGS:", zero)
