import json, os, re, sys
from html.parser import HTMLParser

DIST = r"D:\Projects\finance-apps-directory\site\dist"
PAGES = {
    "top-offline-business-accounting": "site/dist/top/top-offline-business-accounting/index.html",
    "top-free-offline-finance-trackers": "site/dist/top/top-free-offline-finance-trackers/index.html",
    "top-offline-budget-trackers-freemium": "site/dist/top/top-offline-budget-trackers-freemium/index.html",
    "top-net-worth-investment-trackers": "site/dist/top/top-net-worth-investment-trackers/index.html",
}

class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self.in_title = False
        self.metas = []
        self.links = []          # all hrefs
        self.headings = []       # (tag, text)
        self.cur_head = None
        self.head_buf = []
        self.jsonld = []
        self.in_jsonld = False
        self.json_buf = []
        self.in_faq = False
        self.faq_depth = 0
        self.cur_a = None
        self.a_in_faq = False
        self.text_parts = []
        self.skip = 0  # inside script/style
        self.faq_h3 = []
        self.faq_p = []
        self.cur_faq_q = None
        self.ordered_list = []   # names in .top-list order
        self.in_toplist = False
        self.cur_item_name = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class", "")
        if tag in ("script", "style"):
            self.skip += 1
            if tag == "script" and "application/ld+json" in a.get("type", ""):
                self.in_jsonld = True
                self.json_buf = []
            return
        if tag == "title":
            self.in_title = True
        if tag == "meta":
            self.metas.append(a)
        if tag == "a":
            self.links.append(a.get("href", ""))
            self.cur_a = []
        if tag in ("h1", "h2", "h3"):
            self.cur_head = tag
            self.head_buf = []
        if tag == "section" and "faq" in cls:
            pass
        if cls and "faq-list" in cls:
            self.in_faq = True
        if cls and "top-list" in cls:
            self.in_toplist = True
        if self.in_faq and tag == "div" and "faq-item" in cls:
            self.cur_faq_q = None
        if self.in_faq and tag == "h3" and self.cur_head == "h3":
            pass
        if self.in_toplist and cls and "top-item-head" in cls:
            self.cur_item_name = []

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = max(0, self.skip - 1)
            if self.in_jsonld:
                self.in_jsonld = False
                try:
                    self.jsonld.append(json.loads("".join(self.json_buf)))
                except Exception as e:
                    self.jsonld.append({"__parse_error__": str(e)})
            return
        if tag == "title":
            self.in_title = False
        if tag == "a":
            txt = "".join(self.cur_a).strip() if self.cur_a else ""
            if self.in_faq:
                self.a_in_faq = True
            if self.in_toplist and self.cur_item_name is not None and txt:
                self.ordered_list.append(txt)
                self.cur_item_name = None
            self.cur_a = None
        if tag in ("h1", "h2", "h3"):
            txt = " ".join("".join(self.head_buf).split())
            self.headings.append((tag, txt))
            if self.in_faq and tag == "h3":
                self.faq_h3.append(txt)
            self.cur_head = None
        if self.cur_head and self.cur_a is not None:
            pass
        if cls_end(tag) and self.in_toplist and self.cur_item_name is not None:
            txt = "".join(self.cur_item_name).strip()
            if txt and (not self.ordered_list or self.ordered_list[-1] != txt):
                self.ordered_list.append(txt)
            self.cur_item_name = None
        if tag == "div" and self.in_faq:
            pass

    def handle_data(self, data):
        if self.skip:
            if self.in_jsonld:
                self.json_buf.append(data)
            return
        if self.in_title:
            self.title += data
        if self.cur_head is not None:
            self.head_buf.append(data)
        if self.cur_a is not None:
            self.cur_a.append(data)
        self.text_parts.append(data)

def cls_end(tag):
    return tag in ("div", "span")

def visible_text(parser):
    t = " ".join(" ".join(parser.text_parts).split())
    return t

def wordcount(s):
    return len(s.split())

