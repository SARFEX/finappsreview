"""Parse Google Play page reviews: uuid, author, rating, text, timestamp."""
import re, json, sys, os


def jstr(s):
    t = '"' + s.replace("\\'", "'") + '"'
    try:
        return json.loads(t)
    except Exception:
        return s


def parse(path):
    h = open(path, encoding="utf-8", errors="replace").read()
    pat = re.compile(
        r'\["([0-9a-f-]{36})",\["((?:[^"\\]|\\.)+)",\[null,\d,null,'
        r'(?:\[[^\[\]]*\]|\[.*?\]){0,6}\]\],(\d),null,"((?:[^"\\]|\\.)+)"(?:,\[(\d{9,10}),)?'
    )
    out = []
    for m in pat.finditer(h):
        uuid, author, rating, text, ts = m.group(1), jstr(m.group(2)), m.group(3), jstr(m.group(4)), m.group(5)
        if text.lower().startswith("http"):
            continue
        out.append({"uuid": uuid, "author": author, "rating": rating, "text": text, "ts": ts})
    return out


if __name__ == "__main__":
    for path in sys.argv[1:]:
        rs = parse(path)
        print("===", os.path.basename(path), "parsed:", len(rs))
        for r in rs[:20]:
            print(f"  [{r['rating']}] {r['author']} :: {r['text'][:130]} | ts={r['ts']}")
