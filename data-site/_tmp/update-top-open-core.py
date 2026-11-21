import json, re, sys, glob

PATH = r'D:\Projects\finance-apps-directory\data-site\tops-content\top-open-core-business-accounting.json'
TOPS = r'D:\Projects\finance-apps-directory\data-site\tops.json'

with open(PATH, encoding='utf-8') as f:
    raw_old = f.read()
d = json.loads(raw_old)
old = json.loads(raw_old)
snapshot = {k: d.get(k) for k in ('slug', 'title', 'order', 'pricingModel', 'sources')}
old_top3_slugs = [t['slug'] for t in d['top3']]

DESCRIPTION = "ERPNext, Akaunting and Bigcapital lead open-core business accounting: free self-hosted double-entry cores, vendors earn on hosting and paid editions (November 2026)."

INTRO = ("ERPNext, Akaunting and Bigcapital are the best open-core business accounting apps for self-hosting: "
"each ships a genuinely free double-entry core \u2014 under GPL-3.0, a two-user BSL licence and AGPL-3.0 respectively \u2014 "
"while vendor revenue comes from hosting, paid editions or modules rather than from the bookkeeping itself. "
"ERPNext doubles as a full ERP whose accounting module spans financial statements, budgets, payroll and multi-currency books, "
"and its Frappe Cloud hosting starts at $5/month for a shared site because billing follows compute resources instead of headcount. "
"Akaunting is the dedicated small-business pick: a lean invoicing-and-expense core with published on-premise prices from $72 a year, "
"and release 3.3.0 shipped in October 2026. Bigcapital costs nothing to run \u2014 one Docker command stands up the AGPL-3.0 stack "
"that its developers position as a QuickBooks alternative, with v0.25.45 released on 23 October 2026. "
"TurboCASH, a GPL-2.0 Windows desktop package, remains the only fully offline route in the group. "
"Below the leaders come community editions of established ERP suites \u2014 metasfresh, Axelor, Compiere, Etendo, Openbravo and Flectra \u2014 "
"where the free code is real but commercial terms start at roughly \u20ac35 per user per month for Axelor's enterprise edition "
"and \u20ac79 per month for metasfresh support. OrangeHRM, TimeTrex, IceHRM and Horilla close the list: their payroll and time modules "
"touch the accounting stack, yet none keeps double-entry books, which is why they rank last. "
"Every price and release detail above was collected from vendor pricing pages and public repositories in November 2026.")

WHY = ("The case for open-core accounting is control without licence fees: every entry here lets a small business run real "
"double-entry books on its own infrastructure for free, while vendor revenue attaches to hosting, support, commercial "
"editions or optional modules instead of the core ledger.")

FAQ = [
 {"q": "How does the open-core model work in these accounting apps?",
  "a": ("In practice it means you may self-host the complete accounting core at no charge, while the vendor earns elsewhere. ERPNext is GPL-3.0 software "
        "with paid Frappe Cloud hosting from $5/month; Akaunting distributes a free self-hosted edition under a Business "
        "Source Licence and sells Premium-to-Ultimate plans plus App Store modules; Bigcapital is entirely free today "
        "because its managed cloud has not launched. In all three, bookkeeping itself never requires a licence fee.")},
 {"q": "Which picks are free without user or volume caps?",
  "a": ("ERPNext, Bigcapital and TurboCASH impose no user, company or invoice caps on the free core. The exception is "
        "Akaunting: its BSL licence limits free production use to two users, one company and 1,000 invoices, with each "
        "release converting to GPLv3 four years after publication. None of the three leaders charges per-user licence "
        "fees; hosting, support contracts and paid modules are the only potential costs.")},
 {"q": "Can any of these run fully offline?",
  "a": ("Only TurboCASH runs fully offline. It is a Windows desktop package under GPL-2.0 that keeps ledgers on the local "
        "machine with no server or internet connection required. Everything else in this rating is a server-based web "
        "application: you install ERPNext, Akaunting, Bigcapital or an ERP community edition on your own infrastructure "
        "\u2014 or buy the vendor's hosted plan \u2014 and work through a browser.")},
 {"q": "How do hosting costs compare with per-user SaaS pricing?",
  "a": ("The leading picks avoid per-seat charges: Frappe Cloud bills ERPNext by compute resources \u2014 shared site plans "
        "from $5/month, server plans from $20/month \u2014 and Akaunting's self-hosted plans are flat annual licences "
        "starting at $72/year. Per-user pricing survives at the heavier end: the enterprise edition of Axelor lists at "
        "about \u20ac35 per user monthly in public catalogues, and metasfresh quotes support from \u20ac79/month plus managed cloud from \u20ac249/month.")},
 {"q": "Why do HR systems such as OrangeHRM appear in an accounting ranking?",
  "a": ("They qualified because payroll and time tracking are part of the accounting stack, and all four \u2014 OrangeHRM, "
        "TimeTrex, IceHRM and Horilla \u2014 are open-source products with those modules. They sit at the bottom because none "
        "performs double-entry bookkeeping or produces financial statements. If you need actual books, the tools for the "
        "job are ERPNext, Akaunting, Bigcapital or TurboCASH higher up this list.")},
]

