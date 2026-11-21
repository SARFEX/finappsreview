import sys, json, re, html

def norm_tokens(s):
    s = re.sub(r'\\u2019', "'", s)
    s = re.sub(r'\\u2018', "'", s)
    s = re.sub(r'\\u201c', '"', s)
    s = re.sub(r'\\u201d', '"', s)
    s = re.sub(r'\\u([0-9a-fA-F]{4})', ' ', s)
    s = html.unescape(s)
    s = s.lower()
    s = s.replace('\u2019', "'").replace('\u2018', "'")
    return re.findall(r'[a-z0-9]+', s)

def norm_text(s):
    s = re.sub(r'\\u2019', "'", s)
    s = re.sub(r'\\u([0-9a-fA-F]{4})', ' ', s)
    s = html.unescape(s)
    s = s.lower()
    s = re.sub(r'\s+', ' ', s)
    return s

def longest_run(qtok, ptoks):
    """Longest contiguous run of quote tokens found in page token stream."""
    n = len(qtok)
    if n == 0:
        return 0
    pset = set(ptoks)
    if not all(t in pset for t in qtok):
        # some token absent entirely -> max possible run limited, still compute
        pass
    maxk = 0
    for k in range(min(n, 60), 0, -1):
        if k <= maxk:
            break
        grams = set()
        for i in range(len(ptoks) - k + 1):
            grams.add(tuple(ptoks[i:i+k]))
        for start in range(0, n - k + 1):
            if tuple(qtok[start:start+k]) in grams:
                maxk = k
                break
        if maxk >= k:
            continue
    return maxk

def load_pages(paths):
    pages = {}
    for p in paths:
        with open(p, 'r', encoding='utf-8', errors='replace') as f:
            pages[p] = f.read()
    return pages

def main():
    quotes_path = sys.argv[1]
    sources = {}
    args = sys.argv[2:]
    i = 0
    while i < len(args):
        tag = args[i]
        paths = args[i+1].split(',')
        sources[tag] = load_pages(paths)
        i += 2

    with open(quotes_path, 'r', encoding='utf-8') as f:
        records = json.load(f)

    # Precompute page token streams per tag (concatenated)
    ptoks = {}
    ptxt = {}
    for tag, pages in sources.items():
        allt, allx = [], []
        for p, txt in pages.items():
            allt.append(norm_tokens(txt))
            allx.append(norm_text(txt))
        ptoks[tag] = [t for tl in allt for t in tl]
        ptxt[tag] = ' ||| '.join(allx)

    print("== 8-GRAM MATCH RESULTS ==")
    for idx, rec in enumerate(records, 1):
        qtok = norm_tokens(rec['quote'])
        results = []
        for tag in sources:
            run = longest_run(qtok, ptoks[tag])
            if run >= min(8, len(qtok)):
                results.append(f"{tag}:RUN={run}")
        status = "CONFIRMED-8GRAM" if results else "NOT-FOUND"
        print(f"[{idx}] {rec['platform']:10s} author={rec['author'][:28]:28s} len={len(qtok):3d} -> {status} {'; '.join(results)}")

    # Reddit: per-author matching from arctic JSON bodies
    print("\n== REDDIT PER-AUTHOR CHECK (arctic archive bodies) ==")
    for tag, pages in sources.items():
        for p, txt in pages.items():
            if 'arctic' not in p:
                continue
            try:
                data = json.loads(txt).get('data') or []
            except Exception as e:
                print(f"{p}: JSON parse error {e}")
                continue
            byauthor = {}
            dates = {}
            for it in data:
                a = it.get('author') or '[null]'
                b = it.get('body') or ''
                byauthor.setdefault(a, []).append(b)
                d = it.get('created_datetime') or it.get('created_utc') or ''
                dates.setdefault(a, d)
            print(f"--- {p}: {len(data)} comments, {len(byauthor)} authors")
            for rec_i, rec in enumerate(records, 1):
                if rec['platform'] != 'reddit':
                    continue
                url = rec['url']
                # map record to file by thread id
                m = re.search(r'/comments/([a-z0-9]+)/', url)
                if not m or m.group(1) not in p:
                    continue
                a = rec['author']
                bodies = byauthor.get(a.lstrip('u/'), None)
                if not bodies:
                    print(f"[{rec_i}] author {a}: NOT PRESENT in {p}")
                    continue
                combined = ' \n '.join(bodies)
                run = longest_run(norm_tokens(rec['quote']), norm_tokens(combined))
                print(f"[{rec_i}] author {a}: found, {len(bodies)} comment(s), created={dates.get(a)}; longest_quote_run={run} (quote len {len(norm_tokens(rec['quote']))})")

if __name__ == '__main__':
    main()
