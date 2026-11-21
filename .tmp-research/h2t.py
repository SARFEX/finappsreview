import re, sys, html
p = sys.argv[1]
s = open(p, encoding='utf-8', errors='ignore').read()
s = re.sub(r'<script[\s\S]*?</script>', ' ', s, flags=re.I)
s = re.sub(r'<style[\s\S]*?</style>', ' ', s, flags=re.I)
s = re.sub(r'<noscript[\s\S]*?</noscript>', ' ', s, flags=re.I)
s = re.sub(r'<[^>]+>', ' ', s)
s = html.unescape(s)
s = re.sub(r'[ \t]+', ' ', s)
s = re.sub(r'\n\s*\n+', '\n', s)
print(s.strip())
