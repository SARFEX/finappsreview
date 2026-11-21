"""Convert a JS object-literal blob (unquoted keys, single quotes) to JSON.

Usage: python -I jslit_to_json.py <input.html> <output.json>
Extracts AF_initDataCallback(...) blobs from the Play Store page and dumps parsed JSON blobs.
"""
import json
import re
import sys
import os


def convert(text):
    """Rewrite a JS literal string into valid JSON, char by char."""
    out = []
    i, n = 0, len(text)
    in_str = False
    quote = None
    while i < n:
        c = text[i]
        if in_str:
            if c == '\\':
                nxt = text[i + 1]
                # normalize escapes; keep unicode escapes as-is
                if nxt == 'x':
                    # \xNN -> \u00NN
                    out.append('\\u00' + text[i + 2:i + 4])
                    i += 4
                    continue
                out.append(c)
                out.append(nxt)
                i += 2
                continue
            if c == quote:
                out.append('"')
                in_str = False
                i += 1
                continue
            if c == '"':
                out.append('\\"')
                i += 1
                continue
            out.append(c)
            i += 1
            continue
        # not in string
        if c in ("'", '"'):
            in_str = True
            quote = c
            out.append('"')
            i += 1
            continue
        if c.isalpha() or c == '_' or c == '$':
            # bare identifier: keys only (true/false/null handled below)
            j = i
            while j < n and (text[j].isalnum() or text[j] in '_$'):
                j += 1
            word = text[i:j]
            if word in ('true', 'false', 'null'):
                out.append(word)
            else:
                out.append('"%s"' % word)
            i = j
            continue
        out.append(c)
        i += 1
    return ''.join(out)


def main():
    html_path, out_path = sys.argv[1], sys.argv[2]
    s = open(html_path, encoding='utf-8', errors='replace').read()
    blobs = re.findall(r"AF_initDataCallback\((\{.*?\})\);", s, re.S)
    results = []
    for b in blobs:
        try:
            fixed = convert(b)
            d = json.loads(fixed)
            results.append({'key': d.get('key'), 'data': d.get('data')})
        except Exception as e:
            results.append({'error': str(e), 'raw_prefix': b[:100]})
    with open(out_path, 'w', encoding='utf-8') as fh:
        json.dump(results, fh, ensure_ascii=False, indent=1)
    print('blobs:', len(results), 'errors:', sum(1 for r in results if 'error' in r))


if __name__ == '__main__':
    main()
