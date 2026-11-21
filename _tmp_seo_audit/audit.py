import re, json, sys, io
from html.parser import HTMLParser
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.metas = []          # (attrs)
        self.title = None
        self.h1 = []             # text
        self.h2 = []             # text
        self.h3 = 0
        self.links = []          # (href, rel-ish attrs)
        self.imgs = []           # (src, alt)
        self.jsonld = []         # raw json strings
        self.in_title = False
        self.in_h1 = 0
        self.in_h2 = 0
        self.buf = []
        self.script_json = 0
        self.in_script = False
        self.script_type = None
        self.script_buf = []
        self.canonical = None
        self.hreflang = []
        self.robots_meta = None
        self.text_chars = 0
        self.skip_depth = 0
        self.skip_tag = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta":
            self.metas.append(a)
            if a.get("name","").lower() == "robots": self.robots_meta = a.get("content")
        elif tag == "title": self.in_title = True; self.buf=[]
        elif tag == "link":
            if a.get("rel","").lower() == "canonical": self.canonical = a.get("href")
            if a.get("rel","").lower() == "alternate": self.hreflang.append((a.get("hreflang"), a.get("href")))
        elif tag == "h1": self.in_h1 += 1; self.buf=[]
        elif tag == "h2": self.in_h2 += 1; self.buf=[]
        elif tag == "h3": self.h3 += 1
        elif tag == "a": self.links.append((a.get("href",""), a))
        elif tag == "img": self.imgs.append((a.get("src",""), a.get("alt")))
        elif tag == "script":
            self.in_script = True
            self.script_type = a.get("type","")
            self.script_buf=[]
            if (a.get("type","") == "application/ld+json"): self.script_json = 1
        elif tag in ("script","style","noscript","template"):
            if self.skip_tag is None:
                self.skip_tag = tag; self.skip_depth = 1
            elif tag == self.skip_tag:
                self.skip_depth += 1

    def handle_endtag(self, tag):
        if tag == "title": self.in_title=False; self.title = "".join(self.buf).strip()
        elif tag == "h1": self.in_h1 -= 1; self.h1.append("".join(self.buf).strip())
        elif tag == "h2": self.in_h2 -= 1; self.h2.append("".join(self.buf).strip())
        if tag in ("script","style","noscript","template") and self.skip_tag == tag:
            self.skip_depth -= 1
            if self.skip_depth == 0: self.skip_tag = None
        if tag == "script" and self.script_json:
            self.jsonld.append("".join(self.script_buf))
            self.script_json = 0
            self.script_type = None
        if tag == "script": self.in_script = False

    def handle_data(self, data):
        if self.in_title or self.in_h1 or self.in_h2:
            self.buf.append(data)
        if self.in_script:
            self.script_buf.append(data)
        elif self.skip_tag is None and not self.in_h1 and not self.in_h2:
            self.text_chars += len(data.strip())

def audit(path):
    html = Path(path).read_text(encoding="utf-8", errors="replace")
    p = P(); p.feed(html)
    out = {}
    out["file"] = str(path)
    out["size_kb"] = round(len(html)/1024,1)
    out["title"] = p.title
    out["title_len"] = len(p.title) if p.title else 0
    metas = {}
    for m in p.metas:
        name = m.get("name") or m.get("property")
        if name: metas.setdefault(name, m.get("content"))
    out["meta_description"] = metas.get("description")
    out["meta_description_len"] = len(metas.get("description") or "")
    out["robots_meta"] = p.robots_meta
    out["og_title"] = metas.get("og:title")
    out["og_description"] = metas.get("og:description")
    out["og_image"] = metas.get("og:image")
    out["og_url"] = metas.get("og:url")
    out["twitter_card"] = metas.get("twitter:card")
    out["canonical"] = p.canonical
    out["hreflang"] = p.hreflang
    out["h1"] = p.h1[:3]
    out["h1_count"] = len([h for h in p.h1 if h])
    out["h2_count"] = len(p.h2)
    out["h2_list"] = p.h2[:40]
    out["h3_count"] = p.h3
    out["word_count_approx"] = p.text_chars // 6
    out["text_chars"] = p.text_chars
    int_links = [l for l in p.links if l[0].startswith("/") or l[0].startswith("#")]
    ext_links = [l for l in p.links if l[0].startswith("http")]
    out["links_total"] = len(p.links)
    out["links_internal"] = len(int_links)
    out["links_external"] = len(ext_links)
    nofollow = [l[0] for l in p.links if "nofollow" in (l[1].get("rel") or "")]
    out["links_nofollow"] = len(nofollow)
    ext_domains = sorted(set(re.sub(r"^https?://([^/]+).*", r"\1", l[0]) for l in ext_links))
    out["ext_domains"] = ext_domains[:30]
    out["imgs_total"] = len(p.imgs)
    out["imgs_no_alt"] = [s for s,a in p.imgs if not a]
    out["jsonld_types"] = []
    ld = []
    for block in p.jsonld:
        try:
            data = json.loads(block)
            items = data if isinstance(data, list) else [data]
            for d in items:
                if isinstance(d, dict):
                    g = d.get("@graph")
                    if isinstance(g, list): items.extend([x for x in g if isinstance(x, dict)])
                    t = d.get("@type")
                    out["jsonld_types"].append(t if isinstance(t,str) else ",".join(t) if isinstance(t,list) else str(t))
                    ld.append(d)
        except Exception as e:
            out["jsonld_types"].append(f"PARSE_ERROR: {e}")
    out["_jsonld"] = ld
    return out

slugs = ["top-best-multiuser-finance-apps","top-best-cashflow-forecast-apps","top-best-bill-reminder-apps","top-best-ai-finance-assistants","top-best-retirement-planning-apps","top-best-credit-score-apps"]
base = Path(r"D:\Projects\finance-apps-directory\site\dist\top")
results = {}
for s in slugs:
    r = audit(base / s / "index.html")
    results[s] = r
    print("="*100)
    print("SLUG:", s)
    print(" size_kb:", r["size_kb"], "| title_len:", r["title_len"])
    print(" title:", r["title"])
    print(" meta_description_len:", r["meta_description_len"])
    print(" meta_description:", r["meta_description"])
    print(" canonical:", r["canonical"], "| robots_meta:", r["robots_meta"])
    print(" og:title:", r["og_title"], "| og:image:", r["og_image"], "| og:url:", r["og_url"], "| tw:", r["twitter_card"])
    print(" hreflang:", r["hreflang"][:6])
    print(" h1_count:", r["h1_count"], "h1:", r["h1"])
    print(" h2_count:", r["h2_count"], "h3_count:", r["h3_count"])
    print(" h2_list:", json.dumps(r["h2_list"], ensure_ascii=False))
    print(" text_chars:", r["text_chars"], "word_approx:", r["word_count_approx"])
    print(" links: total", r["links_total"], "int", r["links_internal"], "ext", r["links_external"], "nofollow", r["links_nofollow"])
    print(" ext_domains:", r["ext_domains"])
    print(" imgs:", r["imgs_total"], "no_alt:", len(r["imgs_no_alt"]), r["imgs_no_alt"][:5])
    print(" jsonld_types:", r["jsonld_types"])

import pickle
Path(r"D:\Projects\finance-apps-directory\_tmp_seo_audit\results.json").write_text(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "_jsonld"} for k, v in results.items()}, ensure_ascii=False, indent=1), encoding="utf-8")
Path(r"D:\Projects\finance-apps-directory\_tmp_seo_audit\jsonld.json").write_text(json.dumps({k: v["_jsonld"] for k, v in results.items()}, ensure_ascii=False, indent=1), encoding="utf-8")
