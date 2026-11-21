"""Assemble data-site/opinions-raw/paypal.json from extracted source files.

Every quote is sliced from the source file where it was found and asserted
to occur verbatim in that file. Newlines inside quotes become single spaces.
"""
import json, re, sys, os

DL = sys.argv[1]
OUT = sys.argv[2]

def read(name):
    return open(os.path.join(DL, name), encoding='utf-8').read()

def norm(t):
    return re.sub(r'\s+', ' ', t).strip()

def slice_between(src, start, end, label):
    i = src.find(start)
    assert i >= 0, f'{label}: start marker not found'
    j = src.find(end, i)
    assert j >= 0, f'{label}: end marker not found'
    q = norm(src[i:j + len(end)])
    assert q in norm(src), f'{label}: quote not verbatim in source'
    return q

opinions = []

# ---------------- Reddit: r/personalfinance (Wayback-verified posts) ----------------
pf_fj = json.loads(read('pf_fj.json'))['body']
q = slice_between(pf_fj, 'PayPal tells you your purchase and transfer is protected.',
                  'was quite deceitful in their capabilities.', 'pf_fj')
opinions.append(dict(platform='reddit',
    url='https://www.reddit.com/r/personalfinance/comments/fj2a54/be_very_careful_when_using_paypal_for_payments/',
    author='at_wits_enddd', date='2020-03-15', quote=q, sentiment='negative',
    topic='seller protection / dispute resolution'))

pf_io = json.loads(read('pf_io.json'))['body']
q = slice_between(pf_io, 'When you buy from them, you will receive no correspondence',
                  'You can not reopen it.', 'pf_io')
opinions.append(dict(platform='reddit',
    url='https://www.reddit.com/r/personalfinance/comments/iodefc/a_new_to_me_paypal_scam_that_they_refuse_to/',
    author='fahrvergnuugen', date='2020-09-07', quote=q, sentiment='negative',
    topic='buyer protection / scam disputes'))

# ---------------- Reddit: r/smallbusiness (JSON-LD comments, Wayback-verified) ----------------
sb = read('rd_smallbiz_ld.tsv')
def sb_quote(author, start, end, label):
    for line in sb.splitlines():
        p = line.split('\t')
        if len(p) >= 4 and p[0] == author:
            text = p[3]
            return slice_between(text, start, end, label), p[1], p[2]
    raise AssertionError(f'{label}: author {author} not found')

q, d, _ = sb_quote('Reckoner08', "You don't.", 'before I got my lawyer involved to pursue the customer.', 'sb_reckoner')
opinions.append(dict(platform='reddit',
    url='https://www.reddit.com/r/smallbusiness/comments/136hy9y/tell_me_why_i_should_use_paypal_for_my/',
    author='Reckoner08', date=d, quote=q, sentiment='negative',
    topic='seller chargebacks / funds reversal'))

q, d, _ = sb_quote('honda50r', 'Paypal is super reputable.', "It's great for bookkeeping visibility.", 'sb_honda')
opinions.append(dict(platform='reddit',
    url='https://www.reddit.com/r/smallbusiness/comments/136hy9y/tell_me_why_i_should_use_paypal_for_my/',
    author='honda50r', date=d, quote=q, sentiment='positive',
    topic='business POS / bookkeeping'))

# ---------------- Reddit: r/paypal (live thread via Redlib mirror) ----------------
rp = json.loads(read('rp1.json'))
def rp_quote(author):
    for c in rp['comments']:
        if c['author'] == author and len(c['text']) > 60:
            return norm(c['text'])
    raise AssertionError(f'rp: {author} not found')

q = rp_quote('036654')
assert q.startswith('I like it.') and q.endswith('for 20 years.')
opinions.append(dict(platform='reddit',
    url='https://www.reddit.com/r/paypal/comments/1muks9u/am_i_the_only_one_who_actually_likes_paypal/',
    author='036654', date='2025-08-19', quote=q, sentiment='mixed',
    topic='overall reliability & support'))

q = rp_quote('Ariquitaun')
assert q.startswith('PayPal is great until') and q.endswith('not to get them back.')
opinions.append(dict(platform='reddit',
    url='https://www.reddit.com/r/paypal/comments/1muks9u/am_i_the_only_one_who_actually_likes_paypal/',
    author='Ariquitaun', date='2025-08-19', quote=q, sentiment='negative',
    topic='funds holds / account blocks'))

# ---------------- App Store ----------------
as_page = json.loads(read('as_reviews_lines.json')) if os.path.exists(os.path.join(DL, 'as_reviews_lines.json')) else None
as_sel = json.loads(read('as_sel.json')) if os.path.exists(os.path.join(DL, 'as_sel.json')) else None

as_texts = {o['author']: o for o in (as_sel or [])}

