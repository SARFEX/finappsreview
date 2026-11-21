import json, io

PATH = r"D:\Projects\finance-apps-directory\data\apps\batch-b115.json"
with io.open(PATH, encoding="utf-8") as f:
    batch = json.load(f)
by_slug = {r["slug"]: r for r in batch}

LATIN_A = "\u0434\u0430\u0442\u0061"   # 'дат' + latin 'a'
CYR_A   = "\u0434\u0430\u0442\u0430"   # 'дата' (all cyrillic)

def fix(slug, key):
    r = by_slug[slug]
    v = r[key]
    if LATIN_A in v:
        r[key] = v.replace(LATIN_A, CYR_A)
        return True
    return False

ok1 = fix("bold", "descriptionLong")
ok2 = fix("wompi", "descriptionShort")
print("bold descriptionLong fixed:", ok1)
print("wompi descriptionShort fixed:", ok2)

# rephrase notes that quoted the typo word
b = by_slug["bold"]["verificationNotes"]
old_b = b
b = b.replace(
    "исправлены две опечатки в descriptionLong (латинская 'a' в слове 'датaфоны' и пробел в « bolsillos»)",
    "исправлены две опечатки в descriptionLong: в кириллическом слове «датафоны» стояла латинская буква 'a' (заменена на кириллическую) и лишний пробел в « bolsillos»")
by_slug["bold"]["verificationNotes"] = b
print("bold note updated:", old_b != b)

w = by_slug["wompi"]["verificationNotes"]
old_w = w
w = w.replace(
    "исправлена опечатка 'датaфон' в descriptionShort",
    "в descriptionShort в кириллическом слове «датафон» стояла латинская буква 'a' — заменена на кириллическую")
by_slug["wompi"]["verificationNotes"] = w
print("wompi note updated:", old_w != w)

with io.open(PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(batch, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("saved")
