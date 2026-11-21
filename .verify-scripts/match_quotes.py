"""Anti-hallucination quote matcher.

Usage: python -I match_quotes.py <page-file> [<page-file> ...]
Reads a JSON file of {id: quote} pairs from stdin, normalizes each page
(lowercase, tags stripped, whitespace collapsed) and reports, for each quote,
whether any 8-word sequence of the quote appears in any page, plus author hits.
"""
import re
import html
import sys
import json

def norm_text(raw: str) -> str:
    t = re.sub(r'<script[^>]*>.*?</script>', ' ', raw, flags=re.S | re.I)
    t = re.sub(r'<style[^>]*>.*?</style>', ' ', t, flags=re.S | re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = html.unescape(t)
    return re.sub(r'\s+', ' ', t).lower()

def toks(q: str):
    return re.sub(r"[^\w$'’]+", ' ', q.lower()).split()

def first_hit(norm, q):
    tk = toks(q)
    for i in range(0, max(0, len(tk) - 7)):
        gram = ' '.join(tk[i:i + 8])
        if gram in norm:
            return gram
    # also try a shorter-but-still-8 check after stripping curly quotes
    return None

def main():
    quotes = json.loads(sys.stdin.read())
    pages = {}
    for p in sys.argv[1:]:
        with open(p, encoding='utf-8', errors='ignore') as f:
            pages[p] = norm_text(f.read())
    for qid, spec in quotes.items():
        q = spec['quote']
        hits = []
        for p, norm in pages.items():
            gram = first_hit(norm, q)
            if gram:
                hits.append((p, gram))
        authors = {}
        for a in spec.get('authors', []):
            authors[a] = [p for p, norm in pages.items() if a.lower() in norm]
        print(f"--- {qid}")
        if hits:
            for p, gram in hits:
                print(f"    8-gram HIT in {p}: \"{gram}\"")
        else:
            print("    NO 8-gram of the quote found in any provided page")
        for a, ps in authors.items():
            print(f"    author '{a}' present in: {ps or 'none'}")

if __name__ == '__main__':
    main()