TOP3 = [
 {"slug": "erpnext",
  "whyHere": ("ERPNext earns the top spot because it is the only entry here that covers a whole accounting department for free: "
              "double-entry ledgers, budgets, payroll, multi-currency books, bank reconciliation, expense claims and timesheets "
              "are all documented in the official manuals, and the software stays free under GPL-3.0. Release v16.54.0 on "
              "6 November 2026 confirms active development, and monetization sits in hosting \u2014 Frappe Cloud bills by compute "
              "resources, not users, with shared sites from $5 a month and dedicated servers from $20 a month."),
  "strengths": [
    "The entire accounting stack \u2014 financial statements, budgets, invoicing, expense claims, timesheets, bank reconciliation, multi-currency books and client payments \u2014 ships inside the free GPL-3.0 core rather than as paid add-ons.",
    "One codebase for every screen: native mobile apps were retired in December 2021 in favour of the responsive browser interface, so there is no second product drifting out of date.",
    "Hosting economics are published and usage-based \u2014 Frappe Cloud's 'pay only for what you use, and not per user' model prices shared sites at $5/month and dedicated servers from $20/month (November 2026)."],
  "lacked": ("An ERP is inherently heavy rather than a lightweight ledger: plan for a technical setup or a partner during "
             "implementation, country localizations trail commercial suites, and phones get the web interface only \u2014 there is no native app.")},
 {"slug": "akaunting",
  "whyHere": ("Akaunting is the specialist pick for small businesses that want bookkeeping without an ERP: invoices, expenses, "
              "income, transactions and double-entry reports \u2014 balance sheet, general ledger, trial balance \u2014 in one lean web "
              "app, with every paid price published openly. The self-hosted Standard edition is free under a Business Source "
              "Licence capped at two users, one company and 1,000 invoices, and every release converts to GPLv3 four years "
              "after publication. Momentum continues: 3.3.0 shipped in October 2026 and the repository has passed 10k GitHub stars."),
  "strengths": [
    "A complete public price list for the on-premise editions: Premium $72/year, Elite $168/year, Ultimate $684/year, plus lifetime licences at $756, $1,764 and $7,224 \u2014 no 'contact sales' gating.",
    "Paid modules keep the core lean: the Budgets app costs $60/year self-hosted and requires Double Entry, so you extend only the functions you switch on.",
    "The whole app runs in a browser tab against your own server (PHP 8.2+), and a REST API covers integrations."],
  "lacked": ("The free edition is not unlimited \u2014 its BSL licence stops at two users, one company and 1,000 invoices \u2014 "
             "budgeting and payroll arrive as paid App Store modules, and there are no native mobile or desktop clients, "
             "only the web interface.")},
 {"slug": "bigcapital",
  "whyHere": ("Bigcapital is the zero-licence-cost entry, officially positioned by its own developers as a free self-hosted "
              "QuickBooks alternative: free double-entry bookkeeping whose toolset spans invoicing, bills, payments, "
              "expenses, inventory and a chart of accounts, with reports running from the balance sheet to cash flow, all "
              "under AGPL-3.0. Deployment is a single Docker "
              "command and the code moves quickly \u2014 v0.25.45 was released on 23 October 2026 and the repository was pushed "
              "on 7 November 2026. Its managed cloud is still announced as 'coming soon', so every feature currently runs "
              "on your own infrastructure."),
  "strengths": [
    "Reporting matches what a bookkeeper needs day to day \u2014 the general ledger, trial balance, balance sheet, profit & loss statement and cash flow view \u2014 and official documentation also covers bank reconciliation, inventory and multi-currency handling.",
    "One Docker command stands up the complete AGPL-3.0 stack at no licence cost, with a headless API available for integrations.",
    "High development velocity: release v0.25.45 on 23 October 2026 and repository pushes as recent as 7 November 2026."],
  "lacked": ("There is no managed option to hand operations to yet: Bigcapital's hosted service remains at the 'coming "
             "soon' stage without a price list, the early-adopter plan has been retired, and little public information "
             "exists about deployment scale \u2014 updates and backups stay with you.")},
]

