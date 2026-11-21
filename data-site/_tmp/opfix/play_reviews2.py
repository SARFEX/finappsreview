"""Parse Google Play page: review author, rating, text, date from AF_initDataCallback blobs."""
import re, json, sys, os

def decode(s):
    if "\\u" in s:
        try:
            s = s.encode("utf-8").decode("unicode_escape", errors="replace")
        except Exception:
            pass
    s = s.replace("\\n", " ").replace("\\/", "/").replace("\\\"", '"')
    s = re.sub(r"\s+", " ", s)
    return s


def parse(path, expected_id):
    h = open(path, encoding="utf-8", errors="replace").read()
    chunks = re.findall(r"AF_initDataCallback\((\{.*?\})\);", h, re.S)
    reviews = []
    for c in chunks:
        # find data arrays; reviews are arrays of arrays like [name, rating?, null, text, null, date-ish]
        # simple approach: locate quoted author-ish short strings near long quoted texts is hard; instead
        # find blocks: ["author", n, null, "text", ...
        pat = re.compile(r'\[\s*"((?:[^"\\]|\\.){3,40})"\s*,\s*(\d)\s*,\s*null\s*,\s*"((?:[^"\\]|\\.){40,1200})"')
        for m in pat.finditer(c):
            author = decode(m.group(1))
            rating = m.group(2)
            text = decode(m.group(3))
            if text.lower().startswith("http"):
                continue
            reviews.append({"author": author, "rating": rating, "text": text})
    return reviews


if __name__ == "__main__":
    for path in sys.argv[1:]:
        rs = parse(path, None)
        print("===", os.path.basename(path), "parsed:", len(rs))
        for r in rs[:20]:
            print(f"  [{r['rating']}] {r['author']} :: {r['text'][:150]}")
