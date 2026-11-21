"""Extract post + comments (author, timestamp, text) from archived shreddit HTML.

Usage: python -I parse_shreddit.py <dir> <file...>
Reads only the files passed as arguments. Prints JSON to stdout.
"""
import json
import re
import sys
import os
from html import unescape

TAG_RE = re.compile(r'<(shreddit-comment|shreddit-post|time)\b([^>]*)>', re.I)
ATTR_RE = re.compile(r'([a-zA-Z:-]+)="([^"]*)"')
MD_RE = re.compile(r'<div[^>]*class="[^"]*\bmd\b[^"]*"[^>]*>(.*?)</div>\s*(?=<)', re.S)


def attrs(s):
    return dict(ATTR_RE.findall(s))


def strip_tags(html):
    # replace <p>, <br>, block ends with separators, then drop all tags
    html = re.sub(r'<(br|/p|/li|/h\d)[^>]*>', '\n', html, flags=re.I)
    html = re.sub(r'<[^>]+>', '', html)
    html = unescape(html)
    html = html.replace('\u200b', '')
    lines = [ln.strip() for ln in html.split('\n')]
    return '\n'.join(ln for ln in lines if ln)


def extract(path):
    s = open(path, encoding='utf-8', errors='replace').read()
    out = {'file': os.path.basename(path), 'post': None, 'comments': []}

    # ---- post ----
    m = re.search(r'<shreddit-post\b[^>]*>', s, re.I)
    if m:
        a = attrs(m.group(0))
        seg = s[m.end(): m.end() + 200000]
        mb = re.search(r'<div[^>]*slot="text-body"[^>]*>(.*?)</div>', seg, re.S)
        body = ''
        if mb:
            # take inner md
            mmd = re.search(r'<div[^>]*class="[^"]*\bmd\b[^"]*"[^>]*>(.*?)</div>', mb.group(1), re.S)
            body = strip_tags(mmd.group(1)) if mmd else strip_tags(mb.group(1))
        mt = re.search(r'<title>([^<]*)</title>', s)
        out['post'] = {
            'author': a.get('author'),
            'created': a.get('created-timestamp') or a.get('created_timestamp'),
            'title': unescape(mt.group(1)) if mt else None,
            'body': body[:1500],
        }

    # ---- comments: each opening tag up to next opening tag of same kind ----
    opens = [(m.start(), m.group(1), attrs(m.group(0)))
             for m in TAG_RE.finditer(s) if m.group(1).lower() == 'shreddit-comment']
    # only shreddit-comment tags (not -action-row etc.) - ensure exact tag name
    opens = []
    for m in re.finditer(r'<shreddit-comment\s', s, re.I):
        end = s.index('>', m.start())
        opens.append((m.start(), attrs(s[m.start(): end + 1])))
    for idx, (pos, a) in enumerate(opens):
        end = opens[idx + 1][0] if idx + 1 < len(opens) else min(len(s), pos + 20000)
        seg = s[pos: end]
        # author from attribute or inner a[href*=user]
        author = a.get('author')
        if not author:
            ma = re.search(r'/user/([A-Za-z0-9_\-\.]+)', seg)
            author = ma.group(1) if ma else None
        created = a.get('created-timestamp')
        if not created:
            mt = re.search(r'<time[^>]*datetime="([^"]+)"', seg)
            if mt:
                created = mt.group(1)
            else:
                ma2 = re.search(r'arialabel="[^"]*? ([0-9]+ (?:year|month|day|hour|minute)s? ago)"',
                                a.get('arialabel', '') + ' ' + seg)
                created = ma2.group(1) if ma2 else None
        mb = re.search(r'<div[^>]*slot="comment"[^>]*>(.*?)</div>\s*(?:</div>|<shreddit)', seg, re.S)
        text = ''
        if mb:
            mmd = re.search(r'<div[^>]*class="[^"]*\bmd\b[^"]*"[^>]*>(.*)', mb.group(1), re.S)
            text = strip_tags(mmd.group(1)) if mmd else strip_tags(mb.group(1))
        if text:
            out['comments'].append({
                'author': author,
                'created': created,
                'score': a.get('score'),
                'text': text[:1200],
            })
    return out


def main():
    d = sys.argv[1]
    result = []
    for f in sys.argv[2:]:
        result.append(extract(os.path.join(d, f)))
    if len(sys.argv) > 2 and sys.argv[2].endswith('.json') and ':' in sys.argv[2]:
        pass
    out_path = os.environ.get('PARSE_OUT')
    if out_path:
        with open(out_path, 'w', encoding='utf-8') as fh:
            fh.write(json.dumps(result, ensure_ascii=False, indent=1))
    else:
        print(json.dumps(result, ensure_ascii=True, indent=1))


if __name__ == '__main__':
    main()
