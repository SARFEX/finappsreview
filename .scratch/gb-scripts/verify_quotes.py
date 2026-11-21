"""Verify every quote in goodbudget.json appears VERBATIM in the downloaded
source artifacts. Quotes may contain ' ... ' separators (elision) — each
segment must be found in the source artifact for the quote's URL.
"""
import json
import re
import unicodedata

BASE = r"D:/Projects/finance-apps-directory/.scratch/gb-downloads/"
RECORDS = r"D:/Projects/finance-apps-directory/data-site/opinions-raw/goodbudget.json"

artifact_for = {
    "5kwz3f": BASE + "t03_pf_5kwz3f.txt",
    "rs6yqt": BASE + "t05_ynab_rs6yqt.txt",
    "1j2ioj6": BASE + "t06_budget_1j2ioj6.txt",
    "1hvqefv": BASE + "t09_pfc_1hvqefv.txt",
    "1hrau3y": BASE + "t04.txt",
    "bogleheads": BASE + "bh1.txt",
    "itunes.apple.com": BASE + "appstore_us.txt",
    "play.google.com": BASE + "gp_reviews.txt",
}


def norm(s):
    s = unicodedata.normalize("NFC", s)
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"\s+", " ", s)
    return s.strip()


records = json.load(open(RECORDS, encoding="utf-8"))
print("records:", len(records))
ok = 0
for i, r in enumerate(records):
    q = r["quote"]
    key = next((k for k in artifact_for if k in r["url"]), None)
    src = open(artifact_for[key], encoding="utf-8").read() if key else ""
    src_n = norm(src)
    segments = [p.strip() for p in re.split(r"\.\.\.", norm(q)) if p.strip()]
    missing = [seg for seg in segments if seg not in src_n]
    length_ok = len(norm(q)) >= 40
    status = "OK" if (not missing and length_ok) else "FAIL"
    if status == "OK":
        ok += 1
    print("%2d %-10s %-11s %-12s %s" % (i + 1, r["platform"], r["sentiment"], r["author"][:12], status))
    for seg in missing:
        print("     MISSING SEGMENT:", seg[:120])

from collections import Counter
print("passed:", ok, "/", len(records))
print("sentiment:", dict(Counter(r["sentiment"] for r in records)))
print("platform:", dict(Counter(r["platform"] for r in records)))
