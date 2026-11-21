import re, html, sys

src = r'C:\Users\79517\AppData\Local\Temp\shs\bogle_337993_wb.html'
out = r'C:\Users\79517\AppData\Local\Temp\shs\bogle_337993.txt'

t = open(src, encoding='utf-8').read()
# phpBB: posts are in <div class="postbody"> with <div class="content">; author in <a class="username">
posts = re.findall(r'<div class="postbody">.*?<div class="content">(.*?)</div>', t, re.S)
authors = re.findall(r'class="username[^"]*">([^<]+)</a>', t)
dates = re.findall(r'postprofile'.join([]), t)

# dates: <time datetime="...">
times = re.findall(r'<time datetime="([^"]+)"', t)

lines = []
for i, p in enumerate(posts):
    txt = re.sub(r'<blockquote[^>]*>.*?</blockquote>', '[QUOTE]', p, flags=re.S)
    txt = re.sub(r'<[^>]+>', ' ', txt)
    txt = html.unescape(txt)
    txt = re.sub(r'\s+', ' ', txt).strip()
    a = authors[i] if i < len(authors) else '?'
    d = times[i] if i < len(times) else '?'
    lines.append('=== post %d | author: %s | time: %s' % (i, a, d))
    lines.append(txt[:1500])
    lines.append('')

with open(out, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))
print('posts:', len(posts), 'authors:', len(authors), 'times:', len(times))
