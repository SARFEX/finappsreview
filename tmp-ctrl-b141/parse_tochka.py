import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
html = open("D:/Projects/finance-apps-directory/tmp-ctrl-b141/tochka_app.html", encoding="utf-8", errors="ignore").read()
for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
    href, text = m.group(1), re.sub(r'<[^>]+>', ' ', m.group(2))
    text = re.sub(r'\s+', ' ', text).strip()
    if re.search(r'ios|android|rustore|app ?store|google ?play|appgallery|galaxy|apk|приложени', text + ' ' + href, re.I):
        print(repr(href[:120]), '=>', repr(text[:80]))
