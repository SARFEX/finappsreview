import json, io, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = 'D:/Projects/finance-apps-directory'
groups = json.load(io.open(ROOT + '/data-site/compare-groups.json', encoding='utf-8'))
g = [x for x in groups if x['top'] == 'top-expense-report-scanners'][0]
cards = {c['slug']: c for c in g['cards']}

TEXTS = [
 {
  "a": "dext", "b": "expensify",
  "why": "Choose Dext if the job is digitizing client receipts and invoices into accounting software; choose Expensify if you want scanning plus approvals, reimbursements and corporate cards in one freemium platform. Dext (formerly Receipt Bank) takes documents photographed or emailed in, extracts the data and flows it into accounting systems — business plans start at about $31.50/month for 5 users and 250 documents, and accounting practices pay $17.70–$25.64 per client/month with a 10-client minimum. Expensify opens free instead: Submit costs individuals nothing and includes unlimited SmartScan, Collect runs $5 per member monthly, Control $18 on annual billing, with report approval, ACH reimbursements, the Expensify Card, invoicing and bill pay on top for teams in 200+ countries. A third split: Expensify's card marks the product open-source; Dext's does not.",
  "verdict": "Dext is built for accounting and bookkeeping firms that turn client receipts and invoices into clean data inside their accounting stack. Expensify is built for individuals starting on a free plan and companies that want approvals, reimbursements, cards and invoicing under per-member pricing.",
  "keyDifferences": [
    "Free plan: Expensify's Submit costs individuals nothing and includes unlimited SmartScan; Dext's listed plans are all paid, opening at about $31.50/month for 5 users and 250 documents",
    "Practice pricing: Dext quotes accounting firms $17.70–$25.64 per client/month with a 10-client minimum; Expensify prices per member — Collect $5, Control $18 on annual billing",
    "Toolset: Expensify bundles report approval, ACH reimbursements, its corporate card, invoicing and bill pay; Dext concentrates on capture with autoCategorization and multiCurrency",
    "Source code: Expensify's card marks it open-source; Dext's does not"
  ],
  "pickAIf": "you are an accounting or bookkeeping practice that digitizes client receipts and invoices into accounting systems, priced per document plan or per client.",
  "pickBIf": "you want a free individual plan with unlimited SmartScan and per-member pricing from $5 for approvals, reimbursements, corporate cards and invoicing.",
  "description": "Dext vs Expensify: a document pipeline for accounting firms from about $31.50/month, or freemium Expensify with free SmartScan, approvals and cards from $5."
 },
 {
  "a": "expensify", "b": "shoeboxed",
  "why": "For scanning receipts yourself at little or no cost, Expensify is the fit; for hands-off paper handling, Shoeboxed, whose staff digitize what you mail in. Expensify's SmartScan is unlimited even on the free Submit plan for individuals, with Collect at $5 per member monthly and Control at $18 on annual billing, wrapped in report approval, ACH reimbursements, its corporate card, invoicing and bill pay. Shoeboxed instead sells flat tiers of $9, $29, $79 and $179 monthly: paper receipts travel in a prepaid Magic Envelope, get scanned and categorized by humans, and come back as IRS-ready reports for freelancers and small businesses. One more difference: Expensify's card lists it as open-source while Shoeboxed's does not.",
  "verdict": "Freelancers who want free unlimited SmartScan, and teams paying $5–$18 per member for approvals, reimbursements, cards and invoicing, fit Expensify. Freelancers and small businesses buried in paper receipts who want them mailed away and categorized by humans fit Shoeboxed.",
  "keyDifferences": [
    "Scan labor: Shoeboxed's prepaid Magic Envelope outsources scanning and categorization to its own staff; Expensify's SmartScan does the reading inside its app",
    "Free tier: Expensify's Submit is free for individuals with unlimited SmartScan; Shoeboxed is paid-only, with tiers from $9 to $179 monthly",
    "Beyond scanning: Expensify adds report approval, ACH reimbursements, its corporate card, invoicing and bill pay; Shoeboxed adds autoCategorization, charts and IRS-ready output",
    "Source code: Expensify's card lists it as open-source; Shoeboxed's does not"
  ],
  "pickAIf": "you want unlimited self-scanning on a free plan, with room to grow into approvals, reimbursements and corporate cards at $5–$18 per member.",
  "pickBIf": "you want to mail paper receipts in a prepaid envelope and receive human-categorized, IRS-ready expense reports without operating a scanner.",
  "description": "Expensify vs Shoeboxed: scan receipts yourself in a free app with SmartScan, or mail paper away for human digitization into IRS-ready reports from $9 monthly."
 },
 {
  "a": "ramp", "b": "sap-concur",
  "why": "Price splits this pair first: Ramp's base package — cards and platform — is free, while SAP Concur starts near $7 per expense report on Base and $11 on Plus. Ramp earns on card interchange instead of subscriptions and asks $15/user/month plus a platform fee only for Plus, supplying unlimited virtual and physical cards, travel and bill pay with AI savings detection claiming an average 5%. SAP Concur answers with enterprise travel expense, request and invoice management wired deep into SAP ERP/S/4HANA and the wider financial stack, plus Premium priced by quote. Ramp's cards are issued in four regions — US, Canada, UK, EEA — and its Enterprise tier supports local currency in 30+ countries.",
  "verdict": "Ramp works for businesses in its four card regions that want corporate cards, travel and bill pay with AI-flagged savings and no subscription. SAP Concur works for enterprises that need travel, requests and invoices integrated with SAP ERP/S/4HANA and accept per-report billing.",
  "keyDifferences": [
    "Billing model: Ramp's cards and platform cost nothing at base level — interchange fees fund it — and Plus is $15/user/month on top of a platform fee; SAP Concur prices per report: about $7 on Base, $11 on Plus, Premium by quote",
    "Cards included: Ramp ships unlimited virtual and physical cards in four regions (US, Canada, UK, EEA); SAP Concur's package centers on reports, corporate travel and invoice processing",
    "Enterprise systems: SAP Concur carries deep integration with SAP ERP/S/4HANA and other financial systems; Ramp remains a standalone spend platform with an AI assistant",
    "Card regions: Ramp's Enterprise tier supports local currency in 30+ countries; SAP Concur's Premium tier is custom-priced through its sales team"
  ],
  "pickAIf": "your business sits in Ramp's four card regions and you want free spend management with unlimited cards, travel, bill pay and AI-flagged savings.",
  "pickBIf": "your enterprise needs travel, request and invoice management integrated with SAP ERP/S/4HANA and accepts billing per expense report.",
  "description": "Ramp vs SAP Concur: a free card-first spend platform with AI savings detection, or enterprise T&E billed at about $7–$11 per expense report inside SAP ERP."
 },
 {
  "a": "dext", "b": "ramp",
  "why": "Dext extracts receipt and invoice data into accounting systems; Ramp runs employee spending through unlimited corporate cards — a capture pipeline against card-first spend control. Dext, once known as Receipt Bank, takes documents photographed or emailed in and sells subscriptions from about $31.50/month (5 users, 250 documents), with accounting practices paying $17.70–$25.64 per client/month. Ramp's base package is free because the company earns on card interchange, with Plus at $15/user/month plus a platform fee, AI savings detection claiming an average 5%, and cards issued in four regions: US, Canada, UK and EEA.",
  "verdict": "Bookkeeping and accounting firms digitizing client documents are Dext's home ground. US, Canadian, British and EEA companies that want spending governed at the card level on a free platform are Ramp's.",
  "keyDifferences": [
    "Core workflow: Dext extracts data from photographed or emailed documents and flows it into accounting systems; Ramp tracks spending at the source via unlimited virtual and physical cards",
    "Revenue and plans: Ramp's platform is free on the base package (Plus $15/user/month plus platform fee) on interchange earnings; Dext charges from about $31.50/month or $17.70–$25.64 per client/month",
    "Geography: Ramp issues cards only in four regions — US, Canada, UK, EEA — with Enterprise supporting local currency in 30+ countries; Dext names no regional gate",
    "Intelligence: Ramp lists an AI assistant and savings detection with a claimed average 5%; Dext lists autoCategorization and multiCurrency extraction"
  ],
  "pickAIf": "you are a bookkeeping or accounting practice whose job is extracting client documents into accounting software with multiCurrency support.",
  "pickBIf": "you run a US, Canadian, British or EEA business and want employees on corporate cards with free base software and AI savings detection.",
  "description": "Dext vs Ramp: extract client documents into accounting software from about $31.50/month, or run spending through unlimited corporate cards on a free platform."
 },
 {
  "a": "ramp", "b": "shoeboxed",
  "why": "A team spending on company cards and a freelancer with a shoebox of paper receipts need different machines: Ramp controls spending at the card level, Shoeboxed digitizes mailed paper into IRS-ready reports. Ramp supplies unlimited virtual and physical cards, travel and bill pay; the base package costs nothing since Ramp monetizes interchange, and Plus runs $15/user/month with a platform fee added, while AI savings detection claims an average 5%. Shoeboxed charges flat monthly tiers of $9, $29, $79 or $179: paper goes out in a prepaid Magic Envelope, humans scan and categorize it, and IRS-ready reports come back for freelancers and small businesses.",
  "verdict": "Ramp earns its keep wherever spending needs controlling at the source — cards, travel and bill pay on a free platform for teams in its four card regions. Shoeboxed earns its keep wherever paper piles up, turning mailed receipts into human-categorized, IRS-ready reports.",
  "keyDifferences": [
    "Cost base: Shoeboxed sells fixed subscriptions of $9, $29, $79 or $179 monthly; Ramp's platform and cards come free at base level, with the Plus tier at $15/user/month on top of a platform fee",
    "Paper vs plastic: Shoeboxed's prepaid Magic Envelope outsources scanning and categorization to humans; Ramp captures receipts digitally inside a card-first expense flow",
    "What you get: Ramp bundles unlimited virtual and physical cards, travel, bill pay and AI savings detection claiming an average 5%; Shoeboxed bundles autoCategorization, charts and IRS-ready reports",
    "Intended buyer: Ramp targets businesses in its four card regions (US, Canada, UK, EEA); Shoeboxed targets freelancers and small businesses directly"
  ],
  "pickAIf": "your company spends on corporate cards in Ramp's four regions and wants AI-surfaced savings plus travel and bill pay with no subscription.",
  "pickBIf": "you want paper receipts scanned and categorized by humans into IRS-ready reports at flat monthly tiers starting at $9.",
  "description": "Ramp vs Shoeboxed: corporate cards, travel and bill pay on a free spend platform, or mailed paper receipts turned into IRS-ready reports from $9 monthly."
 },
 {
  "a": "dext", "b": "sap-concur",
  "why": "Dext meters documents, SAP Concur meters expense reports — choose Dext for a bookkeeping capture pipeline, SAP Concur for enterprise travel and invoice management tied to SAP ERP/S/4HANA. Dext (formerly Receipt Bank) flows photographed or emailed receipts and invoices into accounting systems, billing from about $31.50/month for 5 users and 250 documents, or $17.70–$25.64 per client/month for practices with a 10-client minimum, and up to 20% off for annual payment. SAP Concur covers travel expense, requests and invoice processing, and its deep ties run to SAP ERP/S/4HANA plus other financial systems; pricing sits at roughly $7 per expense report on Base, $11 on Plus and custom quotes for Premium. Feature lists diverge too: Dext adds autoCategorization and multiCurrency; SAP Concur adds invoicing and an AI assistant.",
  "verdict": "Dext goes to accounting and bookkeeping firms moving client documents into accounting software, priced by plan size or client count. SAP Concur goes to enterprises whose corporate travel, requests and invoices must plug into SAP ERP/S/4HANA under per-report billing.",
  "keyDifferences": [
    "Meter: Dext bills per plan (about $31.50/month, 5 users, 250 documents) or per client ($17.70–$25.64 with a 10-client minimum); SAP Concur counts expense reports — roughly $7 on Base, $11 on Plus, Premium negotiated with sales",
    "Integrations: SAP Concur connects deeply to SAP ERP/S/4HANA and other financial systems; Dext flows into the accounting systems bookkeeping firms already run",
    "Coverage: SAP Concur spans travel, requests and invoice processing for enterprises; Dext specializes in receipt and invoice capture with autoCategorization and multiCurrency",
    "Annual discount: Dext cuts up to 20% for annual payment; SAP Concur's Premium tier has no published rate — sales quotes it per configuration"
  ],
  "pickAIf": "you are an accounting practice digitizing client receipts and invoices into accounting software, wanting practice pricing and up to 20% off annually.",
  "pickBIf": "you manage enterprise travel, requests and invoices that must integrate deeply with SAP ERP/S/4HANA under per-report pricing.",
  "description": "Dext vs SAP Concur: capture documents into accounting software from about $31.50/month, or enterprise T&E at about $7–$11 per expense report with SAP ERP."
 },
 {
  "a": "sap-concur", "b": "shoeboxed",
  "why": "SAP Concur is enterprise travel-and-expense infrastructure; Shoeboxed is a paper-digitization service for freelancers — the scale and the workflows differ accordingly. SAP Concur — acquired by SAP for $8.3 billion in 2014 and billed by its card as the largest player in the T&E segment — handles corporate travel, expense requests and invoice processing, sitting deep inside SAP ERP/S/4HANA-class systems, at about $7 per expense report on Base and $11 on Plus, with Premium priced case by case. Shoeboxed keeps pricing flat — $9, $29, $79 or $179 monthly — and turns mailed paper receipts into categorized, IRS-ready reports: the prepaid Magic Envelope puts human scanners on the paper.",
  "verdict": "Large organizations with corporate travel, requests and invoices that must sit inside SAP ERP/S/4HANA belong with SAP Concur. Freelancers and small businesses holding paper receipts that should become IRS-ready reports belong with Shoeboxed.",
  "keyDifferences": [
    "Price shape: SAP Concur bills per expense report (about $7 Base, $11 Plus, Premium via sales); Shoeboxed charges flat monthly plans of $9, $29, $79 or $179",
    "Buyer scale: SAP Concur is an enterprise travel-and-invoice system acquired by SAP for $8.3 billion in 2014; Shoeboxed is built for freelancers and small businesses",
    "Who touches the paper: Shoeboxed's Magic Envelope puts human scanners on mailed receipts; SAP Concur captures receipts digitally and routes them through report approval",
    "System ties: SAP Concur's card lists deep SAP ERP/S/4HANA integration and connections to other financial systems; Shoeboxed's end product is IRS-ready reports for tax filing"
  ],
  "pickAIf": "your organization runs corporate travel, requests and invoices and needs them wired into SAP ERP/S/4HANA with per-report billing.",
  "pickBIf": "you are a freelancer or small business that wants paper receipts mailed away, scanned by humans, and returned as IRS-ready reports.",
  "description": "SAP Concur vs Shoeboxed: enterprise travel and invoice management with SAP ERP integration at about $7–$11 per report, or human-scanned reports from $9."
 },
 {
  "a": "dext", "b": "shoeboxed",
  "why": "Where should a scanned receipt end up: inside accounting software, or in an IRS-ready report? Dext — the former Receipt Bank — takes photographed or emailed documents, extracts the data and flows it into accounting systems, with plans from about $31.50/month (5 users, 250 documents) and practice pricing at $17.70–$25.64 per client/month. Shoeboxed instead closes the loop on paper: receipts can be mailed in a prepaid Magic Envelope for human scanning and categorization, returning IRS-ready reports on tiers of $9–$179 monthly for freelancers and small businesses. Dext leans on autoCategorization and multiCurrency extraction; Shoeboxed lists autoCategorization and charts among its output.",
  "verdict": "Accounting and bookkeeping firms that pipeline client documents straight into accounting systems should run with Dext. Freelancers and small businesses who want paper receipts physically mailed away for human scanning should run with Shoeboxed.",
  "keyDifferences": [
    "End destination: Dext flows extracted document data into accounting systems; Shoeboxed finishes the workflow with IRS-ready expense reports",
    "Hands on paper: Shoeboxed's prepaid Magic Envelope outsources scanning and categorization to humans; Dext expects documents photographed or emailed in",
    "Plan shape: Dext starts at about $31.50/month (5 users, 250 documents) with practices at $17.70–$25.64 per client/month; Shoeboxed runs flat tiers of $9–$179/month",
    "Feature extras: Dext lists autoCategorization and multiCurrency; Shoeboxed lists autoCategorization plus reports and charts"
  ],
  "pickAIf": "you are an accounting practice that pipelines client receipts and invoices into accounting systems with multiCurrency extraction.",
  "pickBIf": "you want to mail paper receipts away for human scanning and get back IRS-ready categorized reports at flat monthly rates from $9.",
  "description": "Dext vs Shoeboxed: extract receipts into accounting systems from about $31.50/month, or mail paper in for human scanning into IRS-ready reports from $9."
 },
]

