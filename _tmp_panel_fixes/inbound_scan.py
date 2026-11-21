import re, os, collections, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

new6 = [
    "top-best-multiuser-finance-apps", "top-best-cashflow-forecast-apps",
    "top-best-bill-reminder-apps", "top-best-ai-finance-assistants",
    "top-best-retirement-planning-apps", "top-best-credit-score-apps",
]
inb = collections.defaultdict(collections.Counter)
link_re = re.compile(r'href="(/(?:app|category|compare|top|articles)/[^"]*)"')
top_re = re.compile(r"^/top/(top-[a-z0-9-]*)/?$")
base = os.getcwd()
for root, dirs, files in os.walk("."):
    for fn in files:
        if not fn.endswith(".html"):
            continue
        full = os.path.join(root, fn)
        p = os.path.relpath(full, base).replace(os.sep, "/")
        src = p.rsplit("/index.html", 1)[0].strip("./") or "/"
        with open(full, encoding="utf-8", errors="replace") as f:
            h = f.read()
        for href in set(link_re.findall(h)):
            m = top_re.match(href)
            if m and m.group(1) in new6:
                grp = src.split("/")[0] if "/" in src else "root"
                inb[m.group(1)][grp] += 1
for s in new6:
    print(s, dict(inb[s]))
