import re, html, sys, urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")

def clean(txt):
    txt = html.unescape(txt)
    txt = re.sub(r'<[^>]+>', ' ', txt)
    txt = re.sub(r'\s+', ' ', txt).strip()
    return txt

def main(url, out):
    data = fetch(url)
    entries = re.findall(r'<entry>(.*?)</entry>', data, re.S)
    with open(out, "w", encoding="utf-8") as f:
        for e in entries:
            title = re.search(r'<title>(.*?)</title>', e, re.S)
            link = re.search(r'<link href="([^"]+)"', e)
            author = re.search(r'<author><name>(.*?)</name>', e, re.S)
            updated = re.search(r'<updated>(.*?)</updated>', e, re.S)
            content = re.search(r'<content type="html">(.*?)</content>', e, re.S)
            f.write("====\n")
            f.write("TITLE: %s\n" % html.unescape(title.group(1)) if title else "TITLE: ?\n")
            f.write("LINK: %s\n" % (link.group(1) if link else "?"))
            f.write("AUTHOR: %s\n" % (author.group(1) if author else "?"))
            f.write("DATE: %s\n" % (updated.group(1) if updated else "?"))
            if content:
                f.write("TEXT: %s\n" % clean(content.group(1))[:2500])
    print("entries:", len(entries), "->", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