# ---------- constraint validation (mirrors tools/apply-compare-pairs.mjs) ----------
probs = []
for t in TEXTS:
    k = f"{t['a']}-vs-{t['b']}"
    if len(t['why'].strip()) < 140: probs.append(f"{k}: why <140 ({len(t['why'].strip())})")
    if len(t['verdict'].strip()) < 80: probs.append(f"{k}: verdict <80 ({len(t['verdict'].strip())})")
    kd = [x.strip() for x in t['keyDifferences']]
    if not (2 <= len(kd) <= 4): probs.append(f"{k}: keyDifferences count {len(kd)}")
    for x in kd:
        if len(x) < 25: probs.append(f"{k}: keyDiff <25 ({len(x)})")
    if len(t['pickAIf'].strip()) < 30: probs.append(f"{k}: pickAIf <30")
    if len(t['pickBIf'].strip()) < 30: probs.append(f"{k}: pickBIf <30")
    d = t['description'].strip()
    if not (150 <= len(d) <= 160): probs.append(f"{k}: description len {len(d)}")
    if '…' in d or '...' in d: probs.append(f"{k}: description contains ellipsis")

# first-4-words uniqueness
def words(s): return re.findall(r"[a-z0-9']+", str(s or '').lower())
starts = [' '.join(words(t['why'])[:4]) for t in TEXTS]
if len(set(starts)) != len(starts): probs.append(f"starter collision: {starts}")

