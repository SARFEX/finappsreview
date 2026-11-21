"""Extract verbatim comments mentioning Goodbudget from old.reddit HTML.

Writes results to a UTF-8 text file (console on Windows mangles UTF-8).
Usage: python extract_reddit.py <input.html> <output.txt>
"""
import re
import sys
import html as html_mod


def clean_text(raw: str) -> str:
    raw = re.sub(r'<br\s*/?>', '\n', raw)
    raw = re.sub(r'</p>', '\n\n', raw)
    raw = re.sub(r'<blockquote class="user-generated[^"]*">.*?</blockquote>', '', raw, flags=re.S)
    raw = re.sub(r'<[^>]+>', '', raw)
    raw = html_mod.unescape(raw)
    raw = re.sub(r'[ \t]+\n', '\n', raw)
    raw = re.sub(r'\n{3,}', '\n\n', raw)
    return raw.strip()


def extract(path_in: str, path_out: str):
    with open(path_in, encoding='utf-8', errors='replace') as f:
        doc = f.read()

    m2 = re.search(r'<title>(.*?)</title>', doc)
    page_title = html_mod.unescape(m2.group(1)) if m2 else ''

    out = []
    out.append('PAGE TITLE: ' + page_title)
    out.append('=' * 80)

    entries = re.split(r'<div class="entry unvoted">', doc)
    for i, entry in enumerate(entries[1:]):
        am = re.search(r'<a[^>]*class="author[^"]*"[^>]*>([^<]+)</a>', entry)
        author = html_mod.unescape(am.group(1)) if am else None
        tm = re.search(r'<time[^>]*datetime="([^"]+)"', entry)
        date = tm.group(1) if tm else None
        relm = re.search(r'<time[^>]*title="([^"]+)"', entry)
        rel = relm.group(1) if relm else None
        bm = re.search(r'<div class="md">(.*?)</div>\s*</div>', entry, re.S)
        body = clean_text(bm.group(1)) if bm else ''
        sm = re.search(r'<span class="score unvoted"[^>]*>([^<]*)</span>', entry)
        score = sm.group(1) if sm else ''

        low = body.lower()
        if 'goodbudget' in low or 'good budget' in low:
            out.append(f'--- ENTRY {i} | author={author} | date={date} | rel={rel} | score={score}')
            out.append(body)
            out.append('-' * 80)

    with open(path_out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))
    print('written', path_out, 'entries total:', len(entries) - 1)


if __name__ == '__main__':
    extract(sys.argv[1], sys.argv[2])
