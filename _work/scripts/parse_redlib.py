"""Parse a Redlib thread HTML into post + comments (author, date, body)."""
import re, html, sys, json


def txt(x):
    x = re.sub(r'<br\s*/?>', '\n', x)
    x = re.sub(r'<p>', '\n', x)
    x = re.sub(r'</p>', '', x)
    x = re.sub(r'<li>', '\n- ', x)
    x = re.sub(r'<[^>]+>', '', x)
    x = html.unescape(x)
    x = re.sub(r'[ \t]+', ' ', x)
    x = re.sub(r'\n\s*\n+', '\n', x)
    return x.strip()


def parse(path):
    s = open(path, encoding='utf-8', errors='ignore').read()
    s = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', s)

    out = []
    # post
    m = re.search(r'class="post_title"[^>]*>\s*<a[^>]*>([^<]+)</a>', s)
    title = html.unescape(m.group(1)) if m else None
    m = re.search(r'<h1 class="post_title"[^>]*>([\s\S]*?)</h1>', s)
    if m:
        title = txt(m.group(1))
    auth = re.search(r'class="thread author"[\s\S]*?href="/user/([^"]+)"[\s\S]*?title="([^"]+)"', s)
    body = re.search(r'class="post_body"[^>]*>([\s\S]*?)</div>\s*(?:<p class="post_footer|<div class="post_footer)', s)
    post = {
        'title': title,
        'author': auth.group(1) if auth else None,
        'date': auth.group(2) if auth else None,
        'body': txt(body.group(1)) if body else None,
    }
    out.append(('POST', post))

    # comments: each <div id="XXXX" class="comment" ...> ... <details class="comment_right">
    for cm in re.finditer(r'<a class="comment_author[^"]*" href="/user/([^"]+)">u/[^<]*</a>'
                          r'[\s\S]*?<a href="[^"]*"[^>]*class="created" title="([^"]+)"'
                          r'[\s\S]*?<div class="comment_body[^"]*"[^>]*>([\s\S]*?)</div></div>\s*(?:<blockquote|</details>)', s):
        out.append(('COMMENT', {'author': cm.group(1), 'date': cm.group(2), 'body': txt(cm.group(3))}))
    return out


if __name__ == '__main__':
    for path in sys.argv[1:]:
        for kind, item in parse(path):
            print('====', kind)
            print(json.dumps(item, ensure_ascii=False))
