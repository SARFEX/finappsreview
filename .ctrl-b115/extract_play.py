import re, io, sys

def info(fn, label):
    try:
        t = io.open(fn, encoding="utf-8", errors="replace").read()
    except Exception as e:
        print(label, "READ FAIL", e); return
    print("==", label, "len", len(t))
    # ratings count pattern
    for m in set(re.findall(r'([\d.,]+)\s*(?:starRatings|ratings|ratingsCount)', t[:400000])):
        pass
    stars = re.findall(r'"ratingValue":\s*"?([\d.,]+)"?', t)
    counts = re.findall(r'"ratingCount":\s*"?([\d.,]+)"?', t)
    arialabels = re.findall(r'aria-label="([^"]*[Ss]tar[^"]*)"', t)[:5]
    downloads = re.findall(r'"?([\d.,]+[KM]\+)"?\s*(?:downloads|Downloads)', t)[:5]
    updated = re.findall(r'Updated on\s*<[^>]*>([^<]+)<', t)[:3] + re.findall(r'"?(\d{1,2}/\d{1,2}/\d{2,4})"?\s*Updated', t)[:3]
    name = re.findall(r'<title[^>]*>([^<]+)</title>', t)[:2]
    print(" ratingValue:", stars[:6])
    print(" ratingCount:", counts[:6])
    print(" aria-labels:", arialabels)
    print(" downloads:", downloads)
    print(" updated:", updated)
    print(" title:", name)

info("wb_gd.html", "GreenDot legacy com.cardinalcommerce.greendot (2025-10-12)")
info("wb_addi.html", "Addi com.addimobile (2026-08-16)")
info("wb_izipay.html", "Izipay pe.izipay.apps.izipay (2023-10-22)")
