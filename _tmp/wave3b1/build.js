// Build data-site/store-links-wave3-b1-result.json for wave3 party B1 (79 apps).
// Source of truth for slug/appStore: the ask's list (embedded below), cross-checked
// against the first 79 entries of data-site/store-wave3-b.json.
// Screenshots: merged from _tmp/wave3b1/batch-*.json (iTunes Lookup API via WebFetch).
const fs = require('fs');
const path = require('path');

const ROOT = 'D:/Projects/finance-apps-directory';

// ---- authoritative list from the ask (79 records, verbatim) ----
const ASK = [
["opay","https://apps.apple.com/ng/app/opay-beyond-banking/id1463776084"],
["trade-republic","https://apps.apple.com/de/app/trade-republic-broker-bank/id1410703839"],
["modo","https://apps.apple.com/ar/app/modo/id1530606263"],
["ukg","https://apps.apple.com/us/app/ukg-pro/id6445849909"],
["paypay-bank","https://apps.apple.com/jp/app/paypay%E9%8A%80%E8%A1%8C/id935061691"],
["tricount","https://apps.apple.com/us/app/tricount-split-settle-bills/id349866256"],
["magicpin","https://apps.apple.com/in/app/magicpin-food-fashion-delivery/id1171775851"],
["receipt-hog","https://apps.apple.com/us/app/receipt-hog-shopping-rewards/id525373618"],
["rico","https://apps.apple.com/br/app/rico-investir-%C3%A9-pra-voc%C3%AA/id1134089574"],
["entrata","https://apps.apple.com/us/app/resident-portal-mobile/id443831139"],
["maribank-philippines","https://apps.apple.com/ph/app/maribank-ph-seabank/id1592249158"],
["maya","https://apps.apple.com/ph/app/maya-savings-loans-cards/id991673877"],
["bilt-rewards","https://apps.apple.com/us/app/bilt-rewards/id1565576987"],
["klar","https://apps.apple.com/mx/app/klar-tarjeta-de-cr%C3%A9dito-y-m%C3%A1s/id1472755899"],
["worldremit","https://apps.apple.com/us/app/worldremit-money-transfer-app/id875855935"],
["invoice-fly","https://apps.apple.com/us/app/invoice-maker-invoice-fly/id1606911248"],
["shopeepay","https://apps.apple.com/id/app/shopeepay-dompet-serba-bisa/id6455990519"],
["money-lover","https://apps.apple.com/us/app/money-lover-money-manager/id486312413"],
["movii","https://apps.apple.com/co/app/movii/id1447169861"],
["jenius","https://apps.apple.com/id/app/jenius/id1079340119"],
["moy-nalog","https://apps.apple.com/ru/app/%D0%BC%D0%BE%D0%B9-%D0%BD%D0%B0%D0%BB%D0%BE%D0%B3/id1437518854"],
["vyapar","https://apps.apple.com/in/app/vyapar-billing-invoice-app/id6478382307"],
["stori","https://apps.apple.com/us/app/stori-cr%C3%A9dito-y-ahorro/id1486481718"],
["kotak811","https://apps.apple.com/in/app/kotak-bank-811-mobile-app/id6447808696"],
["paysend","https://apps.apple.com/us/app/paysend-send-money-abroad/id1140130413"],
["nayapay","https://apps.apple.com/pk/app/nayapay/id1621286305"],
["k-bank","https://apps.apple.com/kr/app/%EC%BC%80%EC%9D%B4%EB%B1%85%ED%81%AC/id1178872627"],
["current","https://apps.apple.com/us/app/current-mobile-banking/id1077366211"],
["naranja-x","https://apps.apple.com/ar/app/naranja-x-billetera-virtual/id1452691757"],
["paidy","https://apps.apple.com/jp/app/paidy-あと払いペイディ-後払いアプリ/id1220373112"],
["spin-by-oxxo","https://apps.apple.com/mx/app/spin-by-oxxo/id1511764877"],
["coinmarketcap","https://apps.apple.com/us/app/coinmarketcap-crypto-tracker/id1282107098"],
["boost","https://apps.apple.com/my/app/boost-app-malaysia/id1235987570"],
["vipps","https://apps.apple.com/no/app/vipps/id984380185"],
["stocktwits","https://apps.apple.com/us/app/stocktwits-trading-community/id389157776"],
["stockedge","https://apps.apple.com/in/app/stockedge-stock-market-app/id1066284206"],
["ajaib","https://apps.apple.com/id/app/ajaib-stock-crypto-us-stock/id1473916571"],
["banorte","https://apps.apple.com/mx/app/banorte-m%C3%B3vil/id374817863"],
["zinghr","https://apps.apple.com/us/app/zinghr/id967984663"],
["aangifte-inkomstenbelasting-belastingdienst","https://apps.apple.com/nl/app/aangifte-inkomstenbelasting/id1496619169"],
["e-money","https://apps.apple.com/ae/app/etisalat-money-uae/id1467882287"],
["givelify","https://apps.apple.com/us/app/givelify-mobile-giving-app/id725815127"],
["keeper","https://apps.apple.com/us/app/keeper-crypto-wallet/id1587742107"],
["taxfix","https://apps.apple.com/de/app/taxfix-online-steuererkl%C3%A4rung/id1163776422"],
["luno","https://apps.apple.com/us/app/luno-buy-crypto-and-us-stocks/id927362479"],
["coins-ph","https://apps.apple.com/ph/app/coins-buy-crypto-pay-wallet/id972324049"],
["bitflyer","https://apps.apple.com/us/app/bitflyer-trade-crypto/id1164758997"],
["sendwave","https://apps.apple.com/us/app/sendwave-send-transfer-money/id846717081"],
["pc-optimum","https://apps.apple.com/ca/app/pc-optimum/id634040057"],
["gopay","https://apps.apple.com/id/app/gopay-transfer-payment-qris/id6446321594"],
["bit","https://apps.apple.com/il/app/bit-%D7%91%D7%99%D7%98/id1182007739"],
["darwinbox","https://apps.apple.com/in/app/darwinbox/id1268513740"],
["gotyme-bank","https://apps.apple.com/ph/app/gotyme-bank-philippines/id1637067963"],
["quidco","https://apps.apple.com/gb/app/quidco-cashback-and-vouchers/id436115342"],
["pluang","https://apps.apple.com/id/app/pluang-trading-saham-crypto/id1341588054"],
["greythr","https://apps.apple.com/in/app/greythr-the-one-stop-hr-app/id959795880"],
["plus500","https://apps.apple.com/gb/app/plus500-trading/id417962622"],
["webmoney","https://apps.apple.com/br/app/webmoney-keeper/id524382727"],
["tbc-bank","https://apps.apple.com/ge/app/tbc-bank/id766598432"],
["cora","https://apps.apple.com/br/app/conta-pj-digital-cora/id1494750820"],
["coincheck","https://apps.apple.com/jp/app/%E3%82%B3%E3%82%A4%E3%83%B3%E3%83%81%E3%82%A7%E3%83%83%E3%82%AF-%E3%83%93%E3%83%83%E3%83%88%E3%82%B3%E3%82%A4%E3%83%B3-%E4%BB%AE%E6%83%B3%E9%80%9A%E8%B2%A8-%E6%9A%97%E5%8F%B7%E8%B3%87%E7%94%A3-%E5%8F%96%E5%BC%95%E3%82%A2%E3%83%97%E3%83%AA/id957130004"],
["icici-direct","https://apps.apple.com/in/app/icici-direct-stocks-f-o-mf-ipo/id1642076943"],
["bhim","https://apps.apple.com/in/app/bhim-bharats-own-payments-app/id1200315258"],
["mycams","https://apps.apple.com/in/app/mycams-mutual-fund-app/id877565416"],
["cowrywise","https://apps.apple.com/ng/app/cowrywise-save-invest-money/id1436590033"],
["piggyvest","https://apps.apple.com/ng/app/piggyvest-save-invest-today/id1263117994"],
["freee","https://apps.apple.com/jp/app/%E7%A2%BA%E5%AE%9A%E7%94%B3%E5%91%8A%E3%81%AFfreee-%E4%BC%9A%E8%A8%88%E3%82%BD%E3%83%95%E3%83%88-%E4%BC%9A%E8%A8%88%E3%82%A2%E3%83%97%E3%83%AA%E3%81%A7%E9%9D%92%E8%89%B2%E7%94%B3%E5%91%8A/id811207074"],
["inkind","https://apps.apple.com/us/app/inkind/id1153771822"],
["betterment","https://apps.apple.com/us/app/betterment-invest-save-money/id393156562"],
["mox","https://apps.apple.com/hk/app/mox-bank/id1505743481"],
["palmpay","https://apps.apple.com/ng/app/palmpay-smarter-way-to-bank/id1479656820"],
["brubank","https://apps.apple.com/ar/app/brubank-banco-digital/id1295202448"],
["toss","https://apps.apple.com/kr/app/%ED%86%A0%EC%8A%A4/id839333328"],
["beem","https://apps.apple.com/au/app/beem-digital-wallet/id1363864739"],
["prex","https://apps.apple.com/uy/app/prex-uruguay/id927400689"],
["green-dot","https://apps.apple.com/us/app/green-dot-mobile-banking/id6748213059"],
["ual","https://apps.apple.com/ar/app/ual%C3%A1/id1279808159"],
["etrade","https://apps.apple.com/us/app/e-trade-invest-trade-save/id313259740"],
["coinstats","https://apps.apple.com/us/app/coinstats-crypto-portfolio/id1247849330"]
];

