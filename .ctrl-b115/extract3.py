import re, io
def ctx(t, needle, span=700, n=2):
    out=[]
    start=0
    for _ in range(n):
        i = t.find(needle, start)
        if i<0: break
        seg = re.sub(r'<[^>]+>', ' ', t[max(0,i-200):i+span])
        out.append(" ".join(seg.split())[:400])
        start = i+1
    return out

t_gd = io.open("wb_gd.html", encoding="utf-8", errors="replace").read()
print("GD 'No data shared':")
for c in ctx(t_gd, "No data shared"): print("  •", c)
print("GD downloads ctx:")
for c in ctx(t_gd, "5M+"): print("  •", c)
print("GD 'Downloads':")
for c in ctx(t_gd, "Downloads", n=2): print("  •", c)

t_ad = io.open("wb_addi.html", encoding="utf-8", errors="replace").read()
print("ADDI 5M+ ctx:")
for c in ctx(t_ad, "5M+"): print("  •", c)
print("ADDI 'Data shared' region:")
for c in ctx(t_ad, "Data shared", n=1): print("  •", c)
print("ADDI contains 'share these data types':", "share these data types" in t_ad)
for c in ctx(t_ad, "share these data types", n=1): print("  •", c)

t_iz = io.open("wb_izipay.html", encoding="utf-8", errors="replace").read()
print("IZI 100,000+ ctx:")
for c in ctx(t_iz, "100,000"): print("  •", c)
print("IZI star-aria:", re.findall(r'aria-label="[^"]*(?:estrellas|stars)[^"]*"', t_iz)[:6])
print("IZI '3,1'/'3.1' occurrences:", len(re.findall(r'3[.,]1(?![0-9])', t_iz)))
