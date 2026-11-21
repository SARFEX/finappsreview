import html.parser, re, io, sys

class P(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = io.StringIO()
        self.skip = 0
        self.block = {'p','h1','h2','h3','h4','h5','h6','li','tr','td','th','div','section','article','blockquote','figcaption','dt','dd'}
    def handle_starttag(self, tag, attrs):
        if tag in ('script','style','noscript','svg'):
            self.skip += 1
        if tag in self.block:
            self.out.write('\n')
        if tag in ('h1','h2','h3','h4','h5','h6'):
            self.out.write('\n[' + tag.upper() + '] ')
        if tag == 'li':
            self.out.write('\n- ')
    def handle_endtag(self, tag):
        if tag in ('script','style','noscript','svg'):
            self.skip = max(0, self.skip - 1)
        if tag in self.block:
            self.out.write('\n')
    def handle_data(self, d):
        if not self.skip:
            self.out.write(d)

src, dst = sys.argv[1], sys.argv[2]
raw = open(src, encoding='utf-8', errors='replace').read()
p = P()
p.feed(raw)
txt = p.out.getvalue()
txt = re.sub(r'[ \t\xa0]+', ' ', txt)
txt = re.sub(r'\n\s*\n+', '\n', txt)
open(dst, 'w', encoding='utf-8').write(txt)
print(dst, len(txt))