// ---- cross-check against data-site/store-wave3-b.json (first 79 entries) ----
const wave3 = JSON.parse(fs.readFileSync(path.join(ROOT, 'data-site/store-wave3-b.json'), 'utf8'));
let mismatch = 0;
for (let i = 0; i < 79; i++) {
  const [slug, link] = ASK[i];
  const w = wave3[i];
  if (!w || w.slug !== slug || w.appStore !== link) {
    console.log(`MISMATCH at ${i}: ask=[${slug}] file=${w ? w.slug + ' ' + w.appStore : 'missing'}`);
    mismatch++;
  }
}
console.log(`ask entries: ${ASK.length}, wave3-b first-79 mismatches: ${mismatch}`);

// ---- merge fetched batches ----
const shots = {};
for (let n = 1; n <= 10; n++) {
  const p = path.join(ROOT, `_tmp/wave3b1/batch-${String(n).padStart(2, '0')}.json`);
  const data = JSON.parse(fs.readFileSync(p, 'utf8'));
  for (const [slug, urls] of Object.entries(data)) {
    if (shots[slug]) console.log(`WARN duplicate batch entry: ${slug}`);
    shots[slug] = urls;
  }
}
console.log(`batch slugs collected: ${Object.keys(shots).length}`);

// stray slugs in batches that are not in the ask list
for (const s of Object.keys(shots)) {
  if (!ASK.some(([slug]) => slug === s)) console.log(`WARN stray batch slug: ${s}`);
}

