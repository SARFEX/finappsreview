"""Extract review candidates from a Google Play page HTML (embedded data blobs)."""
import re, json, sys, os


def extract_reviews(path):
    h = open(path, encoding="utf-8", errors="replace").read()
    chunks = re.findall(r"AF_initDataCallback\((\{.*?\})\);", h, re.S)
    out = []
    seen = set()
    for c in chunks:
        # unescape unicode escapes first, then find string literals
        strs = re.findall(r'"((?:[^"\\]|\\.){50,800})"', c)
        for s in strs:
            if "\\u" in s:
                try:
                    t = s.encode("utf-8").decode("unicode_escape", errors="replace")
                except Exception:
                    continue
            else:
                t = s
            t = t.replace("\\n", " ").replace("\\/", "/").strip()
            t = re.sub(r"\s+", " ", t)
            if t.count(" ") >= 8 and not t.lower().startswith("http") and not t.startswith("{"):
                if t[:40] not in seen:
                    seen.add(t[:40])
                    out.append(t)
    return out


if __name__ == "__main__":
    for path in sys.argv[1:]:
        revs = extract_reviews(path)
        print("===", os.path.basename(path), "candidates:", len(revs))
        for r in revs[:18]:
            print("  -", r[:120])
