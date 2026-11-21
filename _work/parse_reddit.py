import sys, re, html
from html.parser import HTMLParser

path = sys.argv[1]

class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.mode = None          # 'title','postbody','comment','author','time','score'
        self.buf = []
        self.depth = 0
        self.title = None
        self.post_author = None
        self.post_time = None
        self.post_body = []
        self.comments = []
        self.cur = None
        self.capture_depth = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get('class', '')
        if tag == 'title':
            self.mode = 'title'
        if 'expando' in cls and 'expando-collapse' not in cls and self.cur is None and not self.post_body:
            pass
        if cls == 'expando' and self.cur is None:
            self.mode = 'postbody'
        if tag == 'a' and cls == 'author' and self.cur is None:
            self.post_author = a.get('href','').replace('/user/','')
        if tag == 'time' and self.cur is None and self.post_time is None:
            self.post_time = a.get('datetime')
        if 'comment' in cls.split() and tag == 'div' and 'commentarea' not in cls:
            if a.get('data-type') == 'comment':
                self.cur = {'author': None, 'time': None, 'body': [], 'score': None, 'id': a.get('data-fullname','')}
        if self.cur is not None:
            if tag == 'a' and 'author' in cls and self.cur['author'] is None:
                self.cur['author'] = (a.get('href','') or '').replace('/user/','')
            if tag == 'time' and self.cur['time'] is None:
                self.cur['time'] = a.get('datetime')
            if 'score' in cls and 'unvoted' in cls and self.cur['score'] is None:
                self.cur['_capture'] = 'score'
            if 'md' in cls.split() and tag in ('div','blockquote'):
                self.cur['_capture'] = 'md'
                self.depth = 0
        if self.cur is not None and self.cur.get('_capture') == 'md':
            if tag == 'div' and 'md' not in cls.split():
                pass
            if tag in ('div',) and 'child' in cls:
                self.cur['_capture'] = None

    def handle_endtag(self, tag):
        if self.mode == 'title' and tag == 'title':
            self.title = html.unescape(''.join(self.buf)).strip()
            self.buf = []
            self.mode = None
        if self.cur is not None and self.cur.get('_capture') == 'md' and tag == 'div':
            # end md capture on first div close at same level is unreliable; keep simple
            self.cur['_capture'] = None
        if self.cur is not None and self.cur.get('_capture') == 'score' and tag == 'span':
            self.cur['_capture'] = None

    def handle_data(self, data):
        if self.mode == 'title':
            self.buf.append(data)
        if self.cur is not None and self.cur.get('_capture') == 'md':
            self.cur['body'].append(data)

    def close(self):
        super().close()

def main():
    with open(path, encoding='utf-8', errors='replace') as f:
        content = f.read()
    m = re.search(r'<div class="score unvoted"[^>]*>([^<]*)</div>', content)
    # Post body: search expando
    pm = re.search(r'<div class="expando"[^>]*>.*?<div class="md">(.*?)</div>\s*<div class="reportform', content, re.S)
    post_body = ''
    if pm:
        post_body = strip_tags(pm.group(1))
    # authors
    first_author = re.search(r'<a[^>]+class="author[^"]*"[^>]+href="/user/([^/"]+)"', content)
    times = re.findall(r'<time[^>]+datetime="([^"]+)"[^>]*title="([^"]*)"', content)
    comments = []
    # comment blocks: each entry has <div class="entry ..."> ... <div class="md"> ... </div>
    for cm in re.finditer(r'data-type="comment"[^>]*data-fullname="([^"]+)"', content):
        pass
    # Simpler: split by 'comment' entries
    blocks = re.split(r'<div class="comment ', content)[1:]
    for b in blocks:
        author = re.search(r'<a[^>]+class="author[^"]*"[^>]+href="/user/([^/"]+)"', b)
        t = re.search(r'<time[^>]+datetime="([^"]+)"', b)
        md = re.search(r'<div class="md">(.*?)(?:<div class="child"|<ul class="flat-list|</div>\s*<div class="child)', b, re.S)
        if md is None:
            md = re.search(r'<div class="md">(.*?)</div>', b, re.S)
        score = re.search(r'<span class="score unvoted"[^>]*>([^<]*)</span>', b)
        if author and md:
            comments.append({
                'author': author.group(1),
                'time': t.group(1) if t else None,
                'score': score.group(1).strip() if score else None,
                'body': strip_tags(md.group(1)),
            })
    import json
    out = {
        'title': re.search(r'<title>(.*?)</title>', content, re.S).group(1).strip() if re.search(r'<title>(.*?)</title>', content, re.S) else None,
        'post_author': first_author.group(1) if first_author else None,
        'post_time': times[0] if times else None,
        'post_body': post_body,
        'n_comments': len(comments),
        'comments': comments[:25],
    }
    print(json.dumps(out, ensure_ascii=False, indent=1))

def strip_tags(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

main()
