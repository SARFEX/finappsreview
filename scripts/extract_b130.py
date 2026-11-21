import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

path = sys.argv[1]
pats = sys.argv[2:]
h = open(path, encoding="utf-8", errors="ignore").read()
print("HTML len", len(h))
h2 = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
h2 = re.sub(r"<style.*?</style>", " ", h2, flags=re.S)
t = re.sub(r"<[^>]+>", " ", h2)
t = re.sub(r"\s+", " ", t)
for pat in pats:
    ms = re.findall(r".{0,70}" + pat + r".{0,110}", t, flags=re.I)
    seen = set()
    n = 0
    for x in ms:
        k = x[:60]
        if k in seen:
            continue
        seen.add(k)
        print(x)
        print("---")
        n += 1
        if n >= 6:
            break