// ---- validation ----
const hostRe = /^https:\/\/is\d-ssl\.mzstatic\.com\/image\/thumb\/\S+$/;
const suffixRe = /\/(\d+x\d+bb|\d+x0w|0x0ss|source)\.(png|jpe?g|webp)$/i;
let bad = 0;
for (const [slug, urls] of Object.entries(shots)) {
  for (const u of urls) {
    if (!hostRe.test(u) || /AppIcon/i.test(u) || !suffixRe.test(u)) {
      console.log(`BAD URL for ${slug}: ${u}`);
      bad++;
    }
  }
}
console.log(`invalid URLs: ${bad}`);

// ---- build result ----
const records = ASK.map(([slug, appStore]) => {
  const list = (shots[slug] || [])
    .filter(u => hostRe.test(u) && !/AppIcon/i.test(u) && suffixRe.test(u));
  const seen = new Set();
  const screenshots = [];
  for (const u of list) { if (!seen.has(u)) { seen.add(u); screenshots.push(u); } }
  return { slug, appStore, googlePlay: null, screenshots: screenshots.slice(0, 3), logoUrl: null };
});

const linked = records.filter(r => r.screenshots.length > 0).length;
const nulls = records.length - linked;
const out = '[\n' + records.map(r => ' ' + JSON.stringify(r)).join(',\n') + '\n]\n';
const outPath = path.join(ROOT, 'data-site/store-links-wave3-b1-result.json');
fs.writeFileSync(outPath, out, 'utf8');
console.log(`written: ${outPath}`);
console.log(`records: ${records.length}, linked (non-empty screenshots): ${linked}, nulls (empty): ${nulls}`);
// count of apps with fewer than 3 screenshots
const few = records.filter(r => r.screenshots.length > 0 && r.screenshots.length < 3);
console.log(`apps with 1-2 screenshots: ${few.map(r => r.slug).join(', ') || 'none'}`);
const none = records.filter(r => r.screenshots.length === 0);
console.log(`apps with 0 screenshots: ${none.map(r => r.slug).join(', ') || 'none'}`);
