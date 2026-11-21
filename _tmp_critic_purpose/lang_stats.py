import re, io, sys, os, html as htmlmod

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE = 'D:/Projects/finance-apps-directory/site/dist/top'
SLUGS = ['top-best-budgeting-apps', 'top-free-offline-finance-trackers', 'top-crypto-tax-services']

def load(slug):
    h = open(os.path.join(BASE, slug, 'index.html'), encoding='utf-8').read()
    h = re.sub(r'<script.*?</script>', '', h, flags=re.S)
    h = re.sub(r'<style.*?</style>', '', h, flags=re.S)
    return h

def sentences(text):
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z0-9\'“])', text)
    return [p for p in parts if p.strip()]

def wc(s):
    return len(re.findall(r"[\w'’₽¥₹€£\-]+", s))

def syllables(word):
    w = word.lower()
    n = len(re.findall(r'[aeiouy]+', w))
    if w.endswith('e') and n > 1:
        n -= 1
    return max(1, n)

def flesch(text):
    sents = sentences(text)
    words = re.findall(r"[\w'’\-]+", text)
    if not sents or not words:
        return 0.0
    return 206.835 - 1.015 * (len(words)/len(sents)) - 84.6 * (sum(syllables(w) for w in words)/len(words))

def analyze(name, text, indent='   '):
    sents = sentences(text)
    lens = [wc(s) for s in sents]
    if not lens:
        print(indent + name + ': empty'); return
    avg = sum(lens)/len(lens)
    print(f'{indent}{name}: {len(sents)} sent, avg {avg:.1f}w, max {max(lens)}w, >35w: {sum(1 for l in lens if l>35)}, Flesch {flesch(text):.0f}')
    for l, s in zip(lens, sents):
        if l > 40:
            print(f'{indent}   [{l}w] {s[:110]}...')

def clean(seg):
    t = htmlmod.unescape(re.sub(r'<[^>]+>', ' ', seg))
    return re.sub(r'\s+', ' ', t).strip()

for slug in SLUGS:
    h = load(slug)
    print('=====', slug)
    m = re.search(r'<p class="lead"[^>]*>(.*?)</p>', h, flags=re.S)
    analyze('INTRO (p.lead)', clean(m.group(1)))
    # app cards: h3.name ... span.desc ... then <p>
    cards = re.findall(r'<h3 class="name"[^>]*>(.*?)</h3>(.*?)(?=<h3 class="name"|$)', h, flags=re.S)
    for cm in cards:
        name = clean(cm[0])
        block = cm[1]
        dm = re.search(r'<span class="desc"[^>]*>(.*?)</span>', block, flags=re.S)
        desc = clean(dm.group(1)) if dm else ''
        # whyHere paragraph: first <p> after the desc span
        rest = block[dm.end():] if dm else block
        pm = re.search(r'<p[^>]*>(.*?)</p>', rest, flags=re.S)
        why = clean(pm.group(1)) if pm else ''
        print(f'  --- {name}')
        analyze('blurb(desc)', desc, '      ')
        analyze('whyHere', why, '      ')
    print()
