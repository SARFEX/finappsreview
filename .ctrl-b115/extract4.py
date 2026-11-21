import re, io
t_gd = io.open("wb_gd.html", encoding="utf-8", errors="replace").read()
t_ad = io.open("wb_addi.html", encoding="utf-8", errors="replace").read()
t_iz = io.open("wb_izipay.html", encoding="utf-8", errors="replace").read()

def strip(seg): return " ".join(re.sub(r'<[^>]+>', ' ', seg).split())

# Data safety section context for GD
for m in re.finditer(r'Data safety', t_gd):
    i = m.start()
    print("GD Data safety ctx:", strip(t_gd[i:i+1400])[:800]); print("---")
    break

# Updated on / requires Android
for label, t in [("GD", t_gd), ("ADDI", t_ad), ("IZI", t_iz)]:
    upd = re.findall(r'Updated on</div><div[^>]*>([^<]{2,20})', t) + re.findall(r'([\w]{3} \d{1,2}, \d{4})"\],\[', t)[:2]
    android = re.findall(r'(?:Requires Android|Requiere Android)[^0-9]{0,20}(\d\.\d)', t)
    ver = re.findall(r'(\d+\.\d+\.\d+|\d+\.\d+)</div><div class="[A-Za-z0-9 ]*">Varies', t)
    langs = re.findall(r'"(Spanish \(Latin America\)","English \(United States\)[^"]*)"', t)
    rel = re.findall(r'"((?:May|Aug|Jan|Feb|Mar|Apr|Jun|Jul|Sep|Oct|Nov|Dec) \d{1,2}, \d{4})"', t)
    print(label, "| updated:", upd[:3], "| android:", android[:2], "| releases:", rel[:3])
print("IZI langs:", re.findall(r'Spanish \(Latin America\)[^\]]{0,60}', t_iz)[:2])
# developer names on page
print("GD dev tokens:", set(re.findall(r'(Green Dot [A-Za-z]+(?: [A-Za-z]+)?)', t_gd))) 
print("ADDI dev tokens:", set(re.findall(r'(addimobile|ADDI[ A-Za-z]*)', t_ad)))
