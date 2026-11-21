import re, io
for fn, label in [("wb_izipay.html","IZIPAY 2023"), ("wb_gd.html","GREENDOT 2025"), ("wb_addi.html","ADDI 2026")]:
    t = io.open(fn, encoding="utf-8", errors="replace").read()
    print("=====", label)
    m = re.findall(r'\[?\[\["([\d.,]+)"\],\s*\[\["?([\d.,]+)"?\]?\]?,?\s*(?:\[\["[\d.,]+"\]\])?', t)
    stars = re.findall(r'Rated ([\d.]+) stars? out of five stars', t)
    print(" rated-patterns:", set(stars))
    # star + count pairs like [3.1, [543]]
    pairs = re.findall(r'\[(\d\.\d+),\s*\[\[?(\d+)', t)
    print(" pairs:", pairs[:10])
    ds = re.findall(r'"(\d+[.,]?\d*[KM+]*)\+"', t)
    print(" plus-numbers:", sorted(set(ds))[:15])
    if label != "IZIPAY 2023":
        dsafety = re.findall(r'Data safety', t)
        shared = re.findall(r'Data shared', t)
        collected = re.findall(r'Data collected', t)
        print(" data safety blocks:", len(dsafety), "shared:", len(shared), "collected:", len(collected))
        i = t.find('Data shared')
        if i > 0:
            seg = re.sub(r'<[^>]+>', ' ', t[i:i+1500])
            print(" shared-context:", " ".join(seg.split())[:600])
        noShare = 'No data shared' in t
        print(" 'No data shared' present:", noShare)
