"""Fix delta dup urls via per-reviewer RSS uris; replace invoicely short quote with a
verbatim >=40-char comment from the same thread."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

STAGE = os.path.join(ROOT, "data-site", "_tmp", "opfix", "staged")


def rss_entries(aid, max_pages=3):
    out = []
    import xml.etree.ElementTree as ET
    NS = {"a": "http://www.w3.org/2005/Atom", "im": "http://itunes.apple.com/rss"}
    for page in range(1, max_pages + 1):
        try:
            h = http_get(f"https://itunes.apple.com/us/rss/customerreviews/page={page}/id={aid}/sortby=mostrecent/xml")
            root = ET.fromstring(h)
            for e in root.findall("a:entry", NS):
                title = (e.findtext("a:title", namespaces=NS) or "").strip()
                content = (e.findtext("a:content", namespaces=NS) or "").strip()
                au = e.find("a:author", NS)
                auri = au.findtext("a:uri", namespaces=NS) if au is not None else None
                aname = au.findtext("a:name", namespaces=NS) if au is not None else None
                rating = (e.findtext("im:rating", namespaces=NS) or "").strip()
                updated = (e.findtext("a:updated", namespaces=NS) or "").strip()
                out.append({"title": title, "content": content, "uri": auri, "author": aname,
                            "rating": rating, "updated": updated[:10], "page": page})
        except Exception as ex:
            sys.stderr.write(f"delta rss p{page}: {repr(ex)[:60]}\n")
    return out


def main():
    # --- delta ---
    path = os.path.join(STAGE, "delta.json")
    pkg = json.load(open(path, encoding="utf-8"))
    entries = rss_entries("1288676542")
    print("delta rss entries:", len(entries))
    fixed = 0
    for o in pkg["opinions"]:
        u = o.get("url") or ""
        if "id=1288676542" not in u:
            continue
        h = qhead(o["quote"], 60)
        h2 = re.sub(r"\.\s+", ".", h)
        match = None
        for e in entries:
            t = norm((e["title"] or "") + " . " + (e["content"] or ""))
            t2 = re.sub(r"\.\s+", ".", t)
            if h and (h in t or h2 in t2) and e.get("uri"):
                match = e
                break
        if match:
            uri = match["uri"]
            if not uri.endswith("/"):
                uri += "/"
            o["url"] = uri
            o["author"] = match["author"] or o.get("author")
            o["date"] = match["updated"] or o.get("date")
            fixed += 1
        else:
            print("  no uri match for:", h[:50])
    json.dump(pkg, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("delta fixed:", fixed)

    # --- invoicely ---
    path = os.path.join(STAGE, "invoicely.json")
    pkg = json.load(open(path, encoding="utf-8"))
    for o in pkg["opinions"]:
        u = o.get("url") or ""
        if "1hg4bhv" in u and len((o.get("quote") or "").strip()) < 40:
            cs = arctic_comments("1hg4bhv")
            # pick a substantive comment about invoicing tools (>=80 chars)
            best = None
            for c in cs:
                b = re.sub(r"\s+", " ", (c.get("body") or "")).strip()
                low = b.lower()
                if len(b) >= 80 and ("invoic" in low or "freshbooks" in low or "wave" in low or "honeybook" in low):
                    best = (c, b)
                    break
            if best:
                c, b = best
                o["quote"] = b[:400]
                o["url"] = f"https://www.reddit.com/r/Carpentry/comments/1hg4bhv/whats_your_goto_invoicing_tool_for_carpentry/{c['id']}/"
                if c.get("author"):
                    o["author"] = c["author"]
                created = c.get("created_utc")
                if created:
                    import datetime
                    o["date"] = datetime.datetime.utcfromtimestamp(created).strftime("%Y-%m-%d")
                print("invoicely replaced with comment", c["id"], len(b))
            else:
                print("invoicely: no suitable comment found")
            break
    json.dump(pkg, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
