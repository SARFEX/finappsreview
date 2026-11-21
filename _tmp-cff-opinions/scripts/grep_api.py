import re, sys
sys.stdout.reconfigure(encoding='utf-8')
raw = open(sys.argv[1], encoding='utf-8', errors='replace').read()
seen = set()
for m in re.finditer(r'/api/[^"\'\s\<>]*', raw):
    s = m.group(0)
    if s not in seen:
        seen.add(s); print(s)
print('--- review hrefs ---')
for m in re.finditer(r'[^"\'\s\<>]*review[^"\'\s\<>]*', raw, re.I):
    s = m.group(0)
    if ('/' in s or 'http' in s) and s not in seen and len(s) < 200:
        seen.add(s); print(s)
