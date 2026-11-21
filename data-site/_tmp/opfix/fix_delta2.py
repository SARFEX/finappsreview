"""Replace delta's rotated-out RSS quotes with fresh verifiable ones (author uris)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import xml.etree.ElementTree as ET

NS = {"a": "http://www.w3.org/2005/Atom", "im": "http://itunes.apple.com/rss"}
STAGE = os.path.join(ROOT, "data-site", "_tmp", "opfix", "staged")


def entries(max_pages=4):
    out = []
    for page in range(1, max_pages + 1):
        h = http_get(f"https://itunes.apple.com/us/rss/customerreviews/page={page}/id=1288676542/sortby=mostrecent/xml")
        root = ET.fromstring(h)
        for e in root.findall("a:entry", NS):
            au = e.find("a:author", NS)
            out.append({
                "title": (e.findtext("a:title", namespaces=NS) or "").strip(),
                "content": (e.findtext("a:content", namespaces=NS) or "").strip(),
                "uri": au.findtext("a:uri", namespaces=NS) if au is not None else None,
                "author": au.findtext("a:name", namespaces=NS) if au is not None else None,
                "rating": (e.findtext("im:rating", namespaces=NS) or "").strip(),
                "updated": (e.findtext("a:updated", namespaces=NS) or "")[:10],
            })
    return out


def main():
    pkg = json.load(open(os.path.join(STAGE, "delta.json"), encoding="utf-8"))
    es = entries()
    used = set()
    new_ops = []
    for o in pkg["opinions"]:
        u = o.get("url") or ""
        if "id=1288676542" in u and "page=" in u:
            # stale page-url entry: find a same-sentiment fresh replacement
            want_pos = o.get("sentiment") == "positive"
            cand = None
            for e in es:
                if e["uri"] in used or len(e["content"]) < 80:
                    continue
                r = int(e["rating"] or 3)
                if (want_pos and r >= 4) or (not want_pos and r <= 2):
                    cand = e
                    break
            if not cand:
                print("  no fresh candidate for", o.get("sentiment"), qhead(o["quote"], 40)[:40])
                continue
            used.add(cand["uri"])
            uri = cand["uri"] if cand["uri"].endswith("/") else cand["uri"] + "/"
            o["url"] = uri
            o["author"] = cand["author"]
            o["date"] = cand["updated"]
            o["quote"] = (cand["title"] + ". " + cand["content"]).strip()
            print("  replaced ->", uri[:70], cand["rating"])
        new_ops.append(o)
    pkg["opinions"] = new_ops
    json.dump(pkg, open(os.path.join(STAGE, "delta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    import collections
    by = collections.Counter(o["url"] for o in new_ops)
    print("dups:", [u[:60] for u, c in by.items() if c > 1])
    print("neg:", sum(1 for o in new_ops if o["sentiment"] == "negative"),
          "pos:", sum(1 for o in new_ops if o["sentiment"] == "positive"), "total:", len(new_ops))


if __name__ == "__main__":
    main()