# descriptions unique
descs = [t['description'] for t in TEXTS]
if len(set(descs)) != len(descs): probs.append("duplicate description")

# amount attribution: every $ amount in why+verdict must exist in one of the two cards
for t in TEXTS:
    corpus = cards[t['a']]['priceDetails'] + ' ' + cards[t['a']]['descriptionShort'] + ' ' + \
             cards[t['b']]['priceDetails'] + ' ' + cards[t['b']]['descriptionShort']
    txt = t['why'] + ' ' + t['verdict']
    for m in re.findall(r'\$[\d.,]+', txt):
        amt = m.rstrip('.,')
        if amt not in corpus: probs.append(f"{t['a']}-vs-{t['b']}: amount not in cards: {amt}")

# ---------- 12-gram simulation against full corpus (mirrors tools/check-uniqueness.mjs) ----------
pairs = json.load(io.open(ROOT + '/data-site/compare-pairs.json', encoding='utf-8'))
tops = json.load(io.open(ROOT + '/data-site/tops.json', encoding='utf-8'))
newByKey = {}
for t in TEXTS:
    newByKey[tuple(sorted((t['a'], t['b'])))] = {
        'why': t['why'], 'verdict': t['verdict'],
        'keyDifferences': t['keyDifferences'], 'pickAIf': t['pickAIf'], 'pickBIf': t['pickBIf']}
