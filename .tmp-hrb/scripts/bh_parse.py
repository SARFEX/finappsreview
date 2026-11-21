import re, html, sys

h = open('D:/Projects/finance-apps-directory/.tmp-hrb/fetch/bh_461893.html', encoding='utf-8', errors='ignore').read()
# phpBB: posts in <div class="content">; author in <a class="username"> or postprofile
posts = re.findall(r'<div class="post bg\d?[^\"]*"[^>]*>.*?<div class="inner">(.*?)</div>\s*</div>\s*</div>', h, re.S)
if not posts:
    posts = re.findall(r'<div class="content">(.*?)</div>', h, re.S)
print('posts found:', len(posts), file=sys.stderr)
authors = re.findall(r'class="username[^"]*"[^>]*>([^<]+)</a>', h)
print('authors:', authors[:20], file=sys.stderr)
dates = re.findall(r'<time datetime="([^"]+)"', h)
print('dates:', dates[:20], file=sys.stderr)

for i, p in enumerate(posts):
    txt = re.sub(r'<blockquote[^>]*>.*?</blockquote>', '[QUOTE]', p, flags=re.S)
    txt = re.sub(r'<[^>]+>', ' ', txt)
    txt = html.unescape(txt)
    txt = re.sub(r'\s+', ' ', txt).strip()
    if len(txt) > 40:
        print('=' * 90)
        print(f'POST {i} (date={dates[i] if i < len(dates) else "?"}, author={authors[i] if i < len(authors) else "?"})')
        print(txt[:800])
