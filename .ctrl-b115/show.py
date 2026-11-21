import io
t = io.open(r"D:\Projects\finance-apps-directory\.ctrl-b115\report.txt", encoding="utf-8", errors="replace").read()
print(ascii(t)[:200])