results = {}
for key, rel in PAGES.items():
    path = os.path.join(DIST, rel.replace("site/dist/", "", 1)) if rel.startswith("site/dist") else rel
    path = os.path.join(DIST, "top", key, "index.html")
    html = open(path, encoding="utf-8").read()
    p = P()
    p.feed(html)

    title = p.title.strip()
    desc = next((m["content"] for m in p.metas if m.get("name") == "description"), "")
    canonical = next((m["content"] for m in p.metas if m.get("rel") == "canonical"), None)
    og_image = next((m["content"] for m in p.metas if m.get("property") == "og:image"), None)
    robots_meta = next((m["content"] for m in p.metas if m.get("name") == "robots"), None)

    h1 = [t for tag, t in p.headings if tag == "h1"]
    h2 = [t for tag, t in p.headings if tag == "h2"]
    h3 = [t for tag, t in p.headings if tag == "h3"]

    jsonld = p.jsonld
    types = []
    errors = []
    for j in jsonld:
        if "__parse_error__" in j:
            errors.append(j["__parse_error__"])
        else:
            types.append(j.get("@type"))

    # FAQPage vs visible FAQ
    faqpage = next((j for j in jsonld if j.get("@type") == "FAQPage"), None)
    faq_json_q = [q["name"] for q in faqpage["mainEntity"]] if faqpage else []
    faq_match = faq_json_q == p.faq_h3

    # ItemList vs visible ranked list
    itemlist = next((j for j in jsonld if j.get("@type") == "ItemList"), None)
    il_names = [i["name"] for i in itemlist["itemListElement"]] if itemlist else []
    il_pos = [i["position"] for i in itemlist["itemListElement"]] if itemlist else []
    il_match = il_names == p.ordered_list

    # internal links
    internal = [h for h in p.links if h.startswith("/") or h.startswith("http://localhost:4321")]
    app_links = sorted(set(h for h in internal if "/app/" in h))
    top_links = sorted(set(h for h in internal if h.startswith("/top") or "/top/" in h.replace("http://localhost:4321", "")))
    compare_links = sorted(set(h for h in internal if "/compare" in h))
    article_links = sorted(set(h for h in internal if "/articles" in h))

    # broken internal links (resolve to dist files)
    broken = []
    for h in set(internal):
        clean = h.replace("http://localhost:4321", "").split("#")[0]
        if not clean.startswith("/"):
            continue
        fp = os.path.join(DIST, clean.strip("/"), "index.html")
        if not os.path.exists(fp):
            broken.append(h)

    # intro = lead paragraph
    lead = ""
    m = re.search(r'<p class="lead"[^>]*>(.*?)</p>', html, re.S)
    if m:
        lead = re.sub(r"<[^>]+>", " ", m.group(1))
        lead = " ".join(lead.split())

    # FAQ duplicate questions across pages
    results[key] = dict(
        title=title, title_len=len(title),
        desc=desc, desc_len=len(desc),
        canonical=canonical, og_image=og_image, robots_meta=robots_meta,
        h1=h1, h2=h2, h3_count=len(h3), h3_pick_titles=[t for t in h3 if t not in p.faq_h3],
        jsonld_types=types, jsonld_errors=errors,
        faq_json_q=faq_json_q, faq_visible_q=p.faq_h3, faq_match=faq_match,
        itemlist_names=il_names, itemlist_positions=il_pos, visible_order=p.ordered_list, il_match=il_match,
        n_internal=len(internal), n_app_links=len(app_links), top_links=top_links,
        compare_links=compare_links, article_links=article_links, broken_links=sorted(set(broken)),
        intro_wc=wordcount(lead),
        total_words=wordcount(visible_text(p)),
        faq_a_lens=[len(a.get("text","")) for a in faqpage["mainEntity"]] if faqpage else [],
    )

# cross-page FAQ question duplication
all_q = {}
for k, r in results.items():
    for q in r["faq_json_q"]:
        all_q.setdefault(q, []).append(k)
dup_q = {q: v for q, v in all_q.items() if len(v) > 1}

# sitemap check
sm = open(os.path.join(DIST, "sitemap-0.xml"), encoding="utf-8").read()
sitemap_hits = {k: (f"/top/{k}/" in sm) for k in PAGES}
sm_local = "localhost" in sm

# /top/ hub contains the 4 pages?
hub = open(os.path.join(DIST, "top", "index.html"), encoding="utf-8").read()
hub_hits = {k: (f"/top/{k}/" in hub) for k in PAGES}

print(json.dumps({
    "pages": results,
    "duplicate_faq_questions": dup_q,
    "sitemap_hits": sitemap_hits,
    "sitemap_uses_localhost": sm_local,
    "hub_links": hub_hits,
}, indent=2, ensure_ascii=False))
