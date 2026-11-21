import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

raw = open('.verify-tmp/gplay_earnin.html', encoding='utf-8', errors='ignore').read()
print('page size:', len(raw))
for probe in ['aaron steinke', 'A Google user', 'jokers', 'overdrawn my account',
              'login issues', 'constantly dropping my limit', 'hit and miss']:
    print(f'probe {probe!r}:', probe.lower() in raw.lower())

ids = re.finditer(r'\["([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})",\["([^"]+)",\[', raw)
pat = re.compile('"((?:[^"\\\\]|\\\\.){40,1200})"')
n = 0
for m in ids:
    n += 1
    chunk = raw[m.start():m.start() + 2600]
    texts = pat.findall(chunk)
    texts = [t for t in texts if ' ' in t and 'http' not in t and 'googleusercontent' not in t]
    print(f"--- entry {m.group(1)[:8]} author={m.group(2)!r}")
    for t in texts[:4]:
        print('    ', t[:230])
print('total embedded review-ish entries:', n)
