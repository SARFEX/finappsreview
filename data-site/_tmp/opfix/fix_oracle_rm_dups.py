"""Fix oracle/rocket-money collector dup urls via per-reviewer RSS uris."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import xml.etree.ElementTree as ET

NS = {"a": "http://www.w3.org/2005/Atom", "im": "http://itunes.apple.com/rss"}
STAGE = os.path.join(ROOT, "data-site", "_tmp", "opfix", "backed")


def entries(aid, max_pages=4):
    out = []
    for page in range(1, max_pages + 1):
        try:
            h = http_get(f"https://itunes.apple.com/us/rss/customerreviews/page={page}/id={aid}/sortby=mostrecent/xml")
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
        except Exception as ex:
            sys.stderr.write(f"rss {aid} p{page}: {repr(ex)[:60]}\n")
    return out


def main():
    for slug, aid in [("oracle-fusion-cloud-erp", "1361813677"), ("rocket-money", "1130616675")]:
        path = os.path.join(STAGE, slug + ".json")
        pkg = json.load(open(path, encoding="utf-8"))
        es = entries(aid)
        used = set()
        fixed = 0
        for o in pkg["opinions"]:
            u = o.get("url") or ""
            if f"id={aid}" not in u or "page=" not in u:
                continue
            h = qhead(o["quote"], 60)
            h2 = re.sub(r"\.\s+", ".", h)
            match = None
            for e in es:
                t = norm((e["title"] or "") + " . " + (e["content"] or ""))
                t2 = re.sub(r"\.\s+", ".", t)
                if h and (h in t or h2 in t2) and e.get("uri") and e["uri"] not in used:
                    match = e
                    break
            if match:
                uri = match["uri"] if match["uri"].endswith("/") else match["uri"] + "/"
                o["url"] = uri
                o["author"] = match["author"] or o.get("author")
                o["date"] = match["updated"] or o.get("date")
                used.add(match["uri"])
                fixed += 1
            else:
                print(f"  {slug}: no uri match for {h[:50]!r}")
        json.dump(pkg, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        import collections
        dups = [u[:60] for u, c in collections.Counter(o["url"] for o in pkg["opinions"]).items() if c > 1]
        print(f"{slug}: fixed {fixed}, dups now: {dups}")


if __name__ == "__main__":
    main()
