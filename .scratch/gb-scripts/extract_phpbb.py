"""Extract posts (author, date, text) from phpBB (Bogleheads/MMM style) HTML.
Usage: python extract_phpbb.py <in.html> <out.txt>
"""
import re
import sys
import html as html_mod


def clean(t):
    t = re.sub(r'<br\s*/?>', '\n', t)
    t = re.sub(r'</p>', '\n\n', t)
    t = re.sub(r'<[^>]+>', '', t)
    return html_mod.unescape(t).strip()


doc = open(sys.argv[1], encoding='utf-8', errors='replace').read()
m = re.search(r'<title>(.*?)</title>', doc, re.S)
title = html_mod.unescape(m.group(1)) if m else ''

# phpBB 3.x: <div class="postbody"> ... <div class="content">text</div>
# author: <a href="./memberlist.php?...">Name</a> inside <dl class="postprofile">
# date: <div class="postdate"> or in responsive-hide block
out = ['PAGE TITLE: ' + title, '=' * 80]

posts = re.split(r'<div class="postbody">', doc)
n = 0
for post in posts[1:]:
    cm = re.search(r'<div class="content">(.*?)</div>', post, re.S)
    if not cm:
        continue
    body = clean(cm.group(1))
    # author usually appears BEFORE postbody in postprofile; approximate:
    # look for memberlist link in the preceding chunk handled via global search instead
    n += 1
    dm = re.search(r'\b([A-Z][a-z]{2} [A-Z][a-z]{2} \d{1,2}, \d{4})\b', post)
    am = re.search(r'<a[^>]*memberlist[^>]*>([^<]+)</a>', post)
    if 'goodbudget' in body.lower() or 'eeba' in body.lower() or 'good budget' in body.lower():
        out.append('--- POST %d | author_in_post=%s | date_in_post=%s' % (n, am.group(1) if am else '?', dm.group(1) if dm else '?'))
        out.append(body[:2500])
        out.append('-' * 80)

# phpBB authors are in postprofile which precedes postbody; do a global pairing
blocks = re.findall(r'<div class="post profile[^"]*">(.*?)<div class="postbody">(.*?)<div class="back2top">', doc, re.S)
out.append('PROFILE-BODY PAIRS: %d' % len(blocks))
for prof, body_html in blocks:
    am = re.search(r'<a[^>]*memberlist[^>]*>([^<]+)</a>', prof)
    dm = re.search(r'\b([A-Z][a-z]{2} [A-Z][a-z]{2} \d{1,2}, \d{4})\b', prof)
    cm = re.search(r'<div class="content">(.*?)</div>', body_html, re.S)
    if not cm:
        continue
    body = clean(cm.group(1))
    low = body.lower()
    if 'goodbudget' in low or 'eeba' in low or 'good budget' in low:
        out.append('--- author=%s | date=%s' % (am.group(1) if am else '?', dm.group(1) if dm else '?'))
        out.append(body[:2500])
        out.append('-' * 80)

open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(out))
print('pairs:', len(blocks), 'postbodies:', n)
