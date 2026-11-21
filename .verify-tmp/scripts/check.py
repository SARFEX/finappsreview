"""Anti-hallucination verifier: 8-word-sequence matching of quotes against fetched page text."""
import html, json, re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = r"D:\Projects\finance-apps-directory\.verify-tmp"
RECORDS = r"D:\Projects\finance-apps-directory\data-site\opinions-raw\ledger-live-2.json"

# record index -> list of page files to check (first hit wins)
PAGES = {
    0: ["wb_redditA.html"], 1: ["wb_redditA.html"], 2: ["wb_redditA.html"],
    3: ["wb_redditB.html"],
    4: ["wb_redditC.html"], 5: ["wb_redditC.html"], 6: ["wb_redditC.html"],
    7: ["wb_redditD.html"], 8: ["wb_redditD.html"],
    9: ["wb_redditE.html"],
    10: ["appstore.json"], 11: ["appstore.json"], 12: ["appstore.json"], 13: ["appstore.json"],
    14: ["gplay.html"], 15: ["gplay.html"], 16: ["gplay.html"],
    17: ["wb_trustpilot.html", "jina_tp.txt"], 18: ["wb_trustpilot.html", "jina_tp.txt"],
    19: ["wb_trustpilot.html", "jina_tp.txt"], 20: ["wb_trustpilot.html", "jina_tp.txt"],
    21: ["bitcointalk.html"],
}

def norm(s: str) -> str:
    s = html.unescape(s)
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def page_text(path: str) -> str:
    raw = open(f"{BASE}\\{path}", encoding="utf-8", errors="replace").read()
    return norm(raw)

def shingles(quote: str, n=8):
    w = norm(quote).split()
    if len(w) <= n:
        return [" ".join(w)]
    return [" ".join(w[i:i + n]) for i in range(len(w) - n + 1)]

records = json.load(open(RECORDS, encoding="utf-8"))
print(f"total records: {len(records)}")
for idx, rec in enumerate(records):
    files = PAGES[idx]
    qsh = shingles(rec["quote"])
    author_n = norm(rec["author"])
    verdict, best_file, matched, total, ctx, adist = None, None, 0, len(qsh), "", None
    for f in files:
        t = page_text(f)
        m = sum(1 for s in qsh if s in t)
        if m > 0:
            # first matching shingle for context
            first = next(s for s in qsh if s in t)
            p = t.find(first)
            ctx = t[max(0, p - 120):p + len(first) + 120]
            a_pos = t.find(author_n)
            if a_pos >= 0:
                adist = min(abs(a_pos - p), 10**9)
                # also closest occurrence
                for mm in re.finditer(re.escape(author_n), t):
                    d = abs(mm.start() - p)
                    if d < adist:
                        adist = d
            verdict = "CONFIRMED" if m >= 1 else "PARTIAL"
            best_file, matched, total = f, m, len(qsh)
            break
    if verdict is None:
        verdict = "NOT-FOUND"
        best_file = files[0]
        t = page_text(files[0])
        a_pos = t.find(author_n)
        adist = None
        ctx = f"(no shingle of quote found in {files}; author present: {a_pos >= 0})"
    print("=" * 100)
    print(f"[{idx}] {rec['platform']} | {rec['author']} | verdict={verdict} shingles {matched}/{total} file={best_file}")
    print(f"     quote: {rec['quote'][:130]}")
    print(f"     author-proximity-chars: {adist}")
    print(f"     ctx: {ctx[:400]}")