pages = []
for p in pairs:
    key = tuple(sorted((p['aSlug'], p['bSlug'])))
    src = newByKey.get(key, p)
    text = ' '.join([src.get('why',''), src.get('verdict',''), ' '.join(src.get('keyDifferences') or []), src.get('pickAIf',''), src.get('pickBIf','')])
    pages.append((f"compare:{'-vs-'.join(sorted((p['aSlug'], p['bSlug'])))}", text))
for t in tops:
    text = ' '.join([t.get('intro',''), t.get('why',''), ' '.join(f.get('a','') for f in t.get('faq') or [])])
    pages.append((f"top:{t['slug']}", text))

MY = {f"compare:{'-vs-'.join(sorted((t['a'], t['b'])))}" for t in TEXTS}
grams = {}
for key, text in pages:
    w = words(text)
    for i in range(len(w) - 11):
        grams.setdefault(' '.join(w[i:i+12]), set()).add(key)
offend = {}
for gm, ks in grams.items():
    if len(ks) > 1:
        for k in ks:
            offend.setdefault(k, []).append((gm, sorted(ks)))
for k in MY:
    for gm, ks in offend.get(k, []):
        probs.append(f"12-gram collision on {k}: '{gm}' shared with {ks}")

# starter rule: same 4-word why starter in >=4 pairs of same category
appcat = {}
apps = json.load(io.open(ROOT + '/database/apps.json', encoding='utf-8'))
for a in apps: appcat[a['slug']] = a.get('category') or 'unknown'
starters = {}
for (key, text), p in zip(pages[:len(pairs)], pairs):
    s = ' '.join(words(text)[:4])
    if len(words(s)) < 4: continue
    cat = appcat.get(p['aSlug'], 'unknown')
    starters.setdefault((cat, s), []).append(key)
for (cat, s), lst in starters.items():
    if len(lst) >= 4 and any(k in MY for k in lst):
        probs.append(f"starter rule: category '{cat}' starter '{s}' used by {lst}")

print("PROBLEMS:" if probs else "ALL CLEAN")
for p in probs: print(" -", p)
if not probs:
    out = {"top": "top-expense-report-scanners", "texts": TEXTS}
    with io.open(ROOT + '/data-site/compare-texts/top-expense-report-scanners.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print("WROTE package with", len(TEXTS), "texts")
