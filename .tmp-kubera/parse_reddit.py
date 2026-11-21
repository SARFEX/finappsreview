import re, sys, html, json

def extract(path):
    h = open(path, encoding='utf-8', errors='ignore').read()
    # Post title
    t = re.search(r'<title>(.*?)</title>', h, re.S)
    print('TITLE:', html.unescape(t.group(1)).strip() if t else '?')
    # shreddit-comment blocks: <shreddit-comment ... author="name" ...>
    for m in re.finditer(r'<shreddit-comment\b([^>]*)>', h):
        attrs = m.group(1)
        def a(name):
            mm = re.search(name + r'="([^"]*)"', attrs)
            return mm.group(1) if mm else ''
        author = a('author=')
        # find the comment body div after this tag
        start = m.end()
        seg = h[start:start+20000]
        bodym = re.search(r'<div[^>]*class="[^"]*\bmd\b[^"]*"[^>]*>(.*?)</div>\s*</div>', seg, re.S)
        if not bodym:
            bodym = re.search(r'<div[^>]*slot="comment"[^>]*>(.*?)</div>', seg, re.S)
        if not bodym:
            continue
        body = bodym.group(1)
        body = re.sub(r'<[^>]+>', '', body)
        body = html.unescape(body).strip()
        body = re.sub(r'\s+', ' ', body)
        # created datetime attr inside segment
        dm = re.search(r'datetime="([^"]+)"', seg)
        print('=' * 60)
        print('AUTHOR:', author)
        print('DATETIME:', dm.group(1) if dm else '?')
        print('BODY:', body[:1200])

if __name__ == '__main__':
    extract(sys.argv[1])
