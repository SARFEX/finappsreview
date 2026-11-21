"""Anti-hallucination quote verification.
For each record in opinions JSON, check whether any 8-word sequence of the
quote occurs in the normalized text of the page it cites.
Two normalizations:
  strict: lowercase + collapse whitespace (+ unify typographic char variants)
  lax:    additionally strip all non-alphanumeric chars to spaces (punctuation
          insensitive), applied identically to quote and page text.
Usage: python -I verify.py <records.json> <map.json>
map.json: {"url": "path-to-page-file", ...}
"""
import json, re, sys, html

def norm(s):
    # unify typographic variants that are the same character logically
    s = (s.replace('\u2019', "'").replace('\u2018', "'")
          .replace('\u201c', '"').replace('\u201d', '"')
          .replace('\u2013', '-').replace('\u2014', '-')
          .replace('\u00a0', ' ').replace('\u200b', '')
          .replace('\u00e9', 'e'))
    s = s.lower()
    s = re.sub(r'\s+', ' ', s)
    return s.strip()

def norm_lax(s):
    s = norm(s)
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()

def html_to_text(raw):
    raw = re.sub(r'(?is)<!--.*?-->', ' ', raw)
    raw = re.sub(r'(?is)<(script|style|template|noscript)\b[^>]*>.*?</\1\s*>', ' ', raw)
    raw = re.sub(r'(?s)<[^>]+>', ' ', raw)
    raw = html.unescape(raw)
    return raw

def windows(words, n=8):
    return [' '.join(words[i:i+n]) for i in range(max(0, len(words)-n+1))]

def check(quote, page_text):
    q_s, p_s = norm(quote), norm(page_text)
    q_l, p_l = norm_lax(quote), norm_lax(page_text)
    hits_s = [w for w in windows(q_s.split()) if w in p_s]
    hits_l = [w for w in windows(q_l.split()) if w in p_l]
    return hits_s, hits_l

records = json.load(open(sys.argv[1], encoding='utf-8'))
mapping = json.load(open(sys.argv[2], encoding='utf-8'))

# cache page texts
page_cache = {}
for rec in records:
    url = rec['url']
    path = mapping[url]
    if path not in page_cache:
        raw = open(path, encoding='utf-8', errors='replace').read()
        page_cache[path] = (raw, html_to_text(raw))
    raw, text = page_cache[path]
    hits_s, hits_l = check(rec['quote'], text)
    author = rec.get('author', '')
    author_in_page = author and (norm(author) in norm(text) or norm_lax(author) in norm_lax(text))
    verdict = 'CONFIRMED' if hits_s or hits_l else 'NOT FOUND'
    print('=' * 100)
    print(f"author={author!r} platform={rec.get('platform')} url={url}")
    print(f"page_file={path}")
    print(f"author handle visible in page text: {author_in_page}")
    if hits_s:
        print(f"STRICT 8-word match: {hits_s[0]!r}  (+{len(hits_s)-1} more)")
    if hits_l:
        print(f"LAX    8-word match: {hits_l[0]!r}  (+{len(hits_l)-1} more)")
    if not hits_s and not hits_l:
        print("NO 8-word sequence of the quote found in page text")
    print(f"VERDICT: {verdict}")