# AJK1993 quote verified on the live apps.apple.com page HTML
as_page_raw = read('as_page_flat.txt')
q = slice_between(as_page_raw, 'I’ve used PayPal for many years now.',
                  'to solve any conflict resolutions with 3rd parties sellers.', 'as_ajk')
opinions.append(dict(platform='appstore',
    url='https://apps.apple.com/us/app/paypal-easily-pay-or-get-paid/id283646709',
    author='AJK1993', date='2020-10-15', quote=q, sentiment='positive',
    topic='dispute resolution / security for buyers'))

# Jean DeJardon and asahersh verified in Apple's official customer-reviews RSS feed
rss = ''.join(read(f) for f in ('itunes_us.json', 'itunes_us_p4.json'))
q = slice_between(rss, 'First off it’s easier to pay with PayPal.',
                  'Also allows you to save multiple addresses.', 'as_jean')
opinions.append(dict(platform='appstore',
    url='https://itunes.apple.com/us/rss/customerreviews/id=283646709/sortBy=mostRecent/json',
    author='Jean DeJardon', date='2026-10-21', quote=q, sentiment='positive',
    topic='checkout convenience / receipt management'))

q = slice_between(rss, 'This is a $50 billion company,',
                  'Did you know you cannot link your business and personal account to the same app?', 'as_asa')
opinions.append(dict(platform='appstore',
    url='https://itunes.apple.com/us/rss/customerreviews/id=283646709/sortBy=mostRecent/json',
    author='asahersh', date='2026-11-11', quote=q, sentiment='negative',
    topic='app functionality / UX'))

# ---------------- Trustpilot (Wayback snapshot) ----------------
tp = json.loads(read('tp_all.json'))
tp_by = {o['author']: o for o in tp if o['author']}

q = slice_between(tp_by['Maria Chamberlin']['text'], 'Had two refused refunds',
                  "There's no such thing as buyer protection.", 'tp_maria')
opinions.append(dict(platform='trustpilot',
    url='http://web.archive.org/web/20260105065245/https://www.trustpilot.com/review/www.paypal.com',
    author='Maria Chamberlin', date='2026-01-01', quote=q, sentiment='negative',
    topic='buyer protection / refunds'))

q = slice_between(tp_by['Pamela Kelly']['text'], 'I disputed an unauthorized charge',
                  'They changed it to 1/3/25.', 'tp_pamela')
opinions.append(dict(platform='trustpilot',
    url='http://web.archive.org/web/20260105065245/https://www.trustpilot.com/review/www.paypal.com',
    author='Pamela Kelly', date='2026-01-04', quote=q, sentiment='negative',
    topic='fraud dispute handling'))

# ---------------- G2 (Wayback snapshot JSON-LD) ----------------
g2 = json.loads(read('g2_reviews.json'))
g2_by = {o['author']: o for o in g2}

q = slice_between(g2_by['Mohd S.']['text'], 'Honestly for me being as a Freelancer',
                  'sends payments automatically to the bank account that is attached.', 'g2_mohd')
opinions.append(dict(platform='g2',
    url='http://web.archive.org/web/20261108231612/https://www.g2.com/products/paypal/reviews',
    author='Mohd S.', date='2026-10-30', quote=q, sentiment='positive',
    topic='receiving international payments'))

q = slice_between(g2_by['Md Sharik A.']['text'], 'The biggest drawback for me',
                  'unexpected account freezes or transaction holds.', 'g2_sharik')
opinions.append(dict(platform='g2',
    url='http://web.archive.org/web/20261108231612/https://www.g2.com/products/paypal/reviews',
    author='Md Sharik A.', date='2026-10-30', quote=q, sentiment='mixed',
    topic='fees / currency conversion / account freezes'))

# ---------------- Forum: Bogleheads (Wayback-verified thread) ----------------
bh = read('bh_f8.txt')
q = slice_between(bh, 'I’ve used PayPal mostly for e-commerce transactions',
                  'protections offered by most credit cards.', 'bh_f8')
opinions.append(dict(platform='forum',
    url='https://www.bogleheads.org/forum/viewtopic.php?t=438050',
    author='f8andbethere', date='2024-08-24', quote=q, sentiment='neutral',
    topic='buyer protection overview (P2P comparison)'))

bh2 = read('bh_pj2.txt')
q = slice_between(bh2, 'In general they are all pretty much the same.',
                  'You can set TOTP and yubikey/passkey authentication mechanisms.', 'bh_pj')
opinions.append(dict(platform='forum',
    url='https://www.bogleheads.org/forum/viewtopic.php?t=438050',
    author='PersonalFinanceJam', date='2024-08-24', quote=q, sentiment='positive',
    topic='login security (TOTP / passkeys)'))

# ---------------- write ----------------
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(opinions, f, ensure_ascii=False, indent=1)
print('written:', len(opinions))