# --- apply changes, preserving key order and unchanged keys ---
newd = {}
for k in d.keys():
    if k == 'description': newd[k] = DESCRIPTION
    elif k == 'intro': newd[k] = INTRO
    elif k == 'faq': newd[k] = FAQ
    elif k == 'why': newd[k] = WHY
    elif k == 'top3':
        newd[k] = []
        for oldt, newt in zip(d['top3'], TOP3):
            assert oldt['slug'] == newt['slug'], 'top3 slug mismatch'
            newd[k].append({'slug': oldt['slug'], 'whyHere': newt['whyHere'],
                            'strengths': newt['strengths'], 'lacked': newt['lacked']})
    else: newd[k] = d[k]

# --- validations ---
errors = []
wc = lambda s: len(s.split())
if not (70 <= len(DESCRIPTION) <= 170): errors.append(f'description {len(DESCRIPTION)} chars not in 70..170')
intro_words, intro_chars = wc(INTRO), len(INTRO)
if intro_words < 200: errors.append(f'intro {intro_words} words < 200')
if intro_chars < 200: errors.append(f'intro {intro_chars} chars < 200')
if not (3 <= len(FAQ) <= 5): errors.append(f'faq has {len(FAQ)} questions')
for i, f_ in enumerate(FAQ):
    if not (40 <= wc(f_['a']) <= 80): errors.append(f'faq[{i}] answer {wc(f_["a"])} words not in 40..80')
if INTRO.lstrip().lower().startswith('looking for'): errors.append('intro starts like other tops')

# forbidden keys unchanged
for k, v in snapshot.items():
    if newd.get(k) != v: errors.append(f'forbidden key changed: {k}')
if [t['slug'] for t in newd['top3']] != old_top3_slugs: errors.append('top3 slugs changed')
if list(newd.keys()) != list(d.keys()): errors.append('key order changed')

# no gambling vocabulary anywhere
gam_re = re.compile(r'\b(casino|poker|slot\b|slots\b|betting|bets\b|wager\w*|gambling|lottery|bookmaker)\b', re.I)
for f_ in FAQ:
    if gam_re.search(f_['a']): errors.append('gambling term in faq')
for txt in (DESCRIPTION, INTRO, WHY, json.dumps(TOP3)):
    if gam_re.search(txt): errors.append('gambling term in texts')

# 12-gram overlap vs all tops.json entries + all tops-content files
tok = lambda s: re.sub(r'[^a-z0-9 ]', ' ', s.lower()).split()
def grams(s, n=12):
    t = tok(s); return {' '.join(t[i:i+n]) for i in range(len(t)-n+1)}
corpus = {}
td = json.load(open(TOPS, encoding='utf-8'))
for t in td:
    corpus[t['slug']] = grams(json.dumps(t, ensure_ascii=False))
for p in glob.glob(r'D:\Projects\finance-apps-directory\data-site\tops-content\*.json'):
    if p != PATH:
        corpus['content:' + p.split('\\')[-1]] = grams(open(p, encoding='utf-8').read())
my_grams = grams(json.dumps({'description': DESCRIPTION, 'intro': INTRO, 'why': WHY,
                             'faq': FAQ, 'top3': TOP3}, ensure_ascii=False))
overlaps = []
for name, g in corpus.items():
    hit = my_grams & g
    if hit: overlaps.append((name, len(hit), sorted(hit)))

out = json.dumps(newd, indent=1, ensure_ascii=False) + '\n'
if errors:
    print('VALIDATION FAILED:'); [print(' -', e) for e in errors]; sys.exit(1)

with open(PATH, 'w', encoding='utf-8', newline='\n') as f:
    f.write(out)

print('OK: written', PATH)
print('description chars:', len(DESCRIPTION), '(70..170)')
print('intro words:', intro_words, '| intro chars:', intro_chars)
print('faq questions:', len(FAQ), '| answer words:', [wc(f_['a']) for f_ in FAQ])
print('unchanged: slug/order/top3 slugs/pricingModel/sources/title:', all(newd[k] == snapshot[k] for k in snapshot), [t['slug'] for t in newd['top3']])
print('12-gram overlaps with other tops/content files:', overlaps if overlaps else 'none')
